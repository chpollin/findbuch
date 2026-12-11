// Figure variant A of the design book: a shelf section with a review bar. One row per source part, grouped by holder;
// a bar of fixed width shows the share taken as a length, a run of small boxes shows the size of the source by order
// of magnitude, and the review bar above groups every part by decision and by survey state. The bar is legend and
// filter at once. A classic deferred script, so that the page still shows its error line from file://.
//
// Colours come only from the imported token set, role words and definitions from labels.json. The sign shapes follow
// the register SIGNS of ../../book.js, the shared sign grammar of the family.

const CASES = { musterland: '../../../viewer/public/cases/musterland.json', stress: 'stress.json' };
const LABELS = '../../../design/labels.json';
const SVG_NS = 'http://www.w3.org/2000/svg';
const TIP_DELAY = 350;
// Width of the share bar in px and pitch of one magnitude box; both are layout values of this figure, not tokens.
const BAR_W = 124;
const BOX = 9;
const BOX_GAP = 3;
const MAX_DIGITS = 6;
// Below this share the taken part would vanish to a hairline, so the bar keeps a stub and prints the share.
const TINY_SHARE = 0.02;

function setAttrs(el, attrs) {
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'text') el.textContent = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? '' : String(v));
  }
}
// Data reach the DOM only through textContent and attributes, so nothing from a case file is parsed as markup.
function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  setAttrs(el, attrs);
  el.append(...children.flat(Infinity).filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}
