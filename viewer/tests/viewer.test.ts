// Unit checks of the pure parts of the viewer: address state, the rules of the work page and the contract check. They
// run on the committed projection of the invented case, so every status, producer kind and kind of not-knowing
// occurs, and compare the open counts with the answers design-book/figures/questions.py computes. Run with `npm test`.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { contractProblems, type Projection } from '../src/contract.ts';
import { MODEL_WORD_PATH, type ModelLabels, ROLE_PATH, type RoleKey, wordsFor } from '../src/labels.ts';
import {
  AXIS_ZERO,
  axisX,
  breakdown,
  byHolder,
  MULTIPLES_FROM,
  matches,
  NK_KINDS,
  nkOf,
  OPEN,
  PRODUCER_KEYS,
  partsOf,
  STATUS_KEYS,
  SURVEY_KEYS,
  surveyOf,
} from '../src/marks.ts';
import { readHash, writeHash } from '../src/state.ts';

const data = JSON.parse(
  readFileSync(new URL('../../tests/fixtures/musterland.json', import.meta.url), 'utf-8'),
) as Projection;
const questions = JSON.parse(
  readFileSync(new URL('../../tests/fixtures/questions.json', import.meta.url), 'utf-8'),
) as {
  parts: number;
  questions: {
    decide: { byStatus: Record<string, number> };
    parties: { parties: { party: string; identity: string; sources: { records: number }[] }[] };
  };
};
const LABELS = JSON.parse(readFileSync(new URL('../../design/labels.json', import.meta.url), 'utf-8')) as ModelLabels;
const parts = partsOf(data);
const none = { status: null, holder: null, producer: null, state: null, source: null };

test('the fragment keys of the Depot view resolve to the new keys and the view key is dropped', () => {
  const state = readHash('#verwahrer=archive&zustand=laut-quelle-keine&quelle=catalogue&ansicht=tabelle');
  assert.equal(state.holder, 'archive');
  assert.equal(state.state, 'absenceStated');
  assert.equal(state.source, 'catalogue');
  assert.equal(writeHash(state), '#holder=archive&state=absenceStated&source=catalogue');
  assert.equal(writeHash(readHash('#view=table&status=doubted')), '#status=doubted');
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
  assert.equal(readHash('#lang=fr').lang, null);
  assert.equal(writeHash(readHash('')), '');
});

test('the address state round-trips', () => {
  const hash = '#case=b&holder=h&state=taken&status=doubted&producer=llmAgent&source=s&part=r&lang=en';
  assert.equal(writeHash(readHash(hash)), hash);
});

test('one part per row, sorted by status in the order of the bar', () => {
  assert.equal(parts.length, data.sources.flatMap((s) => s.rows).length);
  assert.equal(parts.length, questions.parts);
  assert.equal(new Set(parts.map((p) => p.k)).size, parts.length, 'part keys are unique');
  const order = parts.map((p) => STATUS_KEYS.indexOf(p.status));
  assert.deepEqual(
    order,
    [...order].sort((a, b) => a - b),
  );
  assert.equal(parts[0]?.status, 'doubted');
});

test('the breakdown of open parts equals the computed task answer', () => {
  const b = breakdown(parts);
  const by = questions.questions.decide.byStatus;
  assert.equal(b.total, questions.parts);
  assert.equal(b.unreviewed, by.proposal ?? 0);
  assert.equal(b.doubted, by.doubted ?? 0);
  assert.equal(b.open, (by.proposal ?? 0) + (by.doubted ?? 0));
  for (const [status, n] of Object.entries(by)) assert.equal(b.byStatus.get(status as never), n, status);
  assert.deepEqual([...OPEN].sort(), ['doubted', 'proposal']);
});

test('the survey state of a row follows its counts and its gap', () => {
  for (const p of parts) {
    const row = p.row;
    const s = surveyOf(row);
    if (row.kind === 'gap') assert.deepEqual([...s], [row.state], row.key);
    else {
      assert.equal(s.has('taken'), (row.taken ?? 0) > 0, row.key);
      assert.equal(s.has('notCounted'), row.inSource === null, row.key);
      assert.equal(s.has('inSource'), row.inSource !== null && row.inSource > (row.taken ?? 0), row.key);
    }
    const kind = nkOf(row);
    if (kind) assert.ok(NK_KINDS.includes(kind) && s.has(kind), `${row.key} shows ${kind} in the matrix`);
  }
  for (const k of NK_KINDS)
    assert.ok(
      parts.some((p) => nkOf(p.row) === k),
      `the case has ${k}`,
    );
});

test('filters narrow and combine', () => {
  assert.ok(parts.every((p) => matches(p, none)));
  const doubted = parts.filter((p) => matches(p, { ...none, status: 'doubted' }));
  assert.deepEqual(
    doubted.map((p) => p.k),
    parts.filter((p) => p.status === 'doubted').map((p) => p.k),
  );
  const nk = parts.filter((p) => matches(p, { ...none, state: 'noResult', source: 'catalogue' }));
  assert.deepEqual(
    nk.map((p) => p.k),
    ['empty-cv'],
  );
  for (const kind of PRODUCER_KEYS)
    assert.ok(
      parts.some((p) => matches(p, { ...none, producer: kind })),
      `a part of ${kind}`,
    );
});

