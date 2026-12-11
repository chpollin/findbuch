'use strict';
// Writes stress.json, an invented stress case for the work page: about 300 sources across about 40 holders, one source
// of 211,000 entries, many of unknown size, and sixteen invented parties in every identity state. Every name, number
// and authority address is invented, and the authority addresses lie under example.org. The file follows contract
// findbuch-viewer/0.2 (model/viewer.schema.json) for holders, sources, rows, proofs and parties. It lists no records,
// so the counts of records per party and source stand without the records they count.
//
// Usage: node make_stress.cjs   (deterministic, the seed is fixed)
const fs = require('node:fs');
const path = require('node:path');

// Mulberry32: a small seeded generator, so that the file is the same on every run.
let seed = 20261211;
function rand() {
  seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
const pick = (list) => list[Math.floor(rand() * list.length)];
function weighted(pairs) {
  const total = pairs.reduce((a, [, w]) => a + w, 0);
  let r = rand() * total;
  for (const [v, w] of pairs) { r -= w; if (r <= 0) return v; }
  return pairs.at(-1)[0];
}

const STEMS = ['Musterau', 'Beispielbach', 'Probenheim', 'Testfeld', 'Exempelburg', 'Fiktivstadt', 'Annahmsdorf', 'Platzhalting',
  'Vorlagenberg', 'Entwurfsee', 'Skizzenhain', 'Modellingen', 'Attrappenau', 'Schablonsdorf', 'Mustereck', 'Beispielsried',
  'Probstal', 'Ersatzwald', 'Fiktivhausen', 'Gedachtsheim'];
const HOLDER_KINDS = ['Stadtarchiv', 'Landesarchiv', 'Pfarrarchiv', 'Bibliothek', 'Museum', 'Universitätsbibliothek', 'Gemeindearchiv', 'Stiftsarchiv'];
const SOURCE_KINDS = ['Findbuch', 'Inventar', 'Katalog', 'Register', 'Verzeichnis', 'Nachlassverzeichnis', 'Bestandsübersicht',
  'Bilddatenbank', 'Repertorium', 'Zugangsbuch', 'Kartei', 'Briefverzeichnis'];
const OBJECTS = ['der Urkunden', 'der Briefe', 'der Akten', 'der Fotografien', 'der Karten', 'der Handschriften', 'der Drucke',
  'der Zeitungsausschnitte', 'der Rechnungen', 'der Protokolle'];

const holders = [];
const used = new Set();
while (holders.length < 38) {
  const label = `${pick(HOLDER_KINDS)} ${pick(STEMS)}`;
  if (used.has(label)) continue;
  used.add(label);
  holders.push({ key: `h${String(holders.length + 1).padStart(2, '0')}`, label, kind: 'node', place: null });
}
holders.push({ key: '_several', label: 'mehrere Verwahrer', kind: 'several', place: null });
holders.push({ key: '_none', label: 'ohne Verwahrer', kind: 'none', place: null });

const PARTIES = [
  ['p01', 'Agnes Probst', 'person'], ['p02', 'Bruno Beispiel', 'person'], ['p03', 'Clara Muster', 'person'],
  ['p04', 'Dietrich Entwurf', 'person'], ['p05', 'Emma Vorlage', 'person'], ['p06', 'Familie Probst', 'family'],
  ['p07', 'Familie Skizze', 'family'], ['p08', 'Kloster Musterau', 'body'], ['p09', 'Zunft der Probenheimer Weber', 'body'],
  ['p10', 'Testfeld', 'place'], ['p11', 'Exempelburg', 'place'], ['p12', 'Brief', 'subject'], ['p13', 'Urkunde', 'subject'],
  ['p14', 'Felix Attrappe', 'person'], ['p15', 'Greta Schablone', 'person'], ['p16', 'Verein Modellingen', 'body'],
];
// Zipf-like weights, so that a few parties occur often and most rarely.
const PARTY_WEIGHTS = PARTIES.map((p, i) => [p[0], 1 / (i + 1)]);

const agent = { asserter: 'survey', producer: 'agent', producerKind: 'llmAgent' };
const parser = { asserter: 'survey', producer: 'parser', producerKind: 'ruleProgram' };
const expert = { asserter: 'survey', producer: 'expert', producerKind: 'person' };
let day = 1;
function proof(by) {
  const status = weighted([['proposal', 84], ['confirmed', 8], ['doubted', 5], ['rejected', 3]]);
  const base = { ...by, status, decision: null };
  if (status !== 'proposal') {
    day = (day % 27) + 1;
    base.decision = { verdict: status, on: `2026-11-${String(day).padStart(2, '0')}T10:00:00Z`, by: pick(['Archivarin, Landesarchiv Probstal', 'Editor, Projekt Musterau', 'Bibliothekar, Bibliothek Testfeld']) };
  }
  return base;
}
const producer = () => weighted([[agent, 76], [parser, 16], [expert, 8]]);

function magnitude() {
  // Entries in the source on a rough log scale: mostly tens to thousands, a few large ones.
  const exp = weighted([[0.7, 10], [1.4, 25], [2.1, 30], [2.8, 20], [3.5, 10], [4.4, 5]]);
  return Math.max(1, Math.round(10 ** (exp + rand() * 0.7)));
}

const sources = [];
const parties = {};
// [party, source, gap row] for every gap row about a party.
const gapsOf = [];
let n = 0;
const SOURCE_COUNT = 300;
// Holders get sources unevenly, a few large districts and many small ones.
const holderWeights = holders.map((h, i) => [h.key, h.kind === 'none' ? 9 : h.kind === 'several' ? 4 : 1 + 6 / (i + 1)]);
const titles = new Set();
while (sources.length < SOURCE_COUNT) {
  n += 1;
  const holder = weighted(holderWeights);
  let title = `${pick(SOURCE_KINDS)} ${pick(OBJECTS)} ${pick(STEMS)}`;
  if (titles.has(title)) title = `${title}, Teil ${n}`;
  titles.add(title);
  const key = `s${String(n).padStart(3, '0')}`;
  const rows = [];
  const shape = sources.length === 7 ? 'huge' : weighted([['counted', 52], ['uncounted', 30], ['notChecked', 9], ['noResult', 5], ['absenceStated', 4]]);
  if (shape === 'huge' || shape === 'counted' || shape === 'uncounted') {
    const inSource = shape === 'huge' ? 211000 : shape === 'counted' ? magnitude() : null;
    let taken;
    if (shape === 'huge') taken = 242;
    else if (inSource === null) taken = Math.max(1, Math.round(10 ** (rand() * 2.6)));
    else taken = weighted([[inSource, 40], [Math.round(inSource * rand()), 45], [0, 15]]);
    const p = producer();
    rows.push({
      key: `${key}-reach`, kind: 'reach', whole: true, part: null, unit: { key: 'unit-records', label: 'Nachweise' },
      taken, inSource, deepestLevel: null,
      state: inSource === null ? 'notCounted' : taken === 0 ? 'nothingTaken' : taken >= inSource ? 'complete' : 'partlyTaken',
      query: null, notKnowing: inSource === null ? 'notCounted' : null, restricted: false, proof: proof(p),
    });
  } else {
    rows.push({
      key: `${key}-whole`, kind: 'gap', whole: true, part: null, unit: null, taken: null, inSource: null, deepestLevel: null,
      state: shape, query: null, notKnowing: shape, restricted: false, proof: proof(agent),
    });
  }
  // Gaps for parts of a source: a person or a kind of record the survey did not check, searched without result, or
  // that the source says it does not hold.
  const partGaps = rows[0].kind === 'reach' ? weighted([[0, 60], [1, 28], [2, 9], [3, 3]]) : 0;
  for (let g = 0; g < partGaps; g += 1) {
    const state = weighted([['notChecked', 45], ['noResult', 35], ['absenceStated', 20]]);
    const party = PARTIES[Math.floor(rand() * PARTIES.length)];
    gapsOf.push([party[0], key, `${key}-gap${g + 1}`]);
    rows.push({
      key: `${key}-gap${g + 1}`, kind: 'gap', whole: false, part: { by: 'entity', label: party[1] }, unit: null, taken: null,
      inSource: null, deepestLevel: null, state, query: null, notKnowing: state, restricted: false, proof: proof(agent),
    });
  }
  const own = new Set();
  const count = weighted([[0, 25], [1, 40], [2, 25], [3, 10]]);
  for (let i = 0; i < count; i += 1) own.add(weighted(PARTY_WEIGHTS));
  parties[key] = [...own];
  sources.push({ key, title, kinds: [], address: null, holder, holders: [holder], restricted: false, rows });
}

// The parties, derived here as the build would derive them, after the sources so that the sources stay as before.
// Every party with occurrences carries per source a number of records, split by the most open state, with inclusive
// counts of open roles and name matches and one or two role words, which never add up to the records.
const ROLES = [
  ['https://chpollin.github.io/findbuch#role-holder', 'Verwahrer'],
  ['https://chpollin.github.io/findbuch#role-creator', 'Bestandsbildner'],
  ['https://chpollin.github.io/findbuch#role-sender', 'Absender'],
  ['https://chpollin.github.io/findbuch#role-addressee', 'Adressat'],
  ['https://chpollin.github.io/findbuch#role-subject', 'Thema'],
];
const STATES = ['doubted', 'open', 'none', 'confirmed', 'rejectedOnly'];
const sourceOrder = sources.map((s) => s.key);
const partyList = PARTIES.map(([pk, label, kind], i) => {
  const occurrences = [];
  for (const s of sourceOrder) {
    const records = parties[s].includes(pk) ? 1 + Math.floor(rand() ** 2 * 6) : 0;
    const gaps = gapsOf.filter(([g, src]) => g === pk && src === s).map((x) => x[2]);
    if (!records && !gaps.length) continue;
    const doubted = records && rand() < 0.06 ? 1 : 0;
    const judged = Math.floor(rand() * 0.3 * (records - doubted));
    const roles = [ROLES[i % ROLES.length]];
    if (records > 1 && rand() < 0.3) roles.push(ROLES[(i + 2) % ROLES.length]);
    occurrences.push({
      source: s,
      records,
      byState: { doubted, proposal: records - doubted - judged, judged },
      rejected: 0,
      roleOpen: roles.length > 1 ? 1 : 0,
      nameMatchOnly: records ? Math.floor(rand() * 0.5 * records) : 0,
      roles: records
        ? roles.map(([key, label], j) => ({ key, label, records: j === 0 ? records : 1 }))
        : [],
      gaps,
    });
  }
  // Every identity state occurs: the first five parties take one state each, the rest a weighted one.
  const state = i < STATES.length ? STATES[i] : weighted([['open', 50], ['none', 25], ['confirmed', 20], ['doubted', 5]]);
  const statuses = {
    none: [],
    open: Array(1 + Math.floor(rand() * 3)).fill('proposal'),
    doubted: ['doubted', 'proposal'],
    confirmed: rand() < 0.5 ? ['confirmed'] : ['confirmed', 'proposal'],
    rejectedOnly: ['rejected'],
  }[state];
  const candidates = statuses.map((status, j) => ({
    key: `${pk}-rec${j + 1}`,
    target: `https://example.org/authority/stress-${pk}-${j + 1}`,
    targetLabel: null,
    matchKind: 'same',
    records: [],
    sources: [],
    proof: { ...agent, status, decision: status === 'proposal' ? null : { verdict: status, on: '2026-11-20T10:00:00Z', by: 'Archivarin, Landesarchiv Probstal' } },
  }));
  const byStatus = {};
  for (const st of statuses) byStatus[st] = (byStatus[st] ?? 0) + 1;
  const decisions = candidates.map((c) => c.proof.decision).filter(Boolean);
  return {
    key: pk,
    label,
    kind,
    restricted: false,
    search: label.toLowerCase(),
    producerKinds: ['llmAgent'],
    identity: { state, byStatus: Object.fromEntries(Object.entries(byStatus).sort()), decision: decisions[0] ?? null, candidates },
    occurrences,
  };
});
const openOf = (p) => (p.identity.byStatus.doubted ?? 0) + (p.identity.byStatus.proposal ?? 0);
const collator = new Intl.Collator('de');
partyList.sort(
  (a, b) =>
    STATES.indexOf(a.identity.state) - STATES.indexOf(b.identity.state) ||
    openOf(b) - openOf(a) ||
    collator.compare(a.label, b.label),
);

const out = {
  contract: 'findbuch-viewer/0.2',
  case: {
    key: 'stress', title: 'Belastungsprobe, erfunden', language: 'de', invented: true,
    countUnit: { key: 'https://chpollin.github.io/findbuch#unit-records', label: 'Nachweise' },
  },
  $comment: 'Invented stress case for the work page, written by make_stress.cjs. Every name and number is invented.',
  // The remaining parts of the viewer contract, so that the viewer opens this file through ?data= as it opens a case.
  release: 'local',
  built: '2026-12-11T12:00:00Z',
  snapshot: { frozen: null, checksum: null },
  modelVersion: '0.9.1',
  levels: [],
  producers: [
    { key: 'agent', kind: 'llmAgent', label: 'example-model-1', version: 'sha256:0000 (invented)' },
    { key: 'parser', kind: 'ruleProgram', label: null, version: 'sha256:0000 (invented)' },
    { key: 'expert', kind: 'person', label: 'Archivarin, Landesarchiv Probstal', version: null },
  ],
  holders: holders.filter((h) => sources.some((s) => s.holder === h.key)),
  sources,
  records: [],
  links: [],
  parties: partyList,
};
fs.writeFileSync(path.join(__dirname, 'stress.json'), `${JSON.stringify(out, null, 1)}\n`);
const unknown = sources.filter((s) => s.rows.some((r) => r.kind === 'reach' && r.inSource === null) || s.rows.every((r) => r.kind === 'gap')).length;
console.log(
  `stress.json: ${out.holders.length} holders, ${sources.length} sources, ${unknown} of unknown size, ${partyList.length} parties`,
);
