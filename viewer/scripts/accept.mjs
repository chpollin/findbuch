// Acceptance of the built viewer against its projection. Serves dist/ on the loopback interface, opens it in a
// headless Chromium and compares what the scene and the table draw with what the projection says, computed here from
// the JSON alone and not through the viewer's own modules, so that a fault shared by both cannot hide.
//
// Usage: npm run build && node scripts/accept.mjs [--shots <dir>]
// Exit code 0 only when every check passed. With --shots it writes screenshots of the states the web house rules ask
// for at 1280 x 800 and 360 x 740.
import { mkdir, readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const ROOT = resolve(fileURLToPath(import.meta.url), '../../dist');
const shotsAt = process.argv.indexOf('--shots');
const SHOTS = shotsAt > 0 ? process.argv[shotsAt + 1] : null;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };

const projection = JSON.parse(await readFile(join(ROOT, 'cases/musterland.json'), 'utf-8'));
const index = JSON.parse(await readFile(join(ROOT, 'cases/index.json'), 'utf-8'));
const emptyCase = {
  ...projection,
  case: { ...projection.case, key: 'empty', title: 'Leerer Fall' },
  holders: [],
  sources: [],
  records: [],
  links: [],
};
const secondCase = { ...projection, case: { ...projection.case, key: 'second', title: 'Zweiter Fall' } };
// Test files exist only in this server, never in dist/.
const VIRTUAL = {
  '/test/empty.json': emptyCase,
  '/test/second.json': secondCase,
  '/test/bad.json': { ...projection, contract: 'findbuch-viewer/9.9' },
  '/test/two.json': { cases: [...index.cases, { key: 'second', title: 'Zweiter Fall', file: '/test/second.json' }] },
};

