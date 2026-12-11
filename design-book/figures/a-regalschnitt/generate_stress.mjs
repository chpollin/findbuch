// Writes stress.json, an invented stress set for figure variant A: about 300 sources across about 40 holders, with
// one source of 211,000 entries and many sources of unknown size. Nothing in it describes a real holding. The shape
// follows the projection of musterland.json as far as the figure reads it; the parties and their occurrence per row
// live under `illustration`, because the projection carries no participants.
//
// Usage: node generate_stress.mjs   (writes stress.json next to this file; the seed keeps the output stable)
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// Small seeded generator (mulberry32), so that a rerun yields the same file.
let seed = 20261211;
function rand() {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
const pick = (list) => list[Math.floor(rand() * list.length)];
// Draw a key from weighted pairs [key, weight].
function weighted(pairs) {
  const total = pairs.reduce((s, [, w]) => s + w, 0);
  let r = rand() * total;
  for (const [k, w] of pairs) if ((r -= w) < 0) return k;
  return pairs[pairs.length - 1][0];
}

const PLACES = [
  'Musterstadt', 'Beispielhausen', 'Erfundendorf', 'Probstein', 'Testau', 'Nirgendheim', 'Annahmsfeld', 'Fiktingen',
  'Vorlagenburg', 'Platzhaltern', 'Exempelbach', 'Modellwald', 'Entwurfsried', 'Skizzenau', 'Musterberg', 'Beispielsee',
  'Fallingen', 'Mustertal', 'Belegstedt', 'Quellenau', 'Zeugenrode', 'Akthausen', 'Regalfeld', 'Kartenbrück', 'Signaturheim',
  'Bandstetten', 'Mappenried', 'Faszikelbach', 'Konvolutingen', 'Zettelau', 'Registerdorf', 'Indexheim', 'Folienstadt',
  'Lagerfeld', 'Depotingen', 'Bestandsruh', 'Findlingen', 'Kastenau', 'Schubersdorf',
];
const HOLDER_KINDS = ['Stadtarchiv', 'Landesarchiv', 'Pfarrarchiv', 'Museum', 'Bibliothek', 'Stiftsarchiv', 'Universitätsbibliothek', 'Familienarchiv'];
const SOURCE_KINDS = [
  'Findbuch', 'Inventar', 'Katalog', 'Repertorium', 'Zugangsbuch', 'Bilddatenbank', 'Briefverzeichnis', 'Nachlassverzeichnis',
  'Kartei', 'Jahresbericht', 'Edition', 'Regestenwerk', 'Online-Katalog', 'Portal',
];
const VOLUMES = ['Band 1', 'Band 2', 'Teil A', 'Teil B', 'Nachträge', 'Neue Folge'];

const PARTIES = [
  { key: 'p-anna', label: 'Anna Beispiel', kind: 'person' },
  { key: 'p-carl', label: 'Carl Muster', kind: 'person' },
  { key: 'p-ida', label: 'Ida Probst', kind: 'person' },
  { key: 'p-otto', label: 'Otto Vorlage', kind: 'person' },
  { key: 'p-fam', label: 'Familie Beispiel', kind: 'family' },
  { key: 'p-verein', label: 'Leseverein Testau', kind: 'body' },
  { key: 'p-verlag', label: 'Verlag Fiktingen', kind: 'body' },
  { key: 'p-ort', label: 'Musterstadt', kind: 'place' },
  { key: 'p-ort2', label: 'Probstein', kind: 'place' },
  { key: 'p-brief', label: 'Brief', kind: 'subject' },
  { key: 'p-werk', label: 'Admonitio Mustermundi', kind: 'subject' },
];
const PART_KINDS = ['Personenregister', 'Ortsregister', 'Nachträge', 'Bildteil', 'Korrespondenz', 'Akten nach 1900', 'Rechnungen'];
const DECIDER = 'Archivist, Stadtarchiv Musterstadt';

const holders = [];
for (let i = 0; i < 39; i += 1) {
  const label = `${HOLDER_KINDS[i % HOLDER_KINDS.length]} ${PLACES[i]}`;
  holders.push({ key: `h${String(i + 1).padStart(2, '0')}`, label, kind: 'node' });
}
holders.push({ key: '_several', label: 'mehrere Verwahrer', kind: 'several' });
holders.push({ key: '_none', label: 'ohne Verwahrer', kind: 'none' });

const PRODUCER_KEY = { llmAgent: 'agent', ruleProgram: 'parser', person: 'expert' };
function proof(producerKind, asserter = 'survey') {
  const status = weighted([['proposal', 56], ['confirmed', 30], ['doubted', 6], ['rejected', 4]]);
  const decision = status === 'proposal' ? null : { verdict: status, on: '2026-11-20T10:00:00Z', by: DECIDER };
  return { asserter, producer: PRODUCER_KEY[producerKind], producerKind, status, decision };
}
const UNIT = { key: 'https://chpollin.github.io/findbuch#unit-records', label: 'Nachweise' };
// A row in the shape of the projection contract (viewer/public/cases/musterland.json): the survey state is also its
// kind of not-knowing, as in the fixture.
const row = (fields) => ({
  key: fields.key, kind: fields.kind, whole: fields.whole, part: fields.part ?? null, unit: fields.kind === 'reach' ? UNIT : null,
  taken: fields.taken ?? null, inSource: fields.inSource ?? null, deepestLevel: null, state: fields.state, query: fields.query ?? null,
  notKnowing: fields.state, restricted: false, proof: fields.proof,
});
const producerKind = () => weighted([['llmAgent', 80], ['ruleProgram', 12], ['person', 8]]);
// Sizes of counted sources: mostly small, a few in the thousands, spread over several orders of magnitude.
const sizeOf = () => Math.round(10 ** (0.4 + rand() * 3.6));

const sources = [];
const occurs = {};
let n = 0;
let giantPlaced = false;
for (const holder of holders) {
  const count = holder.kind === 'node' ? 4 + Math.floor(rand() * 6) : 10;
  for (let j = 0; j < count && n < 300; j += 1) {
    n += 1;
    const key = `s${String(n).padStart(3, '0')}`;
    const kind = pick(SOURCE_KINDS);
    const place = holder.kind === 'node' ? holder.label.split(' ').slice(1).join(' ') : pick(PLACES);
    const title = `${kind} ${place}${rand() < 0.35 ? `, ${pick(VOLUMES)}` : ''}`;
    const rows = [];
    const survey = weighted([['counted', 52], ['notCounted', 30], ['notChecked', 18]]);
    if (survey === 'notChecked') {
      rows.push(row({ key: `${key}-r1`, kind: 'gap', whole: true, state: 'notChecked', proof: proof(producerKind()) }));
    } else {
      let inSource = survey === 'counted' ? sizeOf() : null;
      if (!giantPlaced && survey === 'counted' && n > 40) {
        inSource = 211000;
        giantPlaced = true;
      }
      const taken = inSource === null
        ? 1 + Math.floor(rand() * 60)
        : inSource === 211000 ? 242 : weighted([['all', 18], ['part', 70], ['none', 12]]) === 'all' ? inSource : Math.floor(rand() * inSource * 0.9);
      const state = inSource === null ? 'notCounted' : taken === inSource ? 'complete' : taken === 0 ? 'nothingTaken' : 'partlyTaken';
      const whole = rand() < 0.85;
      rows.push(row({
        key: `${key}-r1`, kind: 'reach', whole, part: whole ? null : { by: 'text', label: pick(PART_KINDS) },
        taken, inSource, state, proof: proof(producerKind()),
      }));
      // A third of the sources carry one or two gap rows for a part or a party.
      const gaps = rand() < 0.33 ? 1 + Math.floor(rand() * 2) : 0;
      const usedParts = new Set(rows.map((r) => r.part?.label));
      for (let g = 0; g < gaps; g += 1) {
        const gstate = weighted([['notChecked', 40], ['noResult', 35], ['absenceStated', 25]]);
        const party = rand() < 0.6 ? pick(PARTIES.filter((p) => (p.kind === 'person' || p.kind === 'family') && !usedParts.has(p.label))) : null;
        const partLabel = party ? party.label : pick(PART_KINDS.filter((k) => !usedParts.has(k)));
        usedParts.add(partLabel);
        const gapRow = row({
          key: `${key}-g${g + 1}`, kind: 'gap', whole: false,
          part: party ? { by: 'entity', label: party.label } : { by: 'text', label: partLabel },
          state: gstate, query: gstate === 'noResult' && party ? party.label.split(' ').reverse().join(', ') : null,
          proof: proof(producerKind(), gstate === 'absenceStated' ? 'source' : 'survey'),
        });
        rows.push(gapRow);
        if (party) occurs[gapRow.key] = { occurs: [], gap: [party.key] };
      }
      const reach = rows[0];
      if (reach.taken > 0) {
        const k = Math.floor(rand() * 4);
        const set = new Set();
        for (let p = 0; p < k; p += 1) set.add(pick(PARTIES).key);
        if (set.size) occurs[reach.key] = { occurs: [...set], gap: [] };
      }
    }
    const whole = rows.find((r) => r.whole);
    sources.push({
      key, title, kinds: [kind], address: null, holder: holder.key, holders: holder.kind === 'node' ? [holder.key] : [],
      statement: whole ? whole.state : 'partsOnly', restricted: false, search: title.toLowerCase(), rows,
    });
  }
}

const out = {
  $comment: 'Invented stress set for figure variant A of the design book. No holder, source, party or number in it is real. Written by generate_stress.mjs.',
  contract: 'findbuch-viewer/0.1',
  case: { key: 'stress', title: 'Belastungsprobe', language: 'de', invented: true, countUnit: { key: 'https://chpollin.github.io/findbuch#unit-records', label: 'Nachweise' } },
  release: 'local',
  modelVersion: '0.9.1',
  producers: [
    { key: 'agent', kind: 'llmAgent', label: 'example-model-1', version: 'sha256:5555 (invented)' },
    { key: 'parser', kind: 'ruleProgram', label: null, version: 'sha256:6666 (invented)' },
    { key: 'expert', kind: 'person', label: DECIDER, version: null },
  ],
  holders: holders.map((hd) => ({ ...hd, place: null, notKnowing: [], search: hd.label.toLowerCase() })),
  sources,
  records: [],
  links: [],
  illustration: { parties: PARTIES, rows: occurs },
};
writeFileSync(join(dirname(fileURLToPath(import.meta.url)), 'stress.json'), `${JSON.stringify(out, null, 1)}\n`);
const rowCount = sources.reduce((s, x) => s + x.rows.length, 0);
console.log(`${sources.length} sources, ${holders.length} holders, ${rowCount} rows`);
