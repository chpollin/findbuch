// Test synthetic data only in the isolated test build. The regular page must refuse it.
import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdtemp, readdir, readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { build } from 'vite';

const HERE = fileURLToPath(import.meta.url);
const dist = resolve(process.env.FINDBUCH_DIST ?? resolve(HERE, '../../dist'));
const entries = await readdir(join(dist, 'cases'));
if (
  entries.join() !== 'index.json' ||
  JSON.parse(await readFile(join(dist, 'cases/index.json'), 'utf8')).cases.length
) {
  throw Error('The regular build must have an empty catalogue.');
}
const ROOT = await mkdtemp(join(tmpdir(), 'findbuch-test-'));
await build({ mode: 'test', build: { outDir: ROOT, emptyOutDir: false } });
const STRESS = join(await mkdtemp(join(tmpdir(), 'findbuch-input-')), 'stress.json');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };

const musterland = JSON.parse(await readFile(resolve(HERE, '../../../tests/fixtures/musterland.json'), 'utf-8'));
// The stress case is not versioned; its generator is, and it writes the same file from a fixed seed.
execFileSync(process.execPath, [resolve(HERE, '../../../tests/fixtures/make_stress.cjs'), STRESS], {
  stdio: 'inherit',
});
const stress = JSON.parse(await readFile(STRESS, 'utf-8'));
const index = { cases: [{ key: musterland.case.key, title: musterland.case.title, file: 'fixture.json' }] };
const emptyCase = {
  ...musterland,
  case: { ...musterland.case, key: 'empty', title: 'Leerer Fall' },
  holders: [],
  sources: [],
  records: [],
  links: [],
  parties: [],
};
const secondCase = { ...musterland, case: { ...musterland.case, key: 'second', title: 'Zweiter Fall' } };
// Test files exist only in this server, never in dist/.
const VIRTUAL = {
  '/cases/index.json': index,
  '/cases/fixture.json': musterland,
  '/test/stress.json': stress,
  '/test/empty.json': emptyCase,
  '/test/second.json': secondCase,
  '/test/bad.json': { ...musterland, contract: 'findbuch-viewer/9.9' },
  '/test/two.json': { cases: [...index.cases, { key: 'second', title: 'Zweiter Fall', file: '/test/second.json' }] },
};