const server = createServer(async (req, res) => {
  const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (VIRTUAL[path]) {
    res.writeHead(200, { 'content-type': TYPES['.json'] }).end(JSON.stringify(VIRTUAL[path]));
    return;
  }
  const file = normalize(join(ROOT, path.endsWith('/') ? `${path}index.html` : path));
  if (!file.startsWith(ROOT)) return res.writeHead(403).end();
  try {
    res
      .writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream' })
      .end(await readFile(file));
  } catch {
    res.writeHead(404).end();
  }
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const BASE = `http://127.0.0.1:${server.address().port}/`;

const failures = [];
let checks = 0;
const check = (ok, what) => {
  checks += 1;
  if (!ok) failures.push(what);
};

// What every row must look like in the scene, from the projection alone.
const TEXTURE = {
  confirmed: 'solid',
  confirmedByRule: 'solid',
  proposal: 'hatched',
  doubted: 'light',
  rejected: 'outline',
};
const GLYPH = { person: 0, ruleProgram: 1, llmAgent: 2 };
function expected(row, statusFilter = null) {
  const reach = row.kind === 'reach';
  const rejected = row.proof.status === 'rejected';
  const drawn = !rejected;
  return {
    solid: reach && drawn ? row.taken : 0,
    hollow: reach && drawn && row.inSource !== null ? row.inSource - row.taken : 0,
    capLayers: reach && drawn && row.inSource === null ? 3 : 0,
    frame: drawn && row.kind === 'gap' && row.state === 'notChecked',
    slot: drawn && row.state === 'noResult' ? 'x' : drawn && row.state === 'absenceStated' ? 'dash' : null,
    plateTexture: TEXTURE[row.proof.status],
    glyph: row.proof.producerKind ? GLYPH[row.proof.producerKind] + (row.proof.status === 'doubted' ? 3 : 0) : null,
    hidden: rejected && statusFilter !== 'rejected',
  };
}

// The installed Chrome by default, so that no browser download is needed; PLAYWRIGHT_CHANNEL=chromium uses the bundled one.
const browser = await chromium.launch({
  channel: process.env.PLAYWRIGHT_CHANNEL ?? 'chrome',
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});
const ready = (page) => page.waitForFunction(() => document.body.dataset.ready, null, { timeout: 30000 });
const summary = (page) => page.evaluate(() => window.findbuchViewer?.scene?.summary() ?? null);
const shot = async (page, name) => {
  if (!SHOTS) return;
  await page.waitForTimeout(150);
  await page.screenshot({ path: join(SHOTS, `${name}.png`) });
};
if (SHOTS) await mkdir(SHOTS, { recursive: true });

const rows = projection.sources.flatMap((s) => s.rows.map((r) => ({ src: s, row: r })));

for (const [label, viewport] of [
  ['wide', { width: 1280, height: 800 }],
  ['narrow', { width: 360, height: 740 }],
]) {
  const page = await browser.newPage({ viewport });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));

  // The landscape draws every row as the projection states it.
  await page.goto(BASE);
  await ready(page);
  check((await page.evaluate(() => document.body.dataset.ready)) === 'scene', `${label}: the scene is built`);
  const s = await summary(page);
  for (const { src, row } of rows) {
    const got = s?.columns[row.key];
    const want = expected(row);
    if (!got) {
      check(false, `${label}: row ${row.key} has no column`);
      continue;
    }
    check(got.source === src.key && got.holder === src.holder, `${label}: ${row.key} stands on ${src.holder}`);
    for (const k of Object.keys(want)) {
      check(
        JSON.stringify(got[k]) === JSON.stringify(want[k]),
        `${label}: ${row.key} ${k} is ${JSON.stringify(got[k])}, expected ${JSON.stringify(want[k])}`,
      );
    }
  }
  check(Object.keys(s?.columns ?? {}).length === rows.length, `${label}: one column per row`);
  for (const h of projection.holders) {
    const plate = s?.plates[h.key];
    const n = projection.sources.filter((x) => x.holder === h.key).length;
    check(plate?.plots === n, `${label}: plate ${h.key} carries ${n} plots`);
    check(plate?.placed === Boolean(h.place), `${label}: plate ${h.key} placed ${Boolean(h.place)}`);
    check(plate?.floor === (h.kind !== 'none'), `${label}: plate ${h.key} floor`);
  }
  // Every legend entry names a state, status or producer that occurs; the rejected one only through its filter.
  const legend = await page.$$eval('#legend button[data-filter]', (bs) =>
    bs.map((b) => `${b.dataset.filter}:${b.dataset.value}`),
  );
  for (const k of ['taken', 'inSource', 'notCounted', 'notChecked', 'noResult', 'absenceStated'])
    check(legend.includes(`state:${k}`), `${label}: legend has state ${k}`);
  for (const k of ['confirmed', 'proposal', 'doubted', 'rejected'])
    check(legend.includes(`status:${k}`), `${label}: legend has status ${k}`);
  for (const k of ['person', 'ruleProgram', 'llmAgent'])
    check(legend.includes(`producer:${k}`), `${label}: legend has producer ${k}`);
  // The AI sign is the violet sparkle with its word, and its entry leads the origin group.
  const ki = await page.$eval('#legend button[data-value="llmAgent"]', (b) => ({
    text: b.textContent,
    name: b.getAttribute('aria-label'),
    first: b === b.parentElement?.querySelector('button'),
    use: b.querySelector('use')?.getAttribute('href'),
  }));
  check(ki.text === 'KI' && ki.name === 'KI-erzeugt' && ki.first && ki.use === '#m-llmAgent', `${label}: legend KI`);
  check((await page.textContent('#legend')).includes('Bezweifelt'), `${label}: the doubted word is the model word`);
  await shot(page, `${label}-landscape`);

  // A filter dims and never removes: the doubted filter dims every other drawn row, the table keeps its length.
  const tableRows = rows.length + projection.sources.filter((x) => !x.rows.some((r) => r.whole)).length;
  await page.click('#legend button[data-value="doubted"]');
  const d = await summary(page);
  for (const { row } of rows) {
    const want = expected(row);
    check(d.columns[row.key].hidden === want.hidden, `${label}: doubted filter keeps ${row.key} hidden ${want.hidden}`);
    check(
      d.columns[row.key].dimmed === (!want.hidden && row.proof.status !== 'doubted'),
      `${label}: doubted filter dims ${row.key}`,
    );
  }
  check(Object.keys(d.columns).length === rows.length, `${label}: the filter removes no column`);
  check((await page.$$('#table tr[data-source]')).length === tableRows, `${label}: the table keeps ${tableRows} rows`);
  check(/status=doubted/.test(await page.evaluate(() => location.hash)), `${label}: the filter enters the address`);
  check(
    (await page.textContent('#legend-count')) === '1 Angabe' && (await page.isVisible('#legend-count')),
    `${label}: the pressed filter counts its rows`,
  );
  check(
    await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth),
    `${label}: the page never grows wider than the screen`,
  );
  await shot(page, `${label}-filter-doubted`);

  // Rejected rows appear only under their own filter, as a dashed plate.
  await page.click('#legend button[data-value="rejected"]');
  const r = await summary(page);
  for (const { row } of rows.filter((x) => x.row.proof.status === 'rejected')) {
    check(
      !r.columns[row.key].hidden && !r.columns[row.key].dimmed,
      `${label}: rejected ${row.key} shows under its filter`,
    );
  }
  await page.click('#legend button[data-value="rejected"]');

  // A source opens its detail from the scene by keyboard, and closes with Escape. Every address is loaded afresh,
  // since a change of the fragment alone would keep the page and test the hashchange path instead of the start.
  const load = async (url) => {
    await page.goto('about:blank');
    await page.goto(url);
    await ready(page);
  };
  await load(`${BASE}#source=v-union`);
  await ready(page);
  check(await page.isVisible('#detail h2'), `${label}: the source in the address opens its detail`);
  check((await page.textContent('#detail h2')).includes('Gesamtverzeichnis'), `${label}: the detail names the source`);
  check((await page.$$('#detail .rows > li')).length === 3, `${label}: the detail lists the three rows of the source`);
  await shot(page, `${label}-detail`);
  await page.focus('#scene');
  await page.keyboard.press('Escape');
  check(!(await page.isVisible('#detail')), `${label}: Escape closes the detail`);
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('Enter');
  check(await page.isVisible('#detail h2'), `${label}: arrow and Enter open a source`);
  check((await page.textContent('#live')).length > 0, `${label}: the cursor is announced`);

  // The fragment keys of the Depot view still resolve and are written back in the new keys.
  await load(`${BASE}#verwahrer=_none&zustand=nicht-angesehen&ansicht=tabelle`);
  check(
    (await page.evaluate(() => location.hash)) === '#view=table&holder=_none&state=notChecked',
    `${label}: old fragment keys resolve`,
  );
  check(await page.isVisible('#table'), `${label}: ansicht=tabelle opens the table`);
  const muted = await page.$$eval('#table tr[data-source]', (trs) =>
    trs.filter((t) => !t.classList.contains('muted')).map((t) => t.dataset.key ?? `source:${t.dataset.source}`),
  );
  const hit = ({ src, row }) => src.holder === '_none' && row.state === 'notChecked' && row.proof.status !== 'rejected';
  const want = projection.sources.flatMap((src) => [
    ...(src.rows.some((r) => r.whole) ? [] : src.rows.some((row) => hit({ src, row })) ? [`source:${src.key}`] : []),
    ...src.rows.filter((row) => hit({ src, row })).map((row) => row.key),
  ]);
  check(want.length >= 2, `${label}: the fragment test covers a whole source and a part`);
  check(
    JSON.stringify(muted) === JSON.stringify(want),
    `${label}: the table mutes all but ${want.join(', ') || 'nothing'}, got ${muted.join(', ')}`,
  );
  // The head of the origin column names the producer most rows share; only rows that differ carry a sign.
  const head = await page.textContent('#table thead th.origin');
  check(/^Herkunft:/.test(head ?? ''), `${label}: the table names the origin in its head (${head})`);
  const produced = projection.sources.flatMap((x) => x.rows).filter((row) => !row.restricted && row.proof.producerKind);
  const tally = {};
  for (const row of produced) tally[row.proof.producerKind] = (tally[row.proof.producerKind] ?? 0) + 1;
  const dominant = Object.entries(tally).sort((a, b) => b[1] - a[1])[0]?.[0];
  const marked = (await page.$$('#table tbody td.origin .mark')).length;
  check(
    marked === produced.filter((row) => row.proof.producerKind !== dominant).length,
    `${label}: ${marked} rows name an origin that differs from ${dominant}`,
  );
  await shot(page, `${label}-table`);

  // The language switch rebuilds the page in English, keeps the view and enters the address.
  await page.click('#lang');
  await page.waitForFunction(() => document.documentElement.lang === 'en' && document.body.dataset.ready);
  check(/lang=en/.test(await page.evaluate(() => location.hash)), `${label}: the language enters the address`);
  check(/view=table/.test(await page.evaluate(() => location.hash)), `${label}: the language switch keeps the view`);
  check(
    (await page.textContent('#table thead th.origin'))?.startsWith('Origin:'),
    `${label}: the table speaks English`,
  );
  check((await page.textContent('#lang')) === 'Deutsch', `${label}: the switch offers German`);
  check((await page.evaluate(() => document.activeElement?.id)) === 'lang', `${label}: focus stays on the switch`);
  await shot(page, `${label}-table-en`);
  await load(`${BASE}#lang=en`);
  check(
    (await page.textContent('#legend button[data-value="llmAgent"]')) === 'AI' &&
      (await page.textContent('#legend')).includes('Doubted'),
    `${label}: the English legend uses the model words`,
  );
  await shot(page, `${label}-landscape-en`);
  await load(`${BASE}#lang=en&source=v-union`);
  check((await page.textContent('#detail')).includes('Doubted on'), `${label}: the English detail`);
  await shot(page, `${label}-detail-en`);

  // Search dims what does not match and never enters the address.
  await load(BASE);
  await page.fill('#search', 'Gesamtverzeichnis');
  const q = await summary(page);
  check(
    Object.values(q.columns)
      .filter((c) => !c.dimmed && !c.hidden)
      .every((c) => c.source === 'v-union'),
    `${label}: search dims other sources`,
  );
  check(
    !(await page.evaluate(() => location.hash)).includes('Gesamt'),
    `${label}: the search stays out of the address`,
  );

  // Without WebGL 2 the table is the view, with one line saying why.
  const plain = await browser.newPage({ viewport });
  await plain.addInitScript(() => {
    const get = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (kind, ...rest) {
      return kind === 'webgl2' ? null : get.call(this, kind, ...rest);
    };
  });
  await plain.goto(BASE);
  await ready(plain);
  check(
    (await plain.evaluate(() => document.body.dataset.ready)) === 'table',
    `${label}: without WebGL the page keeps the table`,
  );
  check(await plain.isVisible('#table'), `${label}: without WebGL the table shows`);
  check((await plain.textContent('#error')).includes('WebGL 2'), `${label}: without WebGL one line says why`);
  check(!(await plain.isVisible('#views')), `${label}: without WebGL no dead view switch`);
  await shot(plain, `${label}-no-webgl`);
  await plain.close();

  // An empty case, a projection of another contract version, and the case switch.
  await page.goto(`${BASE}?data=/test/empty.json`);
  await ready(page);
  check(await page.isVisible('#empty'), `${label}: an empty case says so`);
  await shot(page, `${label}-empty`);
  await page.goto(`${BASE}?data=/test/bad.json`);
  await page.waitForSelector('#error:not([hidden])');
  check(
    (await page.textContent('#error')).includes('Fassung des Viewers'),
    `${label}: another contract version is refused`,
  );
  check(
    !(await page.isVisible('#views')) && !(await page.isVisible('#search')) && !(await page.isVisible('#lang')),
    `${label}: a refused projection leaves no dead control`,
  );
  await shot(page, `${label}-error`);
  await page.goto(`${BASE}?cases=/test/two.json`);
  await ready(page);
  check(await page.isVisible('#case'), `${label}: two cases show the case switch`);
  await page.selectOption('#case', 'second');
  await page.waitForFunction(() => document.title === 'Zweiter Fall');
  check(/case=second/.test(await page.evaluate(() => location.hash)), `${label}: the case enters the address`);

  check(errors.length === 0, `${label}: no page errors (${errors.join('; ')})`);
  await page.close();
}

await browser.close();
server.close();
for (const f of failures) console.log(`FAIL ${f}`);
console.log(`acceptance checks passed ${checks - failures.length} of ${checks}`);
process.exit(failures.length ? 1 : 0);