function s(tag, attrs = {}, ...children) {
  const el = document.createElementNS(SVG_NS, tag);
  setAttrs(el, attrs);
  el.append(...children.flat(Infinity).filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}
const path = (cls, d) => s('path', { class: cls, d });
const cap = (t) => (t ? t.charAt(0).toUpperCase() + t.slice(1) : t);

const TEXT = {
  de: {
    locale: 'de-AT', otherLanguage: 'English', title: 'Erfassungsstand der Quellen', display: 'Darstellung',
    caseMusterland: 'Musterland', caseStress: 'Belastungsprobe', invented: 'erfunden',
    caseLine: (c, parts, sources, holders) => `${c}, erfunden: ${parts} Teile aus ${sources} Quellen bei ${holders} Verwahrern, je Feld der Leiste ein Teil`,
    work: 'Arbeitsleiste und Regalschnitt', barLabel: 'Arbeitsleiste, Legende und Filter',
    rowStatus: 'Entscheidung', rowSurvey: 'Erhebung', rowParties: 'Beteiligte',
    colPart: 'Quelle und Teil', colTaken: 'Übernommen', colSize: 'Größenordnung', colOrigin: 'Herkunft', otherwise: 'sonst vermerkt',
    colDecision: 'Entschieden', decidedBy: 'von', colParties: 'Beteiligte', occurs: 'belegt', gapMark: 'Lücke',
    sizeTip: 'Je Kästchen eine Zehnerstelle der Einträge in der Quelle, von 1 bis 100 000',
    of: 'von', unknown: '?', whole: 'Ganze Quelle', counted: 'gezählt', notCounted: 'nicht gezählt',
    notCountedDef: 'Den Umfang der Quelle hat niemand gezählt.', countedDef: 'Die Quelle nennt ihren Umfang, die Erhebung hat ihn gezählt.',
    holders: { several: 'mehrere Verwahrer', none: 'ohne Verwahrer' }, ki: 'KI',
    kinds: { person: 'Person', family: 'Familie', body: 'Körperschaft', place: 'Ort', subject: 'Sache' },
    illustration: 'Beteiligte sind auf dieser Seite erfunden.', moreParties: (n) => `${n} weitere`, partiesInvented: 'Erfunden:', inventedShort: 'erfunden',
    quote: ['„', '“'],
    loadError: 'Die Beispieldaten lassen sich nur über einen lokalen Webserver laden, etwa unter http://localhost:8765/design-book/figures/a-regalschnitt/.',
  },
  en: {
    locale: 'en-GB', otherLanguage: 'Deutsch', title: 'Survey state of the sources', display: 'Display',
    caseMusterland: 'Musterland', caseStress: 'Stress set', invented: 'invented',
    caseLine: (c, parts, sources, holders) => `${c}, invented: ${parts} parts of ${sources} sources at ${holders} holders, one field of the bar per part`,
    work: 'Review bar and shelf section', barLabel: 'Review bar, legend and filter',
    rowStatus: 'Decision', rowSurvey: 'Survey', rowParties: 'Parties',
    colPart: 'Source and part', colTaken: 'Taken', colSize: 'Order of magnitude', colOrigin: 'Origin', otherwise: 'otherwise marked',
    colDecision: 'Decided', decidedBy: 'by', colParties: 'Parties', occurs: 'occurs', gapMark: 'gap',
    sizeTip: 'One box per decimal place of the entries in the source, from 1 to 100,000',
    of: 'of', unknown: '?', whole: 'Whole source', counted: 'counted', notCounted: 'not counted',
    notCountedDef: 'Nobody counted the extent of the source.', countedDef: 'The source states its extent, and the survey counted it.',
    holders: { several: 'several holders', none: 'no holder' }, ki: 'AI',
    kinds: { person: 'Person', family: 'Family', body: 'Corporate body', place: 'Place', subject: 'Subject' },
    illustration: 'The parties are invented for this page.', moreParties: (n) => `${n} more`, partiesInvented: 'Invented:', inventedShort: 'invented',
    quote: ['‘', '’'],
    loadError: 'The example data load only through a local web server, for example at http://localhost:8765/design-book/figures/a-regalschnitt/.',
  },
};

// Sign grammar of the family, drawn on a 16 unit grid (book.js, register SIGNS).
const SPARKLE = 'M8 1.8C8.5 5.6 10.4 7.5 14.2 8 10.4 8.5 8.5 10.4 8 14.2 7.5 10.4 5.6 8.5 1.8 8 5.6 7.5 7.5 5.6 8 1.8Z';
const plate = (cls) => s('rect', { class: cls, x: 1.75, y: 4.5, width: 12.5, height: 7 });
const slot = () => path('g-line', 'M1.75 8.5V13.75H14.25V8.5');
const SIGNS = {
  proposal: () => plate('t-proposal'),
  doubted: () => [plate('t-doubted'), path('g-query', 'M4.9 5.4a3.1 3.1 0 1 1 4.4 2.8c-.85.42-1.3.95-1.3 1.8M8 13.2v.1')],
  confirmed: () => plate('t-confirmed'),
  rejected: () => plate('t-rejected'),
  notChecked: () => [s('rect', { class: 'g-wire', x: 3.25, y: 1.75, width: 9.5, height: 12.5 }), path('g-wire', 'M3.25 1.75 12.75 14.25M12.75 1.75 3.25 14.25')],
  notCounted: () => [...[2, 9].map((x) => s('rect', { class: 'g-solid', x, y: 9, width: 5, height: 5 })), path('g-cap', 'M2.25 4.75H13.75')],
  noResult: () => [slot(), path('g-line', 'M6 9.25 10 12.75M10 9.25 6 12.75')],
  absenceStated: () => [slot(), path('g-line', 'M5 11H11')],
  counted: () => [2, 9].flatMap((y) => [2, 9].map((x) => s('rect', { class: 'g-solid', x, y, width: 5, height: 5 }))),
  person: () => s('circle', { class: 'g-line', cx: 8, cy: 8, r: 5.6 }),
  ruleProgram: () => s('rect', { class: 'g-line', x: 3, y: 3, width: 10, height: 10 }),
  llmAgent: () => path('g-ai', SPARKLE),
};
const ENTITY_SIGNS = {
  person: () => [s('circle', { cx: 8, cy: 4.9, r: 2.9 }), path(null, 'M2.5 14.25c0-4 2.4-6 5.5-6s5.5 2 5.5 6Z')],
  family: () => [
    s('circle', { cx: 5.5, cy: 5, r: 2.5 }), path(null, 'M1.5 14.25c0-3.6 1.8-5.4 4-5.4s4 1.8 4 5.4Z'),
    s('circle', { cx: 11.5, cy: 6.75, r: 2 }), path(null, 'M8.75 14.25c0-2.7 1.2-4.1 2.75-4.1s2.75 1.4 2.75 4.1Z'),
  ],
  body: () => [path(null, 'M1.75 6 8 2l6.25 4Z'), ...[3, 7, 11].map((x) => s('rect', { x, y: 7, width: 2, height: 5.25 })), s('rect', { x: 1.75, y: 12.75, width: 12.5, height: 1.5 })],
  place: () => [path('g-even', 'M8 1.75C5.1 1.75 3 3.9 3 6.6 3 10.1 8 14.5 8 14.5s5-4.4 5-7.9C13 3.9 10.9 1.75 8 1.75ZM8 8.35a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Z')],
  subject: () => [path('g-even', 'M1.75 3.5H9.25L14.25 8 9.25 12.5H1.75ZM4.75 9.25a1.25 1.25 0 1 0 0-2.5 1.25 1.25 0 0 0 0 2.5Z')],
};
const sign = (key, label = '') => s('svg', {
  class: `sign sign-${key}`, viewBox: '0 0 16 16', focusable: 'false', role: label ? 'img' : null, 'aria-label': label || null, 'aria-hidden': label ? null : 'true',
}, SIGNS[key]());
const entityChip = (kind) => h('span', { class: `chip chip-${kind}` },
  s('svg', { class: 'sign entity', viewBox: '0 0 16 16', focusable: 'false', 'aria-hidden': 'true' }, ENTITY_SIGNS[kind]()));
const datum = (text) => h('span', { class: 'datum', translate: 'no', text });

// Musterland carries no participants. The parties and their occurrence below are the illustration of book.js
// (ENTITIES, CONNECTIONS, GAP_ENTITY), carried over unchanged so that both pages show the same invented parties.
const MUSTER_PARTIES = [
  { key: 'anna', label: 'Anna Beispiel', kind: 'person' },
  { key: 'carl', label: 'Carl Muster', kind: 'person' },
  { key: 'familie', label: 'Familie Beispiel', kind: 'family' },
  { key: 'museum', label: 'Museum Musterstadt', kind: 'body' },
  { key: 'bibliothek', label: 'Musterbibliothek', kind: 'body' },
  { key: 'musterstadt', label: 'Musterstadt', kind: 'place' },
  { key: 'brief', label: ['Brief', 'Letter'], kind: 'subject' },
  { key: 'ausschnitt', label: ['Zeitungsausschnitt', 'Newspaper clipping'], kind: 'subject' },
];
const MUSTER_CONNECTIONS = {
  'r-estate': ['anna', 'familie'], 'r-estate-ed': ['familie', 'musterstadt'], 'r-estate-portal': ['anna'], 'r-ed-section': ['familie'],
  'r-clipping': ['carl', 'musterstadt', 'ausschnitt'], 'r-copy': ['carl', 'anna', 'brief'], 'r-cv': ['anna'], 'r-draft': ['carl', 'anna', 'brief'],
  'r-letter-cat': ['anna', 'carl', 'brief'], 'r-letter-ed': ['anna', 'carl', 'musterstadt'], 'r-letter-portal': ['anna', 'carl'],
  'r-report': ['carl', 'anna', 'museum'], 'r-union-14': ['anna', 'museum'], 'r-union-31': ['carl', 'bibliothek'], 'r-register-carl': ['carl'],
};
const MUSTER_GAP = { 'empty-open': 'anna', 'empty-search': 'anna', 'v-gap-carl': 'carl', 'v-gap-clippings': 'ausschnitt', 'empty-stated': 'brief' };
// Part labels of the fixture per language (book.js, PART_LABELS), short forms only.
const PART_LABELS = {
  'records after md0900, which the database did not serve': ['Nachweise nach md0900', 'Records after md0900'],
  '2/2, 2/2. Lebenslauf, selbstverfasst, 1878?, Fotokopie': ['2/2. Lebenslauf, 1878?', '2/2. CV, 1878?'],
  'NL 12, Nachlass Anna Beispiel': ['NL 12, Nachlass Anna Beispiel', 'NL 12, papers of Anna Beispiel'],
  'Form einer Repräsentation': ['Form einer Repräsentation', 'Form of a representation'],
  letter: ['Brief', 'Letter'], 'newspaper clipping': ['Zeitungsausschnitt', 'Newspaper clipping'],
  'register of persons': ['Personenregister', 'Register of persons'],
};

const STATUS_GROUPS = ['doubted', 'proposal', 'confirmed', 'rejected'];
const OPEN_STATUS = new Set(['doubted', 'proposal']);
const SURVEY_GROUPS = ['notChecked', 'notCounted', 'noResult', 'absenceStated', 'counted'];
const OPEN_SURVEY = new Set(['notChecked', 'notCounted']);
const STATUS_ROLE = { proposal: 'status.proposal', doubted: 'status.doubted', confirmed: 'status.confirmed', rejected: 'status.rejected' };
const SURVEY_ROLE = { notChecked: 'survey.not-checked', noResult: 'survey.no-result', absenceStated: 'survey.absence-stated' };
const PRODUCER_ROLE = { person: 'producer.person', ruleProgram: 'producer.rule', llmAgent: 'provenance.ai-generated' };

const state = { lang: 'de', caseKey: 'musterland', filter: null };
const cache = {};
let labels = null;
let model = null;
const T = () => TEXT[state.lang];
const li = () => (state.lang === 'de' ? 0 : 1);
const fmt = (n, digits = 0) => new Intl.NumberFormat(T().locale, { maximumFractionDigits: digits, minimumFractionDigits: digits }).format(n);

// Words of the roles: the interface word of the model where it defines one, the page word otherwise.
function word(group, key) {
  if (group === 'status') return labels.roles[STATUS_ROLE[key]].word[state.lang];
  if (group === 'survey') return SURVEY_ROLE[key] ? labels.roles[SURVEY_ROLE[key]].word[state.lang] : T()[key];
  if (group === 'producer') return key === 'llmAgent' ? T().ki : labels.roles[PRODUCER_ROLE[key]].word[state.lang];
  return key;
}
function definition(group, key) {
  const role = group === 'status' ? STATUS_ROLE[key] : group === 'survey' ? SURVEY_ROLE[key] : PRODUCER_ROLE[key];
  if (role) return labels.roles[role].definition[state.lang] ?? null;
  return T()[`${key}Def`] ?? null;
}
const partyLabel = (p) => (Array.isArray(p.label) ? p.label[li()] : p.label);

// Normalises a case file into holders, sources and rows. Rows are the parts of the survey, the unit of the figure.
function normalise(fixture, key) {
  const parties = key === 'musterland' ? MUSTER_PARTIES : fixture.illustration.parties;
  const occurs = new Map();
  if (key === 'musterland') {
    const bySource = new Map();
    for (const r of fixture.records) {
      if (!bySource.has(r.source)) bySource.set(r.source, new Set());
      for (const e of MUSTER_CONNECTIONS[r.key] ?? []) bySource.get(r.source).add(e);
    }
    for (const src of fixture.sources) {
      for (const row of src.rows) {
        if (row.kind === 'reach') occurs.set(row.key, { occurs: [...(bySource.get(src.key) ?? [])], gap: [] });
        else if (MUSTER_GAP[row.key]) occurs.set(row.key, { occurs: [], gap: [MUSTER_GAP[row.key]] });
      }
    }
  } else {
    for (const [k, v] of Object.entries(fixture.illustration.rows)) occurs.set(k, v);
  }
  const holders = new Map(fixture.holders.map((hd) => [hd.key, { ...hd, sources: [] }]));
  const rows = [];
  for (const src of fixture.sources) {
    const holder = holders.get(src.holder);
    const out = { key: src.key, title: src.title, rows: [] };
    // The whole-source row first: it carries the title of the source.
    const ordered = [...src.rows].sort((a, b) => Number(b.whole) - Number(a.whole));
    for (const row of ordered) {
      const survey = row.kind === 'reach' ? (row.inSource === null ? 'notCounted' : 'counted') : row.state;
      const o = occurs.get(row.key) ?? { occurs: [], gap: [] };
      const r = {
        key: row.key, source: out, holder, whole: row.whole, part: row.part, kind: row.kind, taken: row.taken, inSource: row.inSource,
        survey, query: row.query, status: row.proof.status, producer: row.proof.producerKind, decision: row.proof.decision,
        occurs: o.occurs, gapFor: o.gap,
      };
      out.rows.push(r);
      rows.push(r);
    }
    holder.sources.push(out);
  }
  // Rule 11 of the yardstick: what must be decided stands at the top. Holders and their sources are ordered by doubted
  // parts, then by open parts; the review bar is the sorted route, the shelf keeps the holder grouping.
  const weight = (list) => [list.filter((r) => r.status === 'doubted').length, list.filter((r) => OPEN_STATUS.has(r.status)).length];
  const cmp = (a, b) => b[0][0] - a[0][0] || b[0][1] - a[0][1];
  for (const hd of holders.values()) {
    hd.sources = hd.sources.map((x) => [weight(x.rows), x]).sort((a, b) => cmp(a, b) || a[1].title.localeCompare(b[1].title)).map((x) => x[1]);
  }
  const holderList = [...holders.values()].filter((hd) => hd.sources.length)
    .map((hd) => [weight(hd.sources.flatMap((x) => x.rows)), hd]).sort((a, b) => cmp(a, b) || a[1].label.localeCompare(b[1].label)).map((x) => x[1]);
  const dominant = (list) => {
    const c = new Map();
    for (const v of list) c.set(v, (c.get(v) ?? 0) + 1);
    return [...c.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
  };
  const deciders = rows.filter((r) => r.decision).map((r) => r.decision.by);
  const m = {
    key, holders: holderList, rows, parties: partiesByFrequency(parties, rows),
    sources: fixture.sources.length, producer: dominant(rows.map((r) => r.producer)),
    decider: new Set(deciders).size === 1 ? deciders[0] : dominant(deciders),
  };
  m.columns = partyColumns(m.parties);
  assertComposition(m);
  return m;
}

// Parties ordered by the number of parts they occur in or are missing from. The matrix of the shelf shows at most
// MAX_PARTY_COLUMNS of them; the rest stand together as one named column (yardstick rule 38, named remainder).
const MAX_PARTY_COLUMNS = 8;
function partiesByFrequency(parties, rows) {
  const n = (p) => rows.filter((r) => r.occurs.includes(p.key) || r.gapFor.includes(p.key)).length;
  return parties.map((p) => [n(p), p]).filter(([c]) => c > 0).sort((a, b) => b[0] - a[0]).map(([, p]) => p);
}
function partyColumns(parties) {
  if (parties.length <= MAX_PARTY_COLUMNS) return parties.map((p) => ({ ...p, members: [p.key] }));
  const head = parties.slice(0, MAX_PARTY_COLUMNS - 1).map((p) => ({ ...p, members: [p.key] }));
  const rest = parties.slice(MAX_PARTY_COLUMNS - 1);
  return [...head, { key: '_rest', kind: null, rest: rest.length, members: rest.map((p) => p.key) }];
}

// Composition check of the two bar rows (yardstick rule 38): every part stands in exactly one group per row, and the
// groups sum to the total, which the case line states once.
function assertComposition(m) {
  for (const [groups, attr] of [[STATUS_GROUPS, 'status'], [SURVEY_GROUPS, 'survey']]) {
    const seen = new Set();
    let sum = 0;
    for (const g of groups) {
      const members = m.rows.filter((r) => r[attr] === g);
      for (const r of members) {
        if (seen.has(r.key)) throw new Error(`Part ${r.key} stands in two ${attr} groups`);
        seen.add(r.key);
      }
      sum += members.length;
    }
    if (sum !== m.rows.length) throw new Error(`${attr} groups sum to ${sum}, not ${m.rows.length}`);
  }
  m.composition = { parts: m.rows.length, statusSum: m.rows.length, surveySum: m.rows.length };
}

const holderName = (hd) => T().holders[hd.kind] ?? hd.label;
function partLabel(r) {
  if (r.whole) return null;
  const raw = r.part?.label ?? '';
  return PART_LABELS[raw]?.[li()] ?? raw;
}
function matches(r, f = state.filter) {
  if (!f) return true;
  if (f.group === 'status') return r.status === f.key;
  if (f.group === 'survey') return r.survey === f.key;
  const members = model.columns.find((c) => c.key === f.key)?.members ?? [f.key];
  return members.some((k) => r.occurs.includes(k) || r.gapFor.includes(k));
}
// A rejected part is drawn only while the reader filters for rejected parts (knowledge/design.md, Mark language).
const shown = (r) => r.status !== 'rejected' || (state.filter?.group === 'status' && state.filter.key === 'rejected');

// The share bar: taken as a solid length inside a frame of fixed width; the unknown, the unchecked and the searched
// gaps each get their own drawing.
function shareBar(r) {
  const H = 12;
  const y = 2;
  const svg = s('svg', { class: 'share', width: BAR_W, height: 16, viewBox: `0 0 ${BAR_W} 16`, 'aria-hidden': 'true', focusable: 'false' });
  if (r.survey === 'notChecked') {
    svg.append(s('rect', { class: 'b-wire', x: 0.5, y: y + 0.5, width: BAR_W - 1, height: H - 1 }),
      path('b-wire', `M0.5 ${y + 0.5}L${BAR_W - 0.5} ${y + H - 0.5}M${BAR_W - 0.5} ${y + 0.5}L0.5 ${y + H - 0.5}`));
    return svg;
  }
  if (r.survey === 'noResult' || r.survey === 'absenceStated') {
    // The searched gap has no length; the slot stands at the start, followed by the query where one was recorded.
    const sg = s('svg', { class: 'sign', viewBox: '0 0 16 16', 'aria-hidden': 'true', focusable: 'false' }, SIGNS[r.survey]());
    return h('span', { class: 'slot-cell' }, sg, r.query ? h('span', { class: 'query', translate: 'no', text: `${T().quote[0]}${r.query}${T().quote[1]}` }) : null);
  }
  if (r.survey === 'notCounted') {
    // Open bar: a closed left end, dotted top and bottom edges that run out without a right end.
    svg.append(path('b-open-end', `M0.75 ${y}V${y + H}`), path('b-open', `M2 ${y + 0.75}H${BAR_W - 2}M2 ${y + H - 0.75}H${BAR_W - 2}`));
    return svg;
  }
  const share = r.inSource > 0 ? Math.min(r.taken / r.inSource, 1) : 0;
  const frameCls = r.status === 'rejected' ? 'b-frame is-rejected' : 'b-frame';
  svg.append(s('rect', { class: frameCls, x: 0.5, y: y + 0.5, width: BAR_W - 1, height: H - 1 }));
  if (r.taken > 0) {
    const w = share < TINY_SHARE ? 2 : Math.max(2, share * (BAR_W - 1));
    svg.append(s('rect', { class: 'b-taken', x: 0.5, y: y + 0.5, width: w, height: H - 1 }));
    if (share < TINY_SHARE) {
      const pct = share * 100;
      svg.append(s('text', { class: 'b-pct', x: 6, y: y + H - 2.5, text: `${fmt(pct, pct < 0.1 ? 2 : 1)} %` }));
    }
  }
  return svg;
}
// The size of the source as a run of boxes, one per decimal place, comparable across all rows.
function sizeBoxes(r) {
  const svg = s('svg', { class: 'size', width: MAX_DIGITS * (BOX + BOX_GAP), height: 16, 'aria-hidden': 'true', focusable: 'false' });
  if (r.inSource === null || r.inSource === undefined) return svg;
  const digits = r.inSource > 0 ? Math.floor(Math.log10(r.inSource)) + 1 : 0;
  for (let k = 0; k < Math.min(digits, MAX_DIGITS + 1); k += 1) {
    svg.append(s('rect', { class: 'box', x: k * (BOX + BOX_GAP) + 0.5, y: 3.5, width: BOX - 1, height: BOX }));
  }
  return svg;
}
function takenText(r) {
  if (r.kind === 'reach') {
    // One text per reading, so that the row stays a single line of text: taken, of, in the source.
    return h('span', { class: 'num', text: `${fmt(r.taken ?? 0)} ${T().of} ${r.inSource === null ? T().unknown : fmt(r.inSource)}` });
  }
  const tip = definition('survey', r.survey);
  return h('span', { class: `gap-word${tip ? ' tipped' : ''}`, tabindex: tip ? 0 : null, 'data-tip': tip },
    word('survey', r.survey));
}
function producerCell(r) {
  if (r.producer === model.producer) return null;
  return h('span', { class: 'signed tipped', tabindex: 0, 'data-tip': definition('producer', r.producer) },
    sign(r.producer), h('span', { class: r.producer === 'llmAgent' ? 'ki-word' : null, text: cap(word('producer', r.producer)) }));
}
function decisionCell(r) {
  if (!r.decision) return null;
  const tip = definition('status', r.status);
  const by = r.decision.by !== model.decider ? [` ${T().decidedBy} `, datum(r.decision.by)] : null;
  // A confirmed part is done: it keeps only the plate of its status, muted; the word stands once, in the bar.
  if (r.status === 'confirmed') {
    return h('span', { class: 'decision is-confirmed tipped', tabindex: 0, 'data-tip': `${cap(word('status', r.status))}. ${tip}` }, sign('confirmed', word('status', r.status)), by);
  }
  return h('span', { class: `decision is-${r.status} tipped`, tabindex: 0, 'data-tip': tip }, h('span', { class: 'd-word', text: word('status', r.status) }), by);
}
function tabCell(r) {
  // The tab of a card index: only parts that wait for a decision carry one.
  if (!OPEN_STATUS.has(r.status)) return null;
  return sign(r.status, word('status', r.status));
}
function partyCells(r) {
  return model.columns.map((p) => {
    const has = p.members.some((k) => r.occurs.includes(k));
    const gap = !has && p.members.some((k) => r.gapFor.includes(k));
    return h('td', { class: 'party' }, has || gap
      ? s('svg', { width: 10, height: 10, viewBox: '0 0 10 10', 'aria-hidden': 'true', focusable: 'false' }, s('circle', { class: has ? 'dot' : 'ring', cx: 5, cy: 5, r: has ? 3.5 : 3.25 }))
      : null);
  });
}

function labelCell(r, first) {
  const part = partLabel(r);
  if (first && !part) return h('th', { scope: 'row', class: 'label' }, h('span', { class: 'src', translate: 'no', text: r.source.title }));
  const party = r.part?.by === 'entity' ? model.parties.find((p) => partyLabel(p) === r.part.label) : null;
  return h('th', { scope: 'row', class: 'label is-part' }, party ? entityChip(party.kind) : null,
    h('span', { translate: 'no', text: part ?? T().whole }));
}

function renderShelf() {
  const table = document.getElementById('shelf');
  const t = T();
  const originKey = model.producer === 'llmAgent'
    ? h('span', { class: 'ki' }, sign('llmAgent'), h('span', { class: 'ki-word', text: t.ki }))
    : h('span', { class: 'signed' }, sign(model.producer), h('span', { text: cap(word('producer', model.producer)) }));
  const partyHeads = model.columns.map((p) => {
    const pressed = state.filter?.group === 'party' && state.filter.key === p.key;
    const name = p.kind ? partyLabel(p) : t.moreParties(p.rest);
    const tip = p.kind ? `${name}, ${t.kinds[p.kind]}. ${t.illustration}`
      : model.parties.filter((x) => p.members.includes(x.key)).map(partyLabel).join(', ');
    return h('th', { scope: 'col', class: 'party-head' },
      h('button', { type: 'button', class: 'party-btn', 'aria-pressed': String(pressed), 'data-tip': tip, onclick: () => setFilter('party', p.key) },
        p.kind ? entityChip(p.kind) : null, h('span', { class: 'party-name', translate: p.kind ? 'no' : null, text: name })));
  });
  // At the wide layout the review bar stands in the head of the shelf, beside the names of the parties, so that bar,
  // column labels and party names form one band that stays in view while the shelf scrolls.
  const wideBar = wide() ? h('tr', { class: 'bar-band' }, h('td', { colspan: 7, class: 'bar-cell' },
    h('div', { class: 'bar', id: 'bar-in-head', role: 'group', 'aria-label': t.barLabel })), ...partyHeads) : null;
  const keyCell = model.columns.length ? h('td', { colspan: model.columns.length, class: 'party-key' },
    `${t.partiesInvented}  `, s('svg', { width: 10, height: 10, viewBox: '0 0 10 10', 'aria-hidden': 'true' }, s('circle', { class: 'dot', cx: 5, cy: 5, r: 3.5 })), ` ${t.occurs}  `,
    s('svg', { width: 10, height: 10, viewBox: '0 0 10 10', 'aria-hidden': 'true' }, s('circle', { class: 'ring', cx: 5, cy: 5, r: 3.25 })), ` ${t.gapMark}`) : null;
  const head = h('thead', {}, wideBar, h('tr', { class: 'col-heads' },
    h('th', { scope: 'col', class: 'tab', 'aria-label': t.rowStatus }),
    h('th', { scope: 'col', class: 'label' }, t.colPart),
    h('th', { scope: 'col', class: 'decision-head', text: model.decider ? `${t.colDecision} ${t.decidedBy} ${model.decider}, ${t.otherwise}` : t.colDecision }),
    h('th', { scope: 'col', class: 'share-head' }, t.colTaken),
    h('th', { scope: 'col', class: 'num-head' }),
    h('th', { scope: 'col', class: 'size-head' }, h('span', { class: 'tipped', tabindex: 0, 'data-tip': t.sizeTip, text: t.colSize })),
    h('th', { scope: 'col', class: 'origin-head' }, `${t.colOrigin} `, originKey, `, ${t.otherwise}`),
    keyCell,
  ));

  const bodies = model.holders.map((hd) => {
    const trs = [h('tr', { class: 'holder' }, h('th', { scope: 'colgroup', colspan: 7 + model.columns.length, translate: hd.kind === 'node' ? 'no' : null, text: holderName(hd) }))];
    for (const src of hd.sources) {
      const visible = src.rows.filter(shown);
      if (!visible.length) continue;
      const hasWhole = visible.some((r) => r.whole);
      if (!hasWhole) trs.push(h('tr', { class: 'title-only' }, h('td'), h('th', { scope: 'row', class: 'label', colspan: 6 + model.columns.length }, h('span', { class: 'src', translate: 'no', text: src.title }))));
      visible.forEach((r, i) => {
        const first = hasWhole && i === 0;
        const cls = ['row', OPEN_STATUS.has(r.status) ? 'is-open' : 'is-done', `st-${r.status}`, matches(r) ? null : 'is-dim'].filter(Boolean).join(' ');
        trs.push(h('tr', { class: cls, 'data-key': r.key, tabindex: -1 },
          h('td', { class: 'tab' }, tabCell(r)),
          labelCell(r, first),
          h('td', { class: 'decision-cell' }, decisionCell(r)),
          h('td', { class: 'share-cell' }, shareBar(r)),
          h('td', { class: 'num-cell' }, takenText(r)),
          h('td', { class: 'size-cell' }, sizeBoxes(r)),
          h('td', { class: 'origin-cell' }, producerCell(r)),
          ...partyCells(r)));
      });
    }
    return h('tbody', {}, trs);
  });
  table.replaceChildren(h('caption', { class: 'sr-only', text: t.work }), head, ...bodies);
}

// The review bar: one field per part, grouped by decision in the first row and by survey state in the second. Open
// groups are drawn tall in their texture; decided groups and counted parts recede to a low muted strip.
const MAX_FIELD = 12;
const MIN_FIELD = 1;
// Every field has the same width, because one field stands for one part in every group.
const fieldOf = (key, n, fw) => fw;
// The widest field that lets every group of a row fit beside the others, each group as wide as its key or its strip.
function fitField(groupsEl) {
  const groups = [...groupsEl.querySelectorAll('.bar-group')];
  const gap = parseFloat(getComputedStyle(groupsEl).columnGap) || 0;
  const avail = groupsEl.clientWidth - gap * (groups.length - 1) - 2;
  const parts = groups.map((g) => {
    const svg = g.querySelector('svg.fields');
    return { key: svg.dataset.key, n: model.rows.filter((r) => r[svg.dataset.group] === svg.dataset.key).length, label: g.querySelector('.bar-key').offsetWidth };
  });
  const need = (fw) => parts.reduce((sum, p) => sum + Math.max(p.label, p.n * fieldOf(p.key, p.n, fw)), 0);
  let fw = MAX_FIELD;
  while (fw > MIN_FIELD && need(fw) > avail) fw -= 0.25;
  return fw;
}
const wide = () => matchMedia('(min-width: 900px)').matches;
function renderBar() {
  const bar = document.getElementById(wide() ? 'bar-in-head' : 'bar');
  document.getElementById('bar').hidden = wide();
  const t = T();
  const rows = [
    ['status', t.rowStatus, STATUS_GROUPS, OPEN_STATUS],
    ['survey', t.rowSurvey, SURVEY_GROUPS, OPEN_SURVEY],
  ];
  const frag = [];
  for (const [group, label, keys, open] of rows) {
    const groups = h('div', { class: 'bar-groups' });
    const line = h('div', { class: `bar-row bar-${group}`, role: 'group', 'aria-label': label }, h('span', { class: 'bar-label', text: label }), groups);
    frag.push(line);
    for (const key of keys) {
      const members = model.rows.filter((r) => r[group] === key);
      if (!members.length) continue;
      const pressed = state.filter?.group === group && state.filter.key === key;
      const isOpen = open.has(key);
      const tip = definition(group, key);
      const btn = h('button', {
        type: 'button', class: `bar-key${isOpen ? ' is-open' : ''}`, 'aria-pressed': String(pressed), 'data-tip': tip,
        onclick: () => setFilter(group, key),
      }, sign(key), h('span', { class: 'k-word', text: `${cap(word(group, key))} ${fmt(members.length)}` }));
      const fields = s('svg', { class: 'fields', width: 0, height: 18, 'aria-hidden': 'true', focusable: 'false', 'data-group': group, 'data-key': key });
      groups.append(h('div', { class: `bar-group${isOpen ? ' is-open' : ' is-done'}${state.filter && !pressed ? ' is-dim' : ''}` }, btn, fields));
    }
  }
  bar.replaceChildren(...frag);
  // Parties as a filter row for the narrow layout, where the matrix of the shelf is left out.
  if (model.parties.length) {
    const chips = h('div', { class: 'bar-groups' }, model.parties.map((p) => h('button', {
      type: 'button', class: 'bar-key', 'aria-pressed': String(state.filter?.group === 'party' && state.filter.key === p.key),
      onclick: () => setFilter('party', p.key),
    }, entityChip(p.kind), h('span', { class: 'k-word', translate: 'no', text: partyLabel(p) }))));
    bar.append(h('div', { class: 'bar-row bar-parties', role: 'group', 'aria-label': t.rowParties }, h('span', { class: 'bar-label', text: `${t.rowParties}, ${t.inventedShort}` }), chips));
  }
  bar.append(h('div', { class: 'origin-key' }, `${t.colOrigin} `, model.producer === 'llmAgent'
    ? h('span', { class: 'ki' }, sign('llmAgent'), h('span', { class: 'ki-word', text: t.ki }))
    : h('span', { class: 'signed' }, sign(model.producer), h('span', { text: cap(word('producer', model.producer)) })), `, ${t.otherwise}`));
  drawFields();
}
function drawFields() {
  for (const groupsEl of document.querySelectorAll('.bar .bar-groups')) {
    const svgs = groupsEl.querySelectorAll('svg.fields');
    if (!svgs.length) continue;
    for (const svg of svgs) svg.setAttribute('width', 0);
    const fw = fitField(groupsEl);
    for (const svg of svgs) {
      const group = svg.dataset.group;
      const key = svg.dataset.key;
      const members = model.rows.filter((r) => r[group] === key);
      const open = (group === 'status' ? OPEN_STATUS : OPEN_SURVEY).has(key);
      const w = fieldOf(key, members.length, fw);
      const gap = w >= 4 ? 1 : 0;
      const H = 18;
      const fh = open ? H : group === 'survey' && key !== 'counted' ? 10 : 5;
      svg.setAttribute('width', Math.max(Math.ceil(members.length * w), 1));
      if (w < 4) {
        // Fields narrower than a texture: the group is drawn as one run in its texture, so that a frequent open state
        // does not turn into a solid black block; single fields are reached through the rows.
        const dim = state.filter && !(state.filter.group === group && state.filter.key === key);
        svg.replaceChildren(s('rect', {
          class: `field-run f-${key}${open ? ' is-open' : ''}${dim ? ' is-dim' : ''}`, x: 0.5, y: H - fh + 0.5, width: Math.max(members.length * w - 1, 1), height: fh - 1,
        }));
        continue;
      }
      svg.replaceChildren(...members.map((r, i) => s('rect', {
        class: `field f-${key}${open ? ' is-open' : ''}${matches(r) ? '' : ' is-dim'}`, 'data-row': r.key,
        x: i * w + 0.5, y: H - fh + 0.5, width: Math.max(w - gap - 1, 1), height: fh - 1,
      })));
    }
  }
}

function setFilter(group, key) {
  const same = state.filter?.group === group && state.filter.key === key;
  state.filter = same ? null : { group, key };
  const focused = document.activeElement;
  const focusIndex = focused ? [...document.querySelectorAll('button')].indexOf(focused) : -1;
  renderWork();
  if (focusIndex >= 0) document.querySelectorAll('button')[focusIndex]?.focus({ preventScroll: true });
}

// Tooltips open on keyboard focus at once and on hover after a pause, close on leave, blur and Escape, and hold
// nothing a task needs (yardstick rule 30). Fields of the bar show the part they stand for.
let tipTimer = 0;
function showTip(target, text) {
  const tip = document.getElementById('tip');
  if (!text) return;
  tip.textContent = text;
  tip.hidden = false;
  const r = target.getBoundingClientRect();
  const tw = tip.offsetWidth;
  const left = Math.min(Math.max(8, r.left + r.width / 2 - tw / 2), innerWidth - tw - 8);
  const top = r.bottom + 6 + tip.offsetHeight > innerHeight ? r.top - tip.offsetHeight - 6 : r.bottom + 6;
  tip.style.left = `${left + scrollX}px`;
  tip.style.top = `${top + scrollY}px`;
}
function hideTip() {
  clearTimeout(tipTimer);
  document.getElementById('tip').hidden = true;
}
function fieldText(key) {
  const r = model.rows.find((x) => x.key === key);
  const part = partLabel(r);
  return `${r.source.title}${part ? `, ${part}` : ''}: ${word('status', r.status)}, ${word('survey', r.survey)}`;
}
function hot(key, on) {
  for (const el of document.querySelectorAll(`[data-row="${CSS.escape(key)}"], tr[data-key="${CSS.escape(key)}"]`)) el.classList.toggle('is-hot', on);
}
function wire() {
  const work = document.getElementById('work');
  work.addEventListener('pointerover', (e) => {
    const field = e.target.closest('.field');
    if (field) {
      hot(field.dataset.row, true);
      showTip(field, fieldText(field.dataset.row));
      return;
    }
    const tr = e.target.closest('tr.row');
    if (tr) hot(tr.dataset.key, true);
    const tipped = e.target.closest('[data-tip]');
    if (tipped) {
      clearTimeout(tipTimer);
      tipTimer = setTimeout(() => showTip(tipped, tipped.dataset.tip), TIP_DELAY);
    }
  });
  work.addEventListener('pointerout', (e) => {
    const field = e.target.closest('.field');
    if (field) hot(field.dataset.row, false);
    const tr = e.target.closest('tr.row');
    if (tr && !tr.contains(e.relatedTarget)) hot(tr.dataset.key, false);
    if (field || e.target.closest('[data-tip]')) hideTip();
  });
  work.addEventListener('click', (e) => {
    const field = e.target.closest('.field');
    if (!field) return;
    const tr = document.querySelector(`tr[data-key="${CSS.escape(field.dataset.row)}"]`);
    if (!tr) return;
    tr.scrollIntoView({ block: 'center', behavior: 'smooth' });
    tr.focus({ preventScroll: true });
  });
  work.addEventListener('focusin', (e) => {
    const tipped = e.target.closest('[data-tip]');
    if (tipped) showTip(tipped, tipped.dataset.tip);
  });
  work.addEventListener('focusout', hideTip);
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    hideTip();
    if (state.filter) setFilter(state.filter.group, state.filter.key);
  });
  document.getElementById('toggle-lang').addEventListener('click', () => {
    state.lang = state.lang === 'de' ? 'en' : 'de';
    renderAll();
  });
  for (const key of Object.keys(CASES)) {
    document.getElementById(`case-${key}`).addEventListener('click', () => loadCase(key));
  }
  let resizeTimer = 0;
  addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(drawFields, 120);
  });
  matchMedia('(min-width: 900px)').addEventListener('change', () => model && renderWork());
}