test('the axis places zero apart, rises with each decade and stops at a million', () => {
  assert.ok(axisX(0) === AXIS_ZERO && axisX(1) > axisX(0) + 5);
  for (let d = 1; d <= 6; d += 1) assert.ok(axisX(10 ** d) > axisX(10 ** (d - 1)));
  assert.equal(axisX(10 ** 7), axisX(10 ** 6));
  assert.ok(axisX(10 ** 6) < 100);
});

test('the holders sort by open parts and a small case keeps one bar', () => {
  const groups = byHolder(parts, (k) => k);
  const open = groups.map(([, list]) => list.filter((p) => OPEN.has(p.status)).length);
  assert.deepEqual(
    open,
    [...open].sort((a, b) => b - a),
  );
  assert.equal(
    groups.reduce((n, [, list]) => n + list.length, 0),
    parts.length,
  );
  assert.ok(parts.length < MULTIPLES_FROM);
});

test('the contract check accepts the projection and names faults', () => {
  assert.deepEqual(contractProblems(data), []);
  assert.deepEqual(contractProblems(null), ['the file holds no JSON object']);
  assert.match(contractProblems({ ...data, contract: 'x' }).join(), /contract x/);
  const twice = { ...data, sources: [data.sources[0], data.sources[0]] };
  assert.match(contractProblems(twice).join(), /twice/);
  const stray = { ...data, sources: [{ ...data.sources[0], holder: 'nobody' }] };
  assert.match(contractProblems(stray).join(), /unknown holder/);
  const { parties: _, ...old } = data;
  assert.match(contractProblems(old).join(), /parties/);
  const lost = { ...data, parties: [{ ...data.parties[0], occurrences: [{ source: 'nowhere' }] }] };
  assert.match(contractProblems(lost).join(), /unknown source/);
});

test('the parties stand in the order of the build and agree with the computed answer', () => {
  const answer = questions.questions.parties.parties;
  assert.deepEqual(
    data.parties.map((p) => [p.label, p.identity.state]),
    answer.map((a) => [a.party, a.identity]),
  );
  const rank = ['doubted', 'open', 'none', 'confirmed', 'rejectedOnly'];
  const states = data.parties.map((p) => rank.indexOf(p.identity.state));
  assert.deepEqual(
    states,
    [...states].sort((a, b) => a - b),
  );
  for (const [i, p] of data.parties.entries()) {
    const records = p.occurrences.filter((o) => o.records).map((o) => o.records);
    assert.deepEqual(records.sort(), (answer[i]?.sources ?? []).map((s) => s.records).sort(), p.key);
  }
});

test('every model word of the parties comes from design/labels.json in both languages', () => {
  for (const lang of ['de', 'en'] as const) {
    const w = wordsFor(lang, LABELS);
    for (const [local, path] of Object.entries(MODEL_WORD_PATH)) {
      assert.equal(w.modelWord(local)?.word, LABELS.roles[path]?.word[lang], `${lang} ${local}`);
    }
    // Every role of the projection that the model defines has its word.
    for (const role of data.parties.flatMap((p) => p.occurrences.flatMap((o) => o.roles))) {
      const local = role.key.split('#').pop() ?? '';
      if (role.key.startsWith('https://chpollin.github.io/findbuch#')) assert.ok(w.modelWord(local), local);
    }
    assert.equal(w.identity('confirmed', '1', '0', '0').includes(lang === 'de' ? 'identifiziert' : 'identified'), true);
    assert.equal(w.identity('open', '2', '0', '0'), lang === 'de' ? '2 Kandidaten offen' : '2 candidates open');
  }
});

test('every role word comes from design/labels.json and one state has one word', () => {
  for (const lang of ['de', 'en'] as const) {
    const w = wordsFor(lang, LABELS);
    for (const [key, path] of Object.entries(ROLE_PATH) as [RoleKey, string][]) {
      const entry = LABELS.roles[path] ?? LABELS.pageRoles[path];
      assert.ok(entry, path);
      assert.equal(w.role[key].word, entry.word[lang], `${lang} ${key}`);
    }
    for (const group of [SURVEY_KEYS, STATUS_KEYS, PRODUCER_KEYS] as RoleKey[][]) {
      const words = group.map((k) => w.role[k].word);
      assert.equal(new Set(words).size, words.length, `${lang} words of a group are distinct`);
    }
  }
  assert.equal(wordsFor('de', LABELS).role.llmAgent.word, 'KI-erzeugt');
  assert.equal(wordsFor('en', LABELS).role.llmAgent.word, 'AI-generated');
});

test('the head sentence always breaks open down', () => {
  const de = wordsFor('de', LABELS);
  assert.equal(de.lead('15', '18', '14', '1'), '15 von 18 Quellenteilen offen: 14 ungeprüft, 1 bezweifelt');
  assert.equal(de.lead('3', '5', '3', '0'), '3 von 5 Quellenteilen offen: 3 ungeprüft');
  assert.equal(de.lead('3', '3', '3', '0'), '3 Quellenteile ungeprüft');
  assert.equal(wordsFor('en', LABELS).lead('1', '1', '1', '0'), '1 unreviewed source part');
  assert.equal(
    wordsFor('en', LABELS).lead('15', '18', '14', '1'),
    '15 of 18 source parts open: 14 unreviewed, 1 doubted',
  );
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

test('numbers group thousands with a narrow space in both languages', () => {
  assert.equal(wordsFor('de', LABELS).num(211000), '211 000');
  assert.equal(wordsFor('en', LABELS).num(211000), '211 000');
  assert.equal(wordsFor('en', LABELS).num(1234567), '1 234 567');
});
