// Unit checks of the pure parts of the viewer: address state, mark language and scaling, floor plan and the
// contract check. They run on the committed projection of the invented case, so every survey state, status and
// producer kind occurs. Run with `npm test`.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { contractProblems, type Projection } from '../src/contract.ts';
import { type ModelLabels, ROLE_PATH, type RoleKey, wordsFor } from '../src/labels.ts';
import { layout, type Plate } from '../src/layout.ts';
import {
  CAP,
  columnsOf,
  fold,
  marksOf,
  PRODUCER_KEYS,
  STATUS_KEYS,
  SURVEY_KEYS,
  stepFor,
  textureOf,
} from '../src/marks.ts';
import { readHash, writeHash } from '../src/state.ts';

const data = JSON.parse(
  readFileSync(new URL('../public/cases/musterland.json', import.meta.url), 'utf-8'),
) as Projection;
const columns = new Map(data.sources.map((s) => [s.key, columnsOf(s)]));
const all = [...columns.values()].flat();

test('the fragment keys of the Depot view resolve to the new keys', () => {
  const state = readHash('#verwahrer=archive&zustand=laut-quelle-keine&quelle=catalogue&ansicht=tabelle');
  assert.equal(state.holder, 'archive');
  assert.equal(state.state, 'absenceStated');
  assert.equal(state.source, 'catalogue');
  assert.equal(state.view, 'table');
  assert.equal(writeHash(state), '#view=table&holder=archive&state=absenceStated&source=catalogue');
});

test('every old state key maps to a survey key and an unknown value is dropped', () => {
  const map = {
    uebernommen: 'taken',
    'nicht-uebernommen': 'inSource',
    unbekannt: 'notCounted',
    'nicht-angesehen': 'notChecked',
    'ohne-treffer': 'noResult',
    'laut-quelle-keine': 'absenceStated',
  };
  for (const [old, now] of Object.entries(map)) assert.equal(readHash(`#zustand=${old}`).state, now);
  assert.equal(readHash('#state=bogus&status=bogus&producer=bogus').state, null);
  assert.equal(readHash('#status=bogus').status, null);
  assert.equal(writeHash(readHash('')), '');
});

test('the address state round-trips', () => {
  const hash = '#case=b&view=table&holder=h&state=taken&status=doubted&producer=llmAgent&source=s';
  assert.equal(writeHash(readHash(hash)), hash);
});

test('a column never exceeds the cap and its marks sum to its entries', () => {
  for (const col of all) {
    const marks = marksOf(col);
    assert.ok(marks.length <= CAP + 2, `${col.key} has ${marks.length} marks`);
    const solid = marks.filter((m) => m.style === 'solid').reduce((a, m) => a + m.weight, 0);
    const hollow = marks.filter((m) => m.style === 'hollow').reduce((a, m) => a + m.weight, 0);
    const row = col.row;
    if (row.kind === 'reach') {
      assert.equal(solid, row.taken, col.key);
      assert.equal(hollow, row.inSource === null ? 0 : row.inSource - (row.taken ?? 0), col.key);
    } else assert.equal(solid + hollow, 0, col.key);
  }
  assert.equal(stepFor(100), 1);
  assert.equal(stepFor(101), 10);
  assert.equal(stepFor(211000), 10000);
});

test('every survey state, status and producer kind is drawn by the invented case', () => {
  const states = new Set(all.flatMap((c) => [...c.survey]));
  for (const k of ['taken', 'inSource', 'notCounted', 'notChecked', 'noResult', 'absenceStated']) {
    assert.ok(states.has(k as never), k);
  }
  const statuses = new Set(all.map((c) => c.status));
  for (const k of ['proposal', 'confirmed', 'doubted', 'rejected']) assert.ok(statuses.has(k as never), k);
  const producers = new Set(all.map((c) => c.producer));
  for (const k of ['person', 'ruleProgram', 'llmAgent']) assert.ok(producers.has(k as never), k);
});

test('each kind of not-knowing takes a form of its own', () => {
  const formOf = (key: string) => {
    const col = all.find((c) => c.key === key);
    assert.ok(col, key);
    return JSON.stringify([col.solid > 0, col.hollow > 0, col.cap, col.frame, col.slot]);
  };
  // not counted, not checked, searched without result, absence stated, nothing taken: five distinct forms.
  const forms = ['reach-portal', 'empty-parish', 'empty-cv', 'empty-stated', 'v-reach-inventory'].map(formOf);
  assert.equal(new Set(forms).size, forms.length);
  assert.equal(textureOf('confirmedByRule'), textureOf('confirmed'));
  assert.notEqual(textureOf('proposal'), textureOf('doubted'));
});