function renderStatic() {
  document.documentElement.lang = state.lang;
  document.title = T().title;
  for (const el of document.querySelectorAll('[data-t]')) el.textContent = T()[el.dataset.t];
  for (const el of document.querySelectorAll('[data-t-label]')) el.setAttribute('aria-label', T()[el.dataset.tLabel]);
  const other = state.lang === 'de' ? 'en' : 'de';
  document.getElementById('toggle-lang').setAttribute('lang', other);
  for (const key of Object.keys(CASES)) document.getElementById(`case-${key}`).setAttribute('aria-pressed', String(state.caseKey === key));
  const caseName = state.caseKey === 'musterland' ? T().caseMusterland : T().caseStress;
  document.getElementById('case-line').textContent = T().caseLine(caseName, fmt(model.rows.length), fmt(model.sources), fmt(model.holders.length));
}
function renderWork() {
  renderShelf();
  renderBar();
  tipTruncated();
}
// A label cut short at its column edge gets its full text as tooltip, reachable by pointer and keyboard.
function tipTruncated() {
  for (const el of document.querySelectorAll('.shelf .label')) {
    if (el.scrollWidth > el.clientWidth + 1) {
      el.dataset.tip = el.textContent;
      el.tabIndex = 0;
    }
  }
}
function renderAll() {
  renderStatic();
  renderWork();
}
async function loadCase(key) {
  state.caseKey = key;
  state.filter = null;
  if (!cache[key]) {
    const res = await fetch(CASES[key]);
    if (!res.ok) throw new Error(`${CASES[key]}: ${res.status}`);
    cache[key] = normalise(await res.json(), key);
  }
  model = cache[key];
  renderAll();
}