const server = createServer(async (req, res) => {
  const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (path.startsWith('/regular/')) {
    const file = resolve(dist, path.slice(9) || 'index.html');
    if (!file.startsWith(dist + (process.platform === 'win32' ? '\\' : '/')) || !existsSync(file))
      return res.writeHead(404).end();
    res.writeHead(200, { 'content-type': TYPES[extname(file)] }).end(await readFile(file));
    return;
  }
  if (VIRTUAL[path]) {
    res.writeHead(200, { 'content-type': TYPES['.json'] }).end(JSON.stringify(VIRTUAL[path]));
    return;
  }
  const file = normalize(join(ROOT, path.endsWith('/') ? `${path}index.html` : path));
  if (!file.startsWith(ROOT)) return res.writeHead(403).end();
  let body;
  try {
    body = await readFile(file);
  } catch {
    return res.writeHead(404).end();
  }
  res.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream' }).end(body);
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const BASE = `http://127.0.0.1:${server.address().port}/`;

const failures = [];
let checks = 0;
const check = (ok, what) => {
  checks += 1;
  if (!ok) failures.push(what);
};

// What the page must say, from the projection alone. A source part is one row of a source.
const ORDER = ['doubted', 'proposal', 'confirmed', 'confirmedByRule', 'rejected'];
const OPEN = new Set(['proposal', 'doubted']);
// The kinds of not-knowing the matrix shows; a reach that took part of its source is a state of completeness.
const NK_KINDS = ['notCounted', 'notChecked', 'noResult', 'absenceStated'];
const collator = new Intl.Collator('de');
function expected(data) {
  const parts = data.sources.flatMap((s) => s.rows.map((row, i) => ({ source: s, row, i, status: row.proof.status })));
  parts.sort(
    (a, b) =>
      ORDER.indexOf(a.status) - ORDER.indexOf(b.status) ||
      collator.compare(a.source.title, b.source.title) ||
      a.i - b.i,
  );
  const byStatus = Object.fromEntries(ORDER.map((s) => [s, parts.filter((p) => p.status === s).length]));
  const holders = new Set(parts.map((p) => p.source.holder));
  const unknownSize = data.sources.filter(
    (s) => s.rows.some((r) => r.kind === 'reach' && r.inSource === null) || s.rows.every((r) => r.kind === 'gap'),
  );
  const notKnowing = {};
  for (const p of parts)
    if (NK_KINDS.includes(p.row.notKnowing)) notKnowing[p.row.notKnowing] = (notKnowing[p.row.notKnowing] ?? 0) + 1;
  const decisions = parts.filter((p) => p.row.proof.decision);
  return {
    parts,
    total: parts.length,
    open: parts.filter((p) => OPEN.has(p.status)).length,
    byStatus,
    holders,
    unknownSize,
    notKnowing,
    decisions,
    multiples: parts.length >= 100,
  };
}
const flat = (s) => s.replace(/[\s  ]+/g, ' ').trim();
const grouped = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

const browser = await chromium.launch({
  channel: process.env.PLAYWRIGHT_CHANNEL ?? 'chrome',
});
const WIDE = { width: 1280, height: 800 };
const NARROW = { width: 360, height: 740 };
async function open(url, viewport, { expectErrors = false } = {}) {
  const page = await browser.newPage({ viewport });
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(BASE + url);
  await page.waitForFunction(() => document.body.dataset.ready, null, { timeout: 15000 });
  page.done = async (label) => {
    if (!expectErrors) check(errors.length === 0, `${label}: console errors ${errors.join(' | ')}`);
    await page.close();
  };
  return page;
}
const noSideways = (page) =>
  page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth);
const dimmedRows = (page) => page.locator('#list tr.part.is-dim').count();

// The page on one case, both languages and both widths.
async function workPage(name, url, data) {
  const e = expected(data);
  for (const [vpName, vp] of [
    ['wide', WIDE],
    ['narrow', NARROW],
  ]) {
    for (const lang of ['de', 'en']) {
      const label = `${name} ${vpName} ${lang}`;
      const page = await open(`${url}#lang=${lang}`, vp);
      check((await page.evaluate(() => document.body.dataset.ready)) === 'work', `${label}: page not ready`);
      check((await page.getAttribute('html', 'lang')) === lang, `${label}: html lang is not ${lang}`);

      // Where must a person still decide: the head sentence states open, unreviewed and doubted.
      const lead = flat(await page.locator('#lead').innerText());
      const of = lang === 'de' ? 'von' : 'of';
      check(lead.startsWith(`${grouped(e.open)} ${of} ${grouped(e.total)}`), `${label}: lead "${lead}"`);
      check(lead.includes(grouped(e.byStatus.proposal)), `${label}: lead lacks the unreviewed count`);
      check(lead.includes(grouped(e.byStatus.doubted)), `${label}: lead lacks the doubted count`);

      // One list row per source part, in the order of the status groups, the doubted first.
      const rows = page.locator('#list tr.part');
      check((await rows.count()) === e.total, `${label}: ${await rows.count()} list rows for ${e.total} parts`);
      const first = flat(await rows.first().locator('.c-source').innerText());
      check(first.startsWith(e.parts[0].source.title), `${label}: first row "${first}"`);
      check(
        (await rows.first().getAttribute('data-k')) !== null && e.parts[0].status === 'doubted',
        `${label}: first row is not a doubted part`,
      );

      // One bar cell per source part, in the single bar or in the small multiples.
      const cells = await page.locator('#bar .cell[data-k], #multiples .cell[data-k]').count();
      check(cells === e.total, `${label}: ${cells} bar cells for ${e.total} parts`);
      check((await page.locator('#multiples').isVisible()) === e.multiples, `${label}: small multiples visibility`);
      if (e.multiples && vpName === 'narrow') {
        const shown = await page.locator('#multiples .mult:visible').count();
        check(shown === Math.min(4, e.holders.size), `${label}: ${shown} holders in the narrow multiples`);
      }

      // How completely is a source gathered: the counted sources state taken of extent, the others the break.
      for (const s of data.sources) {
        const reach = s.rows.find((r) => r.kind === 'reach');
        if (!reach) continue;
        const row = page.locator(`#list tr.part[data-k="${reach.key}"]`);
        const text = flat(await row.innerText());
        if (reach.inSource === null) {
          check((await row.locator('.break').count()) === 1, `${label}: ${s.title} lacks the break sign`);
        } else {
          check(
            text.includes(`${grouped(reach.taken)} ${of} ${grouped(reach.inSource)}`),
            `${label}: ${s.title} lacks ${reach.taken} of ${reach.inSource}`,
          );
        }
      }
      // The matrix shows every kind of not-knowing once per part that carries it.
      for (const [kind, n] of Object.entries(e.notKnowing)) {
        const items = await page.locator(`#matrix .m-item[data-kind="${kind}"]`).count();
        check(items === n, `${label}: matrix shows ${items} of ${n} ${kind}`);
      }
      // Who produced a claim and who judged it: each decision names its person beside the producer.
      for (const d of e.decisions) {
        const row = page.locator(`#list tr.part[data-k="${d.row.key}"]`);
        const text = flat(await row.innerText());
        check(text.includes(d.row.proof.decision.by), `${label}: ${d.row.key} lacks the person who judged it`);
      }
      // Which parties occur in which sources: one row per party in the order of the build, one cell per source
      // in the grid, or one per source with records or gaps in the stacked form.
      const partyRows = page.locator('#parties-list .party');
      const shownKeys = await partyRows.evaluateAll((rs) => rs.map((r) => r.dataset.party));
      check(
        JSON.stringify(shownKeys) === JSON.stringify(data.parties.map((p) => p.key)),
        `${label}: parties ${shownKeys.join(',')} not in the order of the build`,
      );
      const asGrid = (await page.locator('#parties-list .parties-grid').count()) === 1;
      check(asGrid === (vpName === 'wide' && data.sources.length <= 12), `${label}: parties grid ${asGrid}`);
      // Per party only when the rows stand, so that a missing list fails as a check rather than a timeout.
      for (const [i, party] of (shownKeys.length === data.parties.length ? data.parties : []).entries()) {
        const row = partyRows.nth(i);
        check(
          (await row.getAttribute('class')).includes(`id-${party.identity.state}`),
          `${label}: ${party.key} lacks its identity state`,
        );
        if (party.identity.state === 'doubted')
          check((await row.locator('.p-identity .doubted-label').count()) === 1, `${label}: ${party.key} not marked`);
        if (party.identity.state === 'rejectedOnly')
          check((await row.locator('.p-identity .struck').count()) === 1, `${label}: ${party.key} not struck`);
        if (asGrid) {
          check(
            (await row.locator('td.c-src').count()) === data.sources.length,
            `${label}: ${party.key} lacks a cell per source`,
          );
        }
        check(
          (await row.locator('.pc').count()) === party.occurrences.length,
          `${label}: ${party.key} shows ${await row.locator('.pc').count()} of ${party.occurrences.length} sources`,
        );
        for (const o of party.occurrences.filter((x) => x.byState.doubted).slice(0, 3)) {
          const cell = row.locator(`.pc[data-source="${o.source}"] .doubted-label`);
          check((await cell.count()) === 1, `${label}: ${party.key} in ${o.source} lacks the doubted label`);
        }
      }
      check(await noSideways(page), `${label}: sideways scroll`);
      await page.done(label);
    }
  }
}

for (const vp of [WIDE, NARROW]) {
  const page = await open('regular/', vp);
  check(await page.locator('#projection').isVisible(), 'empty build must offer local import');
  await page.locator('#projection').setInputFiles(resolve(HERE, '../../../tests/fixtures/musterland.json'));
  await page.locator('#error').waitFor();
  check(!(await page.locator('#work').isVisible()), 'invented projection reached regular page');
  await page.done('regular');
}
await workPage('musterland', '', musterland);
await workPage('stress', '?data=/test/stress.json', stress);
{
  const page = await open('?data=/test/stress.json', WIDE);
  const field = page.locator('#part-query');
  const label = await page.locator('#list tr.part .t').first().innerText();
  await field.fill(label.trim().slice(0, 3));
  check((await page.locator('#list tr.part:visible').count()) > 0, 'matching part');
  check(
    await page.locator('#nk-section, #parties').evaluateAll((nodes) => nodes.every((n) => n.hidden)),
    'source scope hidden during search',
  );
  const term = await field.inputValue();
  const matches = await page.locator('#list tr.part:visible').count();
  await page.locator('#lang').click();
  await page.waitForFunction(() => document.documentElement.lang === 'en');
  check((await field.inputValue()) === term, 'language switch lost part search');
  check((await page.locator('#list tr.part:visible').count()) === matches, 'language switch changed matches');
  check(!new URL(page.url()).hash.includes(encodeURIComponent(term)), 'local query leaked to URL');
  await field.fill('');
  check(await page.locator('#part-total').isHidden(), 'duplicate total after clearing');
  check(await page.locator('#nk-section').isVisible(), 'restore source scope');
  const middle = page.locator('#list tr.part').nth(Math.floor((await page.locator('#list tr.part').count()) / 2));
  const key = await middle.getAttribute('data-k');
  await page.setViewportSize(NARROW);
  await page.evaluate((k) => {
    location.hash = new URLSearchParams({ part: k }).toString();
  }, key);
  const detail = page.locator('#list tr.detail-row .where');
  await detail.waitFor();
  const box = await detail.boundingBox();
  check(box && box.y >= 0 && box.y < NARROW.height, 'linked part: source starts outside viewport');
  await page.done('part search');
}

// Musterland answers the four task questions in words the reader sees.
{
  const page = await open('', WIDE);
  const text = flat(await page.locator('main').innerText());
  check(text.includes('15 von 18 Quellenteilen offen'), 'task decide: open count');
  check(text.includes('Gesamtverzeichnis der Briefe in Musterland'), 'task decide: first doubted source');
  check(text.includes('2 von 40') && text.includes('54 von 55'), 'task completeness: known shares');
  check(text.includes('bezweifelt von Archivist, Stadtarchiv Musterstadt'), 'task producers: who doubted');
  // Which parties occur in which sources and how firmly are they identified.
  const partyText = async (key) => {
    const row = page.locator(`#parties-list .party[data-party="${key}"]`);
    return (await row.count()) ? flat(await row.innerText()) : '';
  };
  const duke = await partyText('mustermund');
  check(duke.includes('Herzog Mustermund') && duke.includes('2 Kandidaten offen'), `task parties: duke "${duke}"`);
  check(duke.includes('Rolle offen'), 'task parties: the open role of the duke');
  const anna = await partyText('anna');
  check(anna.includes('ohne Treffer') && anna.includes('nicht geprüft'), `task parties: Anna's gaps "${anna}"`);
  const carl = await partyText('carl');
  check(carl.includes('laut Quelle'), `task parties: Carl "${carl}"`);
  const library = await partyText('library');
  check(library.includes('identifiziert'), `task parties: the library "${library}"`);
  await page.done('tasks');
}

// The parties by keyboard: one tab stop per party, the arrows move along a party and between parties, and the
// tooltip of a cell shows on focus.
for (const vp of [WIDE, NARROW]) {
  const label = `parties keyboard ${vp.width}`;
  const page = await open('', vp);
  const stops = page.locator('#parties-list [tabindex="0"]');
  check((await stops.count()) === musterland.parties.length, `${label}: ${await stops.count()} tab stops`);
  if ((await stops.count()) === 0) {
    await page.done(label);
    continue;
  }
  await stops.first().focus();
  const at = () => page.evaluate(() => document.activeElement?.closest('.party')?.dataset.party);
  const firstKey = musterland.parties[0].key;
  check((await at()) === firstKey, `${label}: focus not in the first party`);
  await page.keyboard.press('ArrowRight');
  check(
    await page.evaluate(() => document.activeElement?.classList.contains('pc')),
    `${label}: ArrowRight does not reach a source cell`,
  );
  const tip = await page.evaluate(() => document.activeElement?.dataset.tip ?? '');
  check(tip.length > 0, `${label}: the cell has no tooltip`);
  await page.keyboard.press('ArrowDown');
  check((await at()) === musterland.parties[1].key, `${label}: ArrowDown does not reach the next party`);
  await page.keyboard.press('ArrowUp');
  check((await at()) === firstKey, `${label}: ArrowUp does not return`);
  check(
    (await page.locator('#parties-list .party').first().locator('[tabindex="0"]').count()) === 1,
    `${label}: a party keeps more or less than one tab stop`,
  );
  await page.done(label);
}

// Filters dim and never remove; Escape clears them.
{
  const page = await open('', WIDE);
  const e = expected(musterland);
  await page.locator('#bar .key[data-status="doubted"]').click();
  check((await page.locator('#list tr.part').count()) === e.total, 'filter status: rows removed');
  check((await dimmedRows(page)) === e.total - e.byStatus.doubted, 'filter status: wrong rows dimmed');
  check(page.url().includes('status=doubted'), 'filter status: address lacks status');
  await page.keyboard.press('Escape');
  check((await dimmedRows(page)) === 0, 'filter status: Escape does not clear');

  await page.selectOption('#holder-filter', 'archive');
  const archive = e.parts.filter((p) => p.source.holder === 'archive').length;
  check((await dimmedRows(page)) === e.total - archive, 'filter holder: wrong rows dimmed');
  await page.keyboard.press('Escape');

  await page.locator('#samples .producer[data-producer="person"]').click();
  const person = e.parts.filter((p) => p.row.proof.producerKind === 'person').length;
  check((await dimmedRows(page)) === e.total - person, 'filter producer: wrong rows dimmed');
  await page.keyboard.press('Escape');

  const item = page.locator('#matrix .m-item').first();
  const source = await item.getAttribute('data-source');
  const kind = await item.getAttribute('data-kind');
  await item.click();
  const hit = e.parts.filter((p) => p.source.key === source && p.row.notKnowing === kind).length;
  check((await dimmedRows(page)) === e.total - hit, 'filter matrix: wrong rows dimmed');
  check((await item.getAttribute('aria-pressed')) === 'true', 'filter matrix: item not pressed');
  await page.keyboard.press('Escape');
  check((await dimmedRows(page)) === 0, 'filter matrix: Escape does not clear');
  await page.done('filters');
}

// Old address keys still resolve, a dropped view key is ignored.
{
  const page = await open('#verwahrer=archive&ansicht=tabelle', WIDE);
  check((await page.inputValue('#holder-filter')) === 'archive', 'address: old holder key does not resolve');
  check(!page.url().includes('ansicht') && !page.url().includes('view='), 'address: view key is written back');
  await page.done('address');
}

// Keyboard paths: the bar is one tab stop with arrow keys, a key and a cell filter, focus shows the tooltip.
{
  const page = await open('', WIDE);
  const cells = page.locator('#bar .cell[data-k]');
  await cells.first().focus();
  await page.keyboard.press('ArrowRight');
  const second = await cells.nth(1).evaluate((c) => c === document.activeElement);
  check(second, 'keyboard: ArrowRight does not move along the bar');
  await page.keyboard.press('Enter');
  check((await dimmedRows(page)) > 0, 'keyboard: Enter on a cell does not filter');
  await page.keyboard.press('Escape');
  await page.locator('#bar .key[data-status="proposal"]').focus();
  await page.keyboard.press('Shift+Tab');
  await page.keyboard.press('Tab');
  check(await page.locator('#tip').isVisible(), 'keyboard: focus does not show the tooltip of a key');
  await page.keyboard.press('Space');
  check(
    (await page.locator('#bar .key[data-status="proposal"]').getAttribute('aria-pressed')) === 'true',
    'keyboard: Space on a key',
  );
  await page.keyboard.press('Escape');

  // A row opens its detail directly below itself with Enter; Escape closes it and returns the focus.
  const row = page.locator('#list tr.part').first();
  await row.focus();
  await page.keyboard.press('Enter');
  const k = await row.getAttribute('data-k');
  const detail = page.locator(`#detail-${k}`);
  check(await detail.isVisible(), 'detail: Enter does not open the detail');
  check(
    await page.evaluate((key) => {
      const r = document.querySelector(`tr.part[data-k="${key}"]`);
      return r?.nextElementSibling?.matches('[data-detail]') ?? false;
    }, k),
    'detail: not directly below its row',
  );
  await page.keyboard.press('Escape');
  check(!(await detail.isVisible().catch(() => false)), 'detail: Escape does not close');
  check(
    await page.evaluate((key) => document.activeElement?.matches(`tr.part[data-k="${key}"]`) ?? false, k),
    'detail: focus does not return to the row',
  );
  await page.done('keyboard');
}

// At 360 px the detail opens below its row and the row stays in view.
{
  const page = await open('', NARROW);
  const row = page.locator('#list tr.part').nth(1);
  await row.scrollIntoViewIfNeeded();
  await row.click();
  const k = await row.getAttribute('data-k');
  const box = await row.boundingBox();
  check(box && box.y >= 0 && box.y + box.height <= NARROW.height, 'narrow detail: the row leaves the view');
  check(await page.locator(`#detail-${k}`).isVisible(), 'narrow detail: detail not shown');
  check(await noSideways(page), 'narrow detail: sideways scroll');
  await page.done('narrow detail');
}

// The language switch re-renders the page in the other language and keeps the filter.
{
  const page = await open('#status=doubted', WIDE);
  await page.locator('#lang').click();
  await page.waitForFunction(() => document.documentElement.lang === 'en', null, { timeout: 5000 }).catch(() => {});
  check((await page.getAttribute('html', 'lang')) === 'en', 'language: html lang not switched');
  check(flat(await page.locator('#lead').innerText()).includes('of 18'), 'language: lead not in English');
  check((await dimmedRows(page)) > 0, 'language: filter lost');
  check(await page.locator('#lang').evaluate((b) => b === document.activeElement), 'language: focus lost');
  await page.done('language');
}

// Two cases offer a case switch.
{
  const page = await open('?cases=/test/two.json', WIDE);
  check(await page.locator('#case').isVisible(), 'cases: no case switch');
  await page.selectOption('#case', 'second');
  await page.waitForFunction(() => document.getElementById('title')?.textContent === 'Zweiter Fall');
  check(page.url().includes('case=second'), 'cases: address lacks the case');
  await page.done('cases');
}

// Empty and error states.
for (const [vpName, vp] of [
  ['wide', WIDE],
  ['narrow', NARROW],
]) {
  const empty = await open('?data=/test/empty.json', vp);
  check((await empty.evaluate(() => document.body.dataset.ready)) === 'empty', `empty ${vpName}: state`);
  check((await empty.locator('#lead').innerText()).length > 0, `empty ${vpName}: no sentence`);
  check((await empty.locator('#list tr').count()) === 0, `empty ${vpName}: list rows`);
  await empty.done(`empty ${vpName}`);

  const bad = await open('?data=/test/bad.json', vp, { expectErrors: true });
  check((await bad.evaluate(() => document.body.dataset.ready)) === 'error', `contract ${vpName}: state`);
  check(await bad.locator('#error').isVisible(), `contract ${vpName}: no message`);
  check(!(await bad.locator('#work').isVisible()), `contract ${vpName}: work page still shown`);
  await bad.done(`contract ${vpName}`);

  const missing = await open('?data=/test/missing.json', vp, { expectErrors: true });
  check((await missing.evaluate(() => document.body.dataset.ready)) === 'error', `missing ${vpName}: state`);
  check(await missing.locator('#error').isVisible(), `missing ${vpName}: no message`);
  await missing.done(`missing ${vpName}`);
}

await browser.close();
server.close();
for (const f of failures) console.log(`FAIL ${f}`);
console.log(`acceptance checks passed ${checks - failures.length} of ${checks}`);
process.exit(failures.length ? 1 : 0);