test('plates do not overlap and every plot lies on its plate', () => {
  const plates: Plate[] = layout(data.holders, data.sources, columns, 1.6);
  assert.equal(plates.length, data.holders.length);
  for (const [i, a] of plates.entries()) {
    for (const b of plates.slice(i + 1)) {
      const apart = a.x + a.w <= b.x || b.x + b.w <= a.x || a.z + a.d <= b.z || b.z + b.d <= a.z;
      assert.ok(apart, `${a.holder.key} overlaps ${b.holder.key}`);
    }
    for (const plot of a.plots) {
      assert.ok(plot.x >= a.x && plot.x + plot.w <= a.x + a.w + 1e-9, `${plot.src.key} inside ${a.holder.key} in x`);
      assert.ok(plot.z >= a.z && plot.z + plot.d <= a.z + a.d + 1e-9, `${plot.src.key} inside ${a.holder.key} in z`);
    }
  }
  const placed = plates.filter((p) => p.placed).map((p) => p.holder.key);
  assert.deepEqual(placed.sort(), ['archive', 'museum']);
  // The museum lies west of the archive in the fixture, so its plate stands to the left.
  const at = (k: string) => plates.find((p) => p.holder.key === k) as Plate;
  assert.ok(at('museum').x < at('archive').x);
});

test('the contract check accepts the projection and names faults', () => {
  assert.deepEqual(contractProblems(data), []);
  assert.deepEqual(contractProblems(null), ['the file holds no JSON object']);
  assert.match(contractProblems({ ...data, contract: 'x' }).join(), /contract x/);
  const twice = { ...data, sources: [data.sources[0], data.sources[0]] };
  assert.match(contractProblems(twice).join(), /twice/);
  const stray = { ...data, sources: [{ ...data.sources[0], holder: 'nobody' }] };
  assert.match(contractProblems(stray).join(), /unknown holder/);
});

test('search folding matches the build', () => {
  assert.equal(fold('Gesamtverzeichnis Ölbild Straße Éva'), 'gesamtverzeichnis oelbild strasse eva');
  for (const src of data.sources) assert.equal(src.search, fold(src.search), src.key);
});

const LABELS = JSON.parse(readFileSync(new URL('../../design/labels.json', import.meta.url), 'utf-8')) as ModelLabels;

test('the interface language round-trips through the address and an unknown one is dropped', () => {
  assert.equal(readHash('#lang=en').lang, 'en');
  assert.equal(readHash('#lang=fr').lang, null);
  assert.equal(writeHash(readHash('#view=table&lang=en')), '#view=table&lang=en');
});

test('every role word comes from design/labels.json and one state has one word', () => {
  for (const lang of ['de', 'en'] as const) {
    const w = wordsFor(lang, LABELS);
    for (const [key, path] of Object.entries(ROLE_PATH) as [RoleKey, string][]) {
      const entry = LABELS.roles[path] ?? LABELS.pageRoles[path];
      assert.ok(entry, path);
      assert.equal(w.role[key].word, entry.word[lang], `${lang} ${key}`);
      assert.ok(w.role[key].sign, `${lang} ${key} has a sign name`);
    }
    // The gap states read the same in the legend, the table and the detail.
    assert.equal(w.rowState.notChecked, w.role.notChecked.word);
    assert.equal(w.rowState.noResult, w.role.noResult.word);
    assert.equal(w.rowState.absenceStated, w.role.absenceStated.word);
    for (const group of [SURVEY_KEYS, STATUS_KEYS, PRODUCER_KEYS] as RoleKey[][]) {
      const words = group.map((k) => w.role[k].word);
      assert.equal(new Set(words).size, words.length, `${lang} words of a group are distinct`);
    }
  }
});

test('the drifted words are gone and the AI role keeps its word', () => {
  const de = wordsFor('de', LABELS);
  const all = JSON.stringify(Object.values(de.role)) + JSON.stringify(de.rowState);
  for (const old of ['angezweifelt', 'laut Quelle keine', 'nicht angesehen', 'LLM-Agent'])
    assert.ok(!all.includes(old), old);
  assert.equal(de.role.llmAgent.word, 'KI-erzeugt');
  assert.equal(wordsFor('en', LABELS).role.llmAgent.word, 'AI-generated');
});

test('a tooltip is one short line without a code identifier', () => {
  for (const lang of ['de', 'en'] as const)
    for (const role of Object.values(wordsFor(lang, LABELS).role)) {
      if (role.tip === null) continue;
      assert.ok(role.tip.length <= 150, role.tip);
      assert.ok(!/\b[a-z][\w-]*:[A-Za-z]/.test(role.tip), role.tip);
      assert.ok(!role.tip.includes('\n'), role.tip);
    }
});

test('numbers follow the language', () => {
  // Austrian German groups thousands with a narrow space, English with a comma.
  assert.match(wordsFor('de', LABELS).num(12345), /^12[\u202f\u00a0 .]345$/);
  assert.equal(wordsFor('en', LABELS).num(12345), '12,345');
});