function installPatterns() {
  document.body.prepend(s('svg', { class: 'patterns', 'aria-hidden': 'true', width: 0, height: 0, focusable: 'false' },
    s('defs', {},
      s('pattern', { id: 'hatch', width: 3, height: 3, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' },
        s('line', { class: 'hatch-line', x1: 0, y1: 0, x2: 0, y2: 3 })),
      s('pattern', { id: 'hatch-light', width: 5, height: 5, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' },
        s('line', { class: 'hatch-line hatch-light', x1: 0, y1: 0, x2: 0, y2: 5 })),
      // Cross hatching for a run of parts nobody checked, after the crossed wireframe of the sign.
      s('pattern', { id: 'cross', width: 6, height: 6, patternUnits: 'userSpaceOnUse' },
        s('path', { class: 'cross-line', d: 'M0 0L6 6M6 0L0 6' })))));
}

async function main() {
  installPatterns();
  try {
    const params = new URLSearchParams(location.search);
    if (params.get('lang') === 'en') state.lang = 'en';
    const res = await fetch(LABELS);
    if (!res.ok) throw new Error(`${LABELS}: ${res.status}`);
    labels = await res.json();
    wire();
    await loadCase(params.get('case') === 'stress' ? 'stress' : 'musterland');
    const f = params.get('filter');
    if (f) {
      const [group, key] = f.split(':');
      setFilter(group, key);
    }
  } catch (err) {
    const el = document.getElementById('load-error');
    el.textContent = location.protocol === 'file:' ? T().loadError : String(err.message ?? err);
    el.hidden = false;
  }
}
main();
