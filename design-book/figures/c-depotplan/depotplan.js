// Depot plan of the survey, variant C of the main figure. A classic deferred script, as in the design book.
//
// The survey is drawn as the floor plan of a store seen from above. A holder is a room, a source is a shelf unit in
// it, and each row of the survey is one shelf board. A board is a row of archive boxes on a common baseline, one box
// per decimal digit of the count of the source, so its length compares across all shelves; the filled part of the
// board is the share taken. A board of unknown size has no back wall and ends in a break line. The work state is the
// loudest layer: a doubted row turns its shelf label into a black tag, decided rows recede to the muted ink, and the
// common case, a proposal of the usual producer, carries no mark at all.
//
// Colours come from the shared token set; role words and definitions from labels.json of the design book.

const PATHS = {
  labels: '../../../design/labels.json',
  cases: { musterland: '../../../viewer/public/cases/musterland.json', stress: 'stress.json' },
};
const SVG_NS = 'http://www.w3.org/2000/svg';
const SPARKLE = 'M8 1.8C8.5 5.6 10.4 7.5 14.2 8 10.4 8.5 8.5 10.4 8 14.2 7.5 10.4 5.6 8.5 1.8 8 5.6 7.5 7.5 5.6 8 1.8Z';
const PREVIEW_DELAY = 60;

// Element factories. Data reach the DOM only through textContent and attributes, never as markup.
function setAttrs(el, attrs) {
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'text') el.textContent = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? '' : String(v));
  }
}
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
const cap = (t) => (t ? t.charAt(0).toUpperCase() + t.slice(1) : t);

// Page words per language. Role words the model defines come from labels.json and are not repeated here.
const TEXT = {
  de: {
    locale: 'de-AT', other: 'English', title: 'Depotplan der Erhebung',
    cases: { musterland: 'Fall Musterland, erfunden', stress: 'Stresstest, erfunden' },
    groups: { survey: 'Erhebung', status: 'Status', origin: 'Herkunft', parties: 'Beteiligte' },
    inSource: ['nur in der Quelle', 'Einträge, die die Quelle zählt und die Erhebung nicht übernommen hat.'],
    notCounted: ['nicht gezählt', 'Den Umfang der Quelle hat niemand gezählt. Das Regal hat keine Rückwand und bricht ab.'],
    scale: 'Kästen: Einträge in der Quelle bis',
    scaleTip: 'Ein Kasten je Stelle der Zahl. Ein Regal mit drei Kästen fasst bis 999 Einträge, eines mit sechs bis 999 999. Der gefüllte Teil ist der übernommene Anteil.',
    unmarked: 'ohne Vermerk', open: 'offen', ki: 'KI',
    invented: 'erfunden', allParties: 'alle Beteiligten in den Quellen, erfunden', partiesNote: 'Beteiligte sind auf dieser Seite erfunden.',
    kinds: { person: 'Person', family: 'Familie', body: 'Körperschaft', place: 'Ort', subject: 'Sache' },
    holders: { several: 'mehrere Verwahrer', none: 'ohne Verwahrer' },
    noneTip: 'Quellen ohne Verwahrer stehen außerhalb der Räume auf offener Fläche.',
    rowState: {
      complete: 'vollständig übernommen', partlyTaken: 'teilweise übernommen', nothingTaken: 'nichts übernommen',
      notCounted: 'nicht gezählt',
    },
    col: {
      source: 'Quelle und Teil', survey: 'Erhebung', taken: 'Übernommen', inSource: 'In der Quelle', share: 'Anteil',
      status: 'Status (leer: Vorschlag)', origin: 'Herkunft (leer:', originRest: ')',
      decided: 'Status gesetzt von', parties: 'Beteiligte',
    },
    tableLabel: 'Zahlen zum Depotplan',
    datingByRule: (n) => (n === 1 ? 'Datierung regelbestätigt' : `${n} Datierungen regelbestätigt`),
    planDesc: (c) => `Depotplan mit ${c.holders} Räumen und ${c.sources} Regalen. Die Tabelle darunter nennt die Zahlen.`,
    lineLabel: (title, survey, status) => `${title}, ${survey}, ${status}`,
    loadError: 'Die Daten lassen sich nur über den lokalen Webserver laden, unter http://localhost:8765/design-book/figures/c-depotplan/.',
  },
  en: {
    locale: 'en-GB', other: 'Deutsch', title: 'Depot plan of the survey',
    cases: { musterland: 'Case Musterland, invented', stress: 'Stress test, invented' },
    groups: { survey: 'Survey', status: 'Status', origin: 'Origin', parties: 'Parties' },
    inSource: ['only in the source', 'Entries the source counts and the survey did not take.'],
    notCounted: ['not counted', 'Nobody counted the extent of the source. The shelf has no back wall and breaks off.'],
    scale: 'Boxes: entries in the source up to',
    scaleTip: 'One box per digit of the count. A shelf of three boxes holds up to 999 entries, one of six up to 999,999. The filled part is the share taken.',
    unmarked: 'unmarked', open: 'open', ki: 'AI',
    invented: 'invented', allParties: 'all parties in the sources, invented', partiesNote: 'Parties are invented for this page.',
    kinds: { person: 'Person', family: 'Family', body: 'Corporate body', place: 'Place', subject: 'Subject' },
    holders: { several: 'several holders', none: 'no holder' },
    noneTip: 'Sources without a holder stand outside the rooms on open floor.',
    rowState: { complete: 'taken in full', partlyTaken: 'partly taken', nothingTaken: 'nothing taken', notCounted: 'not counted' },
    col: {
      source: 'Source and part', survey: 'Survey', taken: 'Taken', inSource: 'In the source', share: 'Share',
      status: 'Status (empty: proposal)', origin: 'Origin (empty:', originRest: ')',
      decided: 'Status set by', parties: 'Parties',
    },
    tableLabel: 'Numbers of the depot plan',
    datingByRule: (n) => (n === 1 ? 'dating confirmed by rule' : `${n} datings confirmed by rule`),
    planDesc: (c) => `Depot plan with ${c.holders} rooms and ${c.sources} shelves. The table below gives the numbers.`,
    lineLabel: (title, survey, status) => `${title}, ${survey}, ${status}`,
    loadError: 'The data load only through the local web server, at http://localhost:8765/design-book/figures/c-depotplan/.',
  },
};
// Model roles of the legend keys, read from labels.json.
const ROLE = {
  taken: 'survey.taken', notChecked: 'survey.not-checked', noResult: 'survey.no-result', absenceStated: 'survey.absence-stated',
  confirmed: 'status.confirmed', confirmedByRule: 'status.confirmed-by-rule', proposal: 'status.proposal',
  doubted: 'status.doubted', rejected: 'status.rejected', person: 'producer.person', ruleProgram: 'producer.rule',
  llmAgent: 'provenance.ai-generated',
};

// Illustration for Musterland, the same as in design-book/book.js: the fixture names Anna Beispiel and Carl Muster
// but carries no kind of local node and no participant. Parties of a source follow from the records taken from it.
const MUSTER_PARTIES = [
  ['anna', 'Anna Beispiel', 'person'], ['carl', 'Carl Muster', 'person'], ['familie', 'Familie Beispiel', 'family'],
  ['museum', 'Museum Musterstadt', 'body'], ['bibliothek', 'Musterbibliothek', 'body'], ['musterstadt', 'Musterstadt', 'place'],
  ['brief', ['Brief', 'Letter'], 'subject'], ['ausschnitt', ['Zeitungsausschnitt', 'Newspaper clipping'], 'subject'],
].map(([key, label, kind]) => ({ key, label, kind }));
const MUSTER_CONNECTIONS = {
  'r-estate': ['anna', 'familie'], 'r-estate-ed': ['familie', 'musterstadt'], 'r-estate-portal': ['anna'],
  'r-ed-section': ['familie'], 'r-clipping': ['carl', 'musterstadt', 'ausschnitt'], 'r-copy': ['carl', 'anna', 'brief'],
  'r-cv': ['anna'], 'r-draft': ['carl', 'anna', 'brief'], 'r-letter-cat': ['anna', 'carl', 'brief'],
  'r-letter-ed': ['anna', 'carl', 'musterstadt'], 'r-letter-portal': ['anna', 'carl'], 'r-report': ['carl', 'anna', 'museum'],
  'r-union-14': ['anna', 'museum'], 'r-union-31': ['carl', 'bibliothek'], 'r-register-carl': ['carl'],
};
const MUSTER_GAP_ABOUT = { 'empty-open': 'anna', 'empty-search': 'anna', 'v-gap-carl': 'carl', 'v-gap-clippings': 'ausschnitt', 'empty-stated': 'brief' };
// Part labels of the fixture per language, as the design book shows them; other labels stand as they are.
const PART_WORDS = {
  'records after md0900, which the database did not serve': ['Nachweise nach md0900', 'Records after md0900'],
  '2/2, 2/2. Lebenslauf, selbstverfasst, 1878?, Fotokopie': ['2/2. Lebenslauf, 1878?', '2/2. CV, 1878?'],
  'NL 12, Nachlass Anna Beispiel': ['NL 12, Nachlass Anna Beispiel', 'NL 12, papers of Anna Beispiel'],
  'Form einer Repräsentation': ['Form einer Repräsentation', 'Form of a representation'],
  letter: ['Brief', 'Letter'], 'newspaper clipping': ['Zeitungsausschnitt', 'Newspaper clipping'],
  'register of persons': ['Personenregister', 'Register of persons'],
};
// Entity signs of the token set, on the 16 unit grid of the design book.
const ENTITY_DRAW = {
  person: () => [s('circle', { cx: 8, cy: 4.9, r: 2.9 }), s('path', { d: 'M2.5 14.25c0-4 2.4-6 5.5-6s5.5 2 5.5 6Z' })],
  family: () => [
    s('circle', { cx: 5.5, cy: 5, r: 2.5 }), s('path', { d: 'M1.5 14.25c0-3.6 1.8-5.4 4-5.4s4 1.8 4 5.4Z' }),
    s('circle', { cx: 11.5, cy: 6.75, r: 2 }), s('path', { d: 'M8.75 14.25c0-2.7 1.2-4.1 2.75-4.1s2.75 1.4 2.75 4.1Z' }),
  ],
  body: () => [s('path', { d: 'M1.75 6 8 2l6.25 4Z' }), ...[3, 7, 11].map((x) => s('rect', { x, y: 7, width: 2, height: 5.25 })), s('rect', { x: 1.75, y: 12.75, width: 12.5, height: 1.5 })],
  place: () => [s('path', { 'fill-rule': 'evenodd', d: 'M8 1.75C5.1 1.75 3 3.9 3 6.6 3 10.1 8 14.5 8 14.5s5-4.4 5-7.9C13 3.9 10.9 1.75 8 1.75ZM8 8.35a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Z' })],
  subject: () => [s('path', { 'fill-rule': 'evenodd', d: 'M1.75 3.5H9.25L14.25 8 9.25 12.5H1.75ZM4.75 9.25a1.25 1.25 0 1 0 0-2.5 1.25 1.25 0 0 0 0 2.5Z' })],
};

const state = { case: 'musterland', lang: 'de', filter: null, party: '', hover: null, selected: null };
let labels = null;
let model = null;
const cache = {};
const T = () => TEXT[state.lang];
const li = () => (state.lang === 'de' ? 0 : 1);

function word(key) {
  if (ROLE[key]) return labels.roles[ROLE[key]].word[state.lang];
  return T()[key][0];
}
function definition(key) {
  if (ROLE[key]) return labels.roles[ROLE[key]].definition[state.lang] ?? null;
  return T()[key]?.[1] ?? null;
}
const fmt = (n) => new Intl.NumberFormat(T().locale).format(n);
function share(taken, inSource) {
  const p = (100 * taken) / inSource;
  const digits = p > 0 && p < 1 ? 2 : 0;
  return `${new Intl.NumberFormat(T().locale, { maximumFractionDigits: digits, minimumFractionDigits: digits }).format(p)} %`;
}
const dateWords = (iso) => new Intl.DateTimeFormat(T().locale, { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC' }).format(new Date(iso));
const partyLabel = (p) => (Array.isArray(p.label) ? p.label[li()] : p.label);
// One archive box per decimal digit of the count, so 9 fills one box, 55 two and 211,000 six.
const boxesFor = (n) => Math.max(1, String(Math.max(1, Math.round(n))).length);

// Derivation. One entry per row of the survey; nothing here is counted twice.
function surveyKey(row) {
  if (row.kind === 'reach') {
    if (row.inSource === null) return 'notCounted';
    if (!row.taken) return 'nothingTaken';
    return row.taken >= row.inSource ? 'complete' : 'partlyTaken';
  }
  return row.state;
}
function derive(fx) {
  const recordsBySource = new Map();
  for (const r of fx.records ?? []) {
    if (!recordsBySource.has(r.source)) recordsBySource.set(r.source, []);
    recordsBySource.get(r.source).push(r);
  }
  const illustrated = !fx.parties;
  const parties = fx.parties ?? MUSTER_PARTIES;
  const rows = [];
  const sources = [];
  for (const src of fx.sources) {
    const recs = recordsBySource.get(src.key) ?? [];
    const srcParties = new Set(illustrated ? recs.flatMap((r) => MUSTER_CONNECTIONS[r.key] ?? []) : src.parties ?? []);
    const byRule = recs.reduce((n, r) => n + r.datings.filter((d) => d.proof.status === 'confirmedByRule').length
      + r.quantities.filter((q) => q.proof?.status === 'confirmedByRule').length, 0);
    const entry = { src, rows: [], byRule };
    for (const row of src.rows) {
      const about = illustrated ? MUSTER_GAP_ABOUT[row.key] : row.about;
      const e = {
        id: `${src.key}/${row.key}`, src, row, survey: surveyKey(row), status: row.proof.status,
        producer: row.proof.producerKind, decision: row.proof.decision,
        parties: row.kind === 'reach' ? [...srcParties] : about ? [about] : [],
      };
      entry.rows.push(e);
      rows.push(e);
    }
    sources.push(entry);
  }
  const most = (key) => {
    const c = new Map();
    for (const r of rows) c.set(r[key], (c.get(r[key]) ?? 0) + 1);
    return [...c].sort((a, b) => b[1] - a[1])[0]?.[0];
  };
  const maxBoxes = Math.max(3, ...rows.filter((r) => r.row.kind === 'reach' && r.row.inSource !== null).map((r) => boxesFor(r.row.inSource)));
  return { fx, rows, sources, parties, defaultProducer: most('producer'), maxBoxes };
}

const DECIDED = new Set(['confirmed', 'confirmedByRule', 'rejected']);
function matchesFilter(e) {
  const k = state.filter;
  if (k) {
    const hit = {
      taken: () => e.row.kind === 'reach' && e.row.taken > 0,
      inSource: () => e.row.kind === 'reach' && e.row.inSource !== null && e.row.taken < e.row.inSource,
      notCounted: () => e.survey === 'notCounted',
    }[k]?.() ?? (e.survey === k || e.status === k || e.producer === k);
    if (!hit) return false;
  }
  return !state.party || e.parties.includes(state.party);
}
// A rejected row stands in the plan only while the reader asks for rejected rows (knowledge/design.md, Mark language).
const drawn = (e) => e.status !== 'rejected' || state.filter === 'rejected';

// Geometry of the plan at the current width.
// k enlarges spacing and boxes of a small survey so that the plan fills the first screen; text keeps its size.
// A dense survey drops the shelf labels: a shelf is named in its tooltip and in the table, and only a doubted shelf
// keeps its label, as a tag, so the work state is the only text inside the rooms.
function geometry(width, k = 1) {
  const narrow = width < 640;
  const dense = isDense();
  if (dense) {
    return {
      narrow, dense, rowH: narrow ? 26 : 18, box: narrow ? 11 : 14, boardH: 9, pad: narrow ? 8 : 12, corridor: narrow ? 8 : 12,
      head: 28, foot: 10, minCol: narrow ? 330 : 300, targetLines: narrow ? 99 : 14, font: 13,
    };
  }
  return {
    narrow, dense, rowH: Math.round((narrow ? 32 : 28) * k), box: Math.round((narrow ? 12 : 22) * k), boardH: Math.round((narrow ? 10 : 12) * k),
    pad: narrow ? 10 : 16,
    corridor: narrow ? 8 : 14, head: 30, foot: 12, minCol: narrow ? 300 : 400, targetLines: narrow ? 99 : 9, font: 13,
  };
}

let measureCtx = null;
function textWidth(text, font) {
  measureCtx ??= document.createElement('canvas').getContext('2d');
  measureCtx.font = font;
  return measureCtx.measureText(text).width;
}
// Shortens a label to its width; the full text becomes the tooltip.
function fitText(text, max, font) {
  if (textWidth(text, font) <= max) return { text, cut: false };
  let lo = 0;
  let hi = text.length;
  while (lo < hi) {
    const mid = Math.ceil((lo + hi) / 2);
    if (textWidth(`${text.slice(0, mid).trimEnd()}…`, font) <= max) lo = mid;
    else hi = mid - 1;
  }
  return { text: `${text.slice(0, lo).trimEnd()}…`, cut: true };
}

function partWords(row) {
  const raw = row.part?.label ?? '';
  return PART_WORDS[raw]?.[li()] ?? raw;
}
// The lines of one shelf unit: the title line carries the whole-source board, further lines carry parts and gaps.
// In a dense survey the gap rows of a source stand as small bays on its title line instead of lines of their own,
// named in their tooltip, so that a first screen of several hundred shelves stays within the text budget.
function unitLines(entry, dense) {
  const rows = entry.rows.filter(drawn);
  const whole = rows.find((r) => r.row.whole) ?? null;
  const rest = rows.filter((r) => r !== whole).sort((a, b) => (a.row.kind === 'reach' ? 0 : 1) - (b.row.kind === 'reach' ? 0 : 1));
  const extras = dense ? rest.filter((e) => e.row.kind === 'gap') : [];
  return [{ title: true, e: whole, extras }, ...rest.filter((e) => !extras.includes(e)).map((e) => ({ title: false, e, extras: [] }))];
}
const isDense = () => model.rows.length > 120;
// Length of a drawn board, so that bays can follow it.
function boardLen(e, g, maxBoxes) {
  if (!e) return 0;
  if (e.row.kind === 'reach') return (e.row.inSource !== null ? boxesFor(e.row.inSource) : Math.min(2, maxBoxes)) * g.box + 4;
  return (e.row.whole ? Math.min(2, maxBoxes) : 1) * g.box;
}

// The plan takes as many room columns as fit, but no more than leave it shorter than the first screen: a small
// survey is drawn larger rather than leaving empty floor under it.
function layout(width) {
  const g = geometry(width);
  const most = Math.max(1, Math.floor(width / g.minCol));
  if (g.dense || g.narrow || most <= 2) return layoutWith(width, most);
  const avail = window.innerHeight - document.getElementById('plan').offsetTop - 16;
  for (let c = most; c > 2; c -= 1) {
    const L = layoutWith(width, c);
    if (L.height >= avail) return L;
  }
  const L = layoutWith(width, 2);
  if (L.height >= avail) return L;
  return layoutWith(width, 2, Math.min(1.4, avail / L.height));
}
function layoutWith(width, C, k = 1) {
  const g = geometry(width, k);
  const colW = width / C;
  const holders = new Map(model.fx.holders.map((x) => [x.key, x]));
  const rooms = new Map();
  for (const entry of model.sources) {
    const lines = unitLines(entry, isDense());
    const key = entry.src.holder;
    if (!rooms.has(key)) rooms.set(key, { holder: holders.get(key) ?? { key, label: key, kind: 'none' }, units: [] });
    rooms.get(key).units.push({ entry, lines, h: lines.length * g.rowH + 6 });
  }
  const order = { node: 0, several: 1, none: 2 };
  const list = [...rooms.values()].sort((a, b) => order[a.holder.kind] - order[b.holder.kind] || b.units.length - a.units.length
    || a.holder.label.localeCompare(b.holder.label));
  const target = g.targetLines * g.rowH;
  for (const r of list) {
    r.total = r.units.reduce((n, u) => n + u.h, 0);
    r.w = Math.min(C, r.units.length, Math.max(1, Math.ceil(r.total / target)));
  }
  // Units flow down the columns of a room in order; a column closes once it reaches its share of the height.
  const flow = (r) => {
    r.cols = Array.from({ length: r.w }, () => []);
    const share = r.total / r.w;
    let c = 0;
    let hgt = 0;
    for (const u of r.units) {
      if (hgt > 0 && hgt + u.h / 2 > share && c < r.w - 1) { c += 1; hgt = 0; }
      r.cols[c].push(u);
      hgt += u.h;
    }
    r.contentH = Math.max(...r.cols.map((col) => col.reduce((n, u) => n + u.h, 0)));
    r.height = g.head + r.contentH + g.foot;
  };
  // Rooms are packed like a masonry wall: each takes the span of columns whose floor is highest, so a small room
  // never stretches to the height of a large neighbour. Every column keeps the same width, so all boards share one
  // box size and one baseline offset. The open floor of sources without a holder lies below the building.
  const floor = Array(C).fill(0);
  const yard = list.filter((r) => r.holder.kind === 'none');
  for (const r of list.filter((x) => x.holder.kind !== 'none')) {
    flow(r);
    let best = 0;
    let bestY = Infinity;
    for (let c = 0; c + r.w <= C; c += 1) {
      const top = Math.max(...floor.slice(c, c + r.w));
      if (top < bestY - 0.5) { bestY = top; best = c; }
    }
    r.x = best * colW;
    r.y = bestY;
    r.width = r.w * colW;
    for (let c = best; c < best + r.w; c += 1) floor[c] = bestY + r.height;
  }
  let y = Math.max(0, ...floor);
  for (const r of yard) {
    r.w = Math.min(C, r.units.length);
    flow(r);
    r.x = 0;
    r.y = y;
    r.width = C * colW;
    y += r.height;
  }
  return { g, C, colW, rooms: list, height: y };
}

// Signs of the plan. Every board is drawn on its own baseline at (x0, cy).
function boardSign(e, x0, cy, g, maxBoxes) {
  const top = cy - g.boardH / 2;
  const bot = cy + g.boardH / 2;
  const row = e.row;
  const parts = [];
  if (row.kind === 'reach' && row.inSource !== null) {
    const n = boxesFor(row.inSource);
    const len = n * g.box;
    // The share taken fills the boxes from the left; the gaps between boxes stay open, so the boxes stay countable.
    const fillEnd = x0 + (row.taken > 0 ? Math.max(1.5, (len * row.taken) / row.inSource) : 0);
    for (let i = 0; i < n; i += 1) {
      const bx = x0 + i * g.box + 1;
      const w = Math.min(g.box - 2, Math.max(0, fillEnd - bx));
      if (w > 0) parts.push(s('rect', { class: 'fill', x: bx, y: top + 1.5, width: Math.max(w, 1.5), height: g.boardH - 2.5 }));
      parts.push(s('rect', { class: 'box', x: bx, y: top + 1.5, width: g.box - 2, height: g.boardH - 2.5 }));
    }
    parts.push(s('path', { class: 'back', d: `M${x0} ${top}H${x0 + len}` }));
    parts.push(s('path', { class: 'edge', d: `M${x0} ${top}V${bot}H${x0 + len}V${top}` }));
  } else if (row.kind === 'reach') {
    // Unknown size: an open shelf, front edge only, breaking off where nobody counted.
    const len = Math.min(2, maxBoxes) * g.box;
    parts.push(s('path', { class: 'edge', d: `M${x0} ${top}V${bot}H${x0 + len}` }));
    const bx = x0 + len;
    parts.push(s('path', { class: 'break', d: `M${bx - 2} ${top - 2}L${bx + 1} ${cy - 1.5}L${bx - 3} ${cy + 1.5}L${bx} ${bot + 2}` }));
  } else if (e.survey === 'notChecked') {
    const len = (row.whole ? Math.min(2, maxBoxes) : 1) * g.box;
    parts.push(s('rect', { class: 'unchecked', x: x0 + 0.5, y: top + 0.5, width: len - 1, height: g.boardH - 1 }));
  } else {
    parts.push(s('rect', { class: 'edge', x: x0 + 0.5, y: top + 0.5, width: g.box - 1, height: g.boardH - 1 }));
    const mx = x0 + g.box / 2;
    if (e.survey === 'noResult') parts.push(s('path', { class: 'mark', d: `M${mx - 2.5} ${cy - 2.5}L${mx + 2.5} ${cy + 2.5}M${mx + 2.5} ${cy - 2.5}L${mx - 2.5} ${cy + 2.5}` }));
    else parts.push(s('path', { class: 'mark', d: `M${mx - 3} ${cy}H${mx + 3}` }));
  }
  return parts;
}
function producerSign(kind, x, cy, size = 12) {
  const k = size / 16;
  const g = s('g', { class: `producer producer-${kind}`, transform: `translate(${x} ${cy - size / 2}) scale(${k})` });
  if (kind === 'person') g.append(s('circle', { cx: 8, cy: 8, r: 5.6 }));
  else if (kind === 'ruleProgram') g.append(s('rect', { x: 3, y: 3, width: 10, height: 10 }));
  else g.append(s('path', { class: 'ai', d: SPARKLE }));
  return g;
}

function drawPlan() {
  const fig = document.getElementById('plan');
  const width = Math.floor(fig.clientWidth);
  if (width < 240) return;
  const L = layout(width);
  const { g } = L;
  const font = `${g.font}px ${getComputedStyle(document.body).fontFamily}`;
  const roomFont = `600 12px ${getComputedStyle(document.body).fontFamily}`;
  const svg = s('svg', { width, height: L.height, viewBox: `0 0 ${width} ${L.height}`, role: 'group', 'aria-label': T().title });
  const unitW = L.colW - g.corridor - 2 * g.pad;
  const signW = 16;
  const boardW = model.maxBoxes * g.box + 8 + (isDense() ? 2 * (g.box + 5) : 0);
  // Labels stop where they need to, so the boards stand close to their names even in a wide room column.
  const labelW = g.dense ? -6 : Math.min(unitW - boardW - signW - 6, g.narrow ? 400 : 300);
  for (const r of L.rooms) {
    const yard = r.holder.kind === 'none';
    const x = r.x + g.corridor / 2;
    const y = r.y + g.corridor / 2;
    const w = r.width - g.corridor;
    const hgt = r.height - g.corridor;
    const name = (T().holders[r.holder.kind] ?? r.holder.label).toUpperCase();
    const fitted = fitText(name, w - 40, roomFont);
    const nameW = textWidth(fitted.text, roomFont) * 1.08 + 12;
    const room = s('g', { class: `room${yard ? ' yard' : ''}` });
    // The wall opens where the room name stands, as on a drawn plan.
    room.append(s('path', { class: 'wall', d: `M${x + 14} ${y}H${x}V${y + hgt}H${x + w}V${y}H${x + 14 + nameW}` }));
    const label = s('text', { class: 'room-name', x: x + 20, y: y + 4, text: fitted.text });
    if (fitted.cut || yard) {
      label.setAttribute('data-tip', yard ? T().noneTip : r.holder.label);
      label.setAttribute('tabindex', 0);
    }
    room.append(label);
    r.cols.forEach((col, ci) => {
      let uy = y + g.head - 4;
      const ux = x + g.pad + ci * L.colW;
      for (const u of col) {
        u.lines.forEach((line, li2) => {
          const cy = uy + li2 * g.rowH + g.rowH / 2;
          const e = line.e;
          const lg = s('g', { class: 'line' });
          const after = [];
          const text = line.title ? u.entry.src.title : partWords(e.row);
          const indent = line.title ? 0 : 12;
          const doubted = e?.status === 'doubted' || line.extras.some((x) => x.status === 'doubted');
          const hasSign = e && e.producer !== model.defaultProducer;
          const fitted2 = fitText(doubted ? `? ${text}` : text, labelW - indent - (doubted ? 14 : 0) - (hasSign ? 20 : 0), doubted ? `600 ${font}` : font);
          if (e) {
            lg.classList.add(DECIDED.has(e.status) ? 'decided' : 'open');
            lg.setAttribute('data-id', e.id);
            lg.setAttribute('tabindex', 0);
            lg.setAttribute('role', 'button');
            lg.setAttribute('aria-label', T().lineLabel(text, surveyWord(e), word(e.status)));
            lg.append(s('rect', { class: 'hit', x: ux - 4, y: cy - g.rowH / 2, width: g.dense ? unitW + 8 : labelW + boardW + signW + 14, height: g.rowH }));
          } else lg.classList.add('title-only');
          if (g.dense) {
            lg.setAttribute('data-tip', text);
            if (doubted) {
              // The tag belongs to the doubted row, which may be a bay, so that filters dim it with that row.
              const which = e?.status === 'doubted' ? e : line.extras.find((x) => x.status === 'doubted');
              const tx = ux + boardW + signW + 4;
              const fit = fitText(`? ${text}`, ux + unitW - tx - 10, `600 ${font}`);
              const tw = textWidth(fit.text, `600 ${font}`) + 10;
              after.push(s('g', { class: 'line tagline', 'data-id': which.id, 'data-tip': text },
                s('rect', { class: 'tag', x: tx, y: cy - 9, width: tw, height: 18, rx: 2 }),
                s('text', { class: 'tag-text', x: tx + 5, y: cy, text: fit.text })));
            }
          } else if (doubted) {
            const tw = textWidth(fitted2.text, `600 ${font}`) + 10;
            lg.append(s('rect', { class: 'tag', x: ux + indent - 2, y: cy - 10, width: tw, height: 20, rx: 2 }));
            lg.append(s('text', { class: 'tag-text', x: ux + indent + 3, y: cy, text: fitted2.text }));
          } else {
            lg.append(s('text', { class: line.title ? 'label' : 'label part', x: ux + indent, y: cy, text: fitted2.text }));
          }
          if (fitted2.cut && !g.dense) lg.setAttribute('data-tip', text);
          if (e) {
            lg.append(...boardSign(e, ux + labelW + 6, cy, g, model.maxBoxes));
            // The producer sign stands beside the name it qualifies, apart from the boxes of the shelf.
            const nameEnd = ux + indent + (doubted ? textWidth(fitted2.text, `600 ${font}`) + 8 : textWidth(fitted2.text, font));
            if (hasSign) lg.append(producerSign(e.producer, g.dense ? ux + boardW + 2 : nameEnd + 6, cy));
          }
          line.extras.forEach((x, i) => {
            const bx = ux + labelW + 6 + boardLen(e, g, model.maxBoxes) + (e ? 6 : 0) + i * (g.box + 5);
            const part = partWords(x.row);
            after.push(s('g', {
              class: `line bay ${DECIDED.has(x.status) ? 'decided' : 'open'}`, 'data-id': x.id, tabindex: 0, role: 'button',
              'aria-label': T().lineLabel(part, surveyWord(x), word(x.status)), 'data-tip': `${part}: ${surveyWord(x)}`,
            }, s('rect', { class: 'hit', x: bx - 2, y: cy - g.rowH / 2, width: g.box + 4, height: g.rowH }), boardSign(x, bx, cy, g, model.maxBoxes)));
          });
          room.append(lg, ...after);
        });
        uy += u.h;
      }
    });
    svg.append(room);
  }
  const old = fig.querySelector('svg');
  if (old) old.replaceWith(svg);
  else fig.append(svg);
  document.getElementById('plan-desc').textContent = T().planDesc({ holders: L.rooms.length, sources: model.sources.length });
  applyHighlight();
}

function surveyWord(e) {
  if (e.row.kind === 'reach') return T().rowState[e.survey];
  return word(e.survey);
}

// Legend and filter. Row one holds the survey signs and the box scale, row two status, origin and parties.
function legendFace(key) {
  const svg = (w, ...children) => s('svg', { class: 'lsign', viewBox: `0 0 ${w} 16`, width: w, height: 16, 'aria-hidden': 'true' }, children);
  const g = { boardH: 9, box: 12 };
  const fake = (row, survey, status = 'proposal') => ({ row, survey, status });
  switch (key) {
    case 'taken': return svg(26, boardSign(fake({ kind: 'reach', taken: 15, inSource: 20 }, 'partlyTaken'), 1, 8, g, 3));
    case 'inSource': return svg(26, boardSign(fake({ kind: 'reach', taken: 0, inSource: 20 }, 'nothingTaken'), 1, 8, g, 3));
    case 'notCounted': return svg(30, boardSign(fake({ kind: 'reach', taken: 3, inSource: null }, 'notCounted'), 1, 8, { ...g, box: 8 }, 3));
    case 'notChecked': case 'noResult': case 'absenceStated':
      return svg(14, boardSign(fake({ kind: 'gap', whole: false }, key), 1, 8, g, 3));
    case 'doubted':
      // The tag of a doubted shelf: an ink plate with a question mark cut out of it.
      return s('svg', { class: 'lsign ltag', viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' },
        s('rect', { x: 0.5, y: 0.5, width: 15, height: 15, rx: 2 }),
        s('path', { d: 'M5.4 5.6a2.6 2.6 0 1 1 3.7 2.4c-.7.35-1.1.8-1.1 1.6M8 12v.2' }));
    case 'proposal': case 'confirmed': case 'confirmedByRule': case 'rejected':
      // A shelf name drawn as a bar: ink while open, muted once a person decided.
      return s('svg', { class: `lsign lname ${DECIDED.has(key) ? 'decided' : 'open'}`, viewBox: '0 0 22 16', width: 22, height: 16, 'aria-hidden': 'true' },
        s('rect', { x: 1, y: 6, width: 20, height: 4, rx: 1 }));
    default: return s('svg', { class: 'lsign', viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, producerSign(key, 0, 8, 16));
  }
}
function legendButton(key, extra = null) {
  const pressed = state.filter === key;
  const isKi = key === 'llmAgent';
  return h('button', {
    type: 'button', class: `entry${isKi ? ' ki' : ''}`, 'aria-pressed': String(pressed), 'data-key': key, 'data-tip': definition(key),
    onclick: () => { state.filter = pressed ? null : key; render(); },
  }, legendFace(key), h('span', { class: isKi ? 'ki-word' : null, text: isKi ? T().ki : cap(word(key)) }), extra);
}
function scaleBar() {
  // An architect's graphic scale: alternating boxes, each closing at the next power of ten.
  const n = model.maxBoxes;
  // On a phone the scale is shorter and names every other box, as drawn scale bars do.
  const narrow = window.innerWidth < 640;
  const bw = narrow ? 36 : 54;
  const svg = s('svg', { class: 'scale', viewBox: `0 0 ${n * bw + 2} 22`, width: n * bw + 2, height: 22, 'aria-hidden': 'true' });
  for (let i = 0; i < n; i += 1) {
    svg.append(s('rect', { class: i % 2 ? 'scale-light' : 'scale-dark', x: 1 + i * bw, y: 1, width: bw, height: 5 }));
    if (!narrow || i % 2 === 0) svg.append(s('text', { class: 'scale-num', x: 1 + i * bw + bw / 2, y: 19, text: fmt(10 ** (i + 1) - 1) }));
  }
  return h('span', { class: 'scale-item', tabindex: 0, 'data-tip': T().scaleTip },
    h('span', { class: 'scale-word', text: T().scale }), svg);
}
function partySelect() {
  const sel = h('select', { id: 'party', 'aria-label': T().groups.parties, 'data-tip': T().partiesNote, onchange: (ev) => { state.party = ev.target.value; render(); } },
    h('option', { value: '', text: T().allParties }));
  const kinds = Object.keys(T().kinds);
  for (const kind of kinds) {
    const ps = model.parties.filter((p) => p.kind === kind);
    if (!ps.length) continue;
    sel.append(h('optgroup', { label: T().kinds[kind] }, ps.map((p) => h('option', { value: p.key, text: partyLabel(p), selected: p.key === state.party }))));
  }
  const chosen = model.parties.find((p) => p.key === state.party);
  const chip = chosen
    ? h('span', { class: `chip chip-${chosen.kind}` },
      s('svg', { class: `esign e-${chosen.kind}`, viewBox: '0 0 16 16', width: 14, height: 14, 'aria-hidden': 'true' }, ENTITY_DRAW[chosen.kind]()),
      h('span', { text: `${T().kinds[chosen.kind]}, ${T().invented}` }))
    : null;
  return h('span', { class: 'party-pick' }, chip, sel);
}
function renderLegend() {
  const present = (k) => model.rows.some((e) => e.status === k);
  const group = (name, ...items) => h('div', { class: 'legend-group', role: 'group', 'aria-label': T().groups[name] },
    h('span', { class: 'legend-name', 'aria-hidden': 'true', text: T().groups[name] }), items);
  const dp = model.defaultProducer;
  const others = ['person', 'ruleProgram', 'llmAgent'].filter((k) => k !== dp && model.rows.some((e) => e.producer === k));
  const focused = document.activeElement?.closest?.('.entry')?.dataset.key;
  const bar = document.getElementById('legend');
  bar.replaceChildren(
    h('div', { class: 'legend-row' },
      group('survey', ['taken', 'inSource', 'notCounted', 'notChecked', 'noResult', 'absenceStated'].map((k) => legendButton(k)))),
    h('div', { class: 'legend-row' },
      group('status', ['doubted', 'proposal', 'confirmed', 'confirmedByRule', 'rejected'].filter(present)
        .map((k) => legendButton(k, k === 'doubted' || k === 'proposal' ? h('span', { class: 'unmarked', text: T().open }) : null))),
      group('origin', legendButton(dp, h('span', { class: 'unmarked', text: T().unmarked })), others.map((k) => legendButton(k))),
      partySelect()),
  );
  const back = focused && bar.querySelector(`[data-key="${CSS.escape(focused)}"]`);
  if (back) back.focus();
}

// The table gives the exact numbers, grouped by room in the order of the plan.
function renderTable() {
  const L = layout(Math.floor(document.getElementById('plan').clientWidth));
  const c = T().col;
  const head = h('tr', {},
    h('th', { scope: 'col', text: c.source }), h('th', { scope: 'col', text: c.survey }),
    h('th', { scope: 'col', class: 'num', text: c.taken }), h('th', { scope: 'col', class: 'num', text: c.inSource }),
    h('th', { scope: 'col', class: 'num', text: c.share }), h('th', { scope: 'col', text: c.status }),
    h('th', { scope: 'col' }, c.origin, ' ', s('svg', { class: 'lsign', viewBox: '0 0 16 16', width: 13, height: 13, 'aria-hidden': 'true' }, producerSign(model.defaultProducer, 0, 8, 16)), ' ', T().ki, c.originRest),
    h('th', { scope: 'col', text: c.decided }));
  const body = h('tbody');
  const countUnit = model.fx.case.countUnit?.label;
  for (const r of L.rooms) {
    body.append(h('tr', { class: 'group' }, h('th', { scope: 'rowgroup', colspan: 8, text: T().holders[r.holder.kind] ?? r.holder.label })));
    for (const col of r.cols) for (const u of col) {
      const entry = u.entry;
      const rows = u.lines.flatMap((l) => [l.e, ...l.extras]).filter(Boolean);
      // A source whose rows are all parts gets a title row of its own, as in the plan.
      if (!u.lines[0].e) body.append(h('tr', { class: 'title-only' }, h('td', { colspan: 8, text: entry.src.title })));
      const hidden = entry.rows.filter((e) => !drawn(e));
      for (const e of [...rows, ...hidden]) {
        const row = e.row;
        const title = row.whole ? entry.src.title : partWords(row);
        const unit = row.unit && row.unit.label !== countUnit ? ` ${row.unit.label}` : '';
        const isFirstReach = e === entry.rows.find((x) => x.row.kind === 'reach');
        const status = [];
        if (e.status === 'doubted') status.push(h('span', { class: 'ttag', text: `? ${word('doubted')}` }));
        else if (e.status !== 'proposal') status.push(h('span', { class: 'quiet', text: word(e.status) }));
        if (isFirstReach && entry.byRule) status.push(h('span', { class: 'quiet', text: `${status.length ? ', ' : ''}${T().datingByRule(entry.byRule)}` }));
        const origin = e.producer !== model.defaultProducer
          ? h('span', { class: 'signed' }, s('svg', { class: 'lsign', viewBox: '0 0 16 16', width: 13, height: 13, 'aria-hidden': 'true' }, producerSign(e.producer, 0, 8, 16)), word(e.producer))
          : null;
        const decided = e.decision ? `${dateWords(e.decision.on)}, ${e.decision.by}` : '';
        body.append(h('tr', { 'data-id': e.id, class: `${DECIDED.has(e.status) ? 'decided' : ''}${drawn(e) ? '' : ' offplan'}`, tabindex: -1 },
          h('td', { class: row.whole ? 'src' : 'src part' }, h('span', { translate: 'no', text: title })),
          h('td', { text: surveyWord(e) }),
          h('td', { class: 'num', text: row.taken !== null ? fmt(row.taken) : '' }),
          h('td', { class: 'num' }, row.inSource !== null ? fmt(row.inSource) : '', unit ? h('span', { class: 'quiet', text: unit }) : null),
          h('td', { class: 'num', text: row.inSource ? share(row.taken ?? 0, row.inSource) : '' }),
          h('td', {}, status), h('td', {}, origin), h('td', { class: 'datum', translate: 'no', text: decided })));
      }
    }
  }
  const wrap = document.getElementById('table-wrap');
  wrap.setAttribute('aria-label', T().tableLabel);
  wrap.classList.toggle('long', model.rows.length > 60);
  wrap.replaceChildren(h('table', {}, h('thead', {}, head), body));
}

// Linked highlighting. Filters and parties dim what does not match; hover, focus and selection mark one row in the
// plan and in the table.
function applyHighlight() {
  const byId = new Map(model.rows.map((e) => [e.id, e]));
  const focus = state.hover ?? state.selected;
  for (const el of document.querySelectorAll('#plan [data-id], #table-wrap tr[data-id]')) {
    const e = byId.get(el.dataset.id);
    el.classList.toggle('dim', !matchesFilter(e));
    el.classList.toggle('hl', el.dataset.id === focus);
  }
}
let previewTimer = 0;
function wireLinking() {
  const onOver = (ev) => {
    const t = ev.target.closest?.('[data-id]');
    clearTimeout(previewTimer);
    previewTimer = setTimeout(() => { state.hover = t ? t.dataset.id : null; applyHighlight(); }, PREVIEW_DELAY);
  };
  for (const id of ['plan', 'table-wrap']) {
    const host = document.getElementById(id);
    host.addEventListener('pointerover', onOver);
    host.addEventListener('pointerleave', () => { clearTimeout(previewTimer); state.hover = null; applyHighlight(); });
    host.addEventListener('focusin', (ev) => { const t = ev.target.closest?.('[data-id]'); state.hover = t ? t.dataset.id : null; applyHighlight(); });
  }
  const select = (id) => {
    state.selected = state.selected === id ? null : id;
    applyHighlight();
    const row = state.selected && document.querySelector(`#table-wrap tr[data-id="${CSS.escape(id)}"]`);
    if (row) row.scrollIntoView({ block: 'nearest' });
  };
  const plan = document.getElementById('plan');
  plan.addEventListener('click', (ev) => { const t = ev.target.closest?.('[data-id]'); if (t) select(t.dataset.id); });
  plan.addEventListener('keydown', (ev) => {
    const t = ev.target.closest?.('[data-id]');
    if (t && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); select(t.dataset.id); }
  });
  document.getElementById('table-wrap').addEventListener('click', (ev) => {
    const t = ev.target.closest?.('tr[data-id]');
    if (!t) return;
    state.selected = state.selected === t.dataset.id ? null : t.dataset.id;
    applyHighlight();
    document.querySelector(`#plan [data-id="${CSS.escape(t.dataset.id)}"]`)?.scrollIntoView({ block: 'nearest' });
  });
}

// Tooltips open on hover and on keyboard focus, close on leave, blur and Escape, and hold nothing a task needs.
function wireTips() {
  const tip = document.getElementById('tip');
  const show = (t) => {
    const text = t.dataset.tip;
    if (!text) return;
    tip.textContent = text;
    tip.hidden = false;
    const r = t.getBoundingClientRect();
    const tw = tip.offsetWidth;
    const x = Math.min(Math.max(8, r.left + r.width / 2 - tw / 2), document.documentElement.clientWidth - tw - 8);
    const below = r.bottom + 8 + tip.offsetHeight < window.innerHeight;
    tip.style.left = `${x + window.scrollX}px`;
    tip.style.top = `${(below ? r.bottom + 6 : r.top - tip.offsetHeight - 6) + window.scrollY}px`;
  };
  const hide = () => { tip.hidden = true; };
  document.addEventListener('pointerover', (ev) => { const t = ev.target.closest?.('[data-tip]'); if (t) show(t); else hide(); });
  document.addEventListener('focusin', (ev) => { const t = ev.target.closest?.('[data-tip]'); if (t) show(t); else hide(); });
  document.addEventListener('focusout', hide);
  document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') hide(); });
}

function readHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  if (p.get('case') in PATHS.cases) state.case = p.get('case');
  if (p.get('lang') in TEXT) state.lang = p.get('lang');
}
function writeHash() {
  history.replaceState(null, '', `#case=${state.case}&lang=${state.lang}`);
}
function render() {
  document.documentElement.lang = state.lang;
  document.title = T().title;
  document.getElementById('title').textContent = T().title;
  const sel = document.getElementById('case');
  sel.replaceChildren(...Object.keys(PATHS.cases).map((k) => h('option', { value: k, text: T().cases[k], selected: k === state.case })));
  document.getElementById('case-label').textContent = state.lang === 'de' ? 'Fall' : 'Case';
  const lang = document.getElementById('lang');
  lang.textContent = T().other;
  lang.setAttribute('lang', state.lang === 'de' ? 'en' : 'de');
  document.getElementById('scale').replaceChildren(scaleBar());
  renderLegend();
  drawPlan();
  renderTable();
  applyHighlight();
  writeHash();
}
async function loadCase(key) {
  if (!cache[key]) {
    const res = await fetch(PATHS.cases[key]);
    if (!res.ok) throw new Error(`${res.status}`);
    cache[key] = derive(await res.json());
  }
  return cache[key];
}

async function main() {
  readHash();
  try {
    labels = await (await fetch(PATHS.labels)).json();
    model = await loadCase(state.case);
  } catch {
    const err = document.getElementById('error');
    err.textContent = TEXT[state.lang].loadError;
    err.hidden = false;
    return;
  }
  wireLinking();
  wireTips();
  document.getElementById('case').addEventListener('change', async (ev) => {
    state.case = ev.target.value;
    state.filter = null;
    state.party = '';
    state.selected = null;
    model = await loadCase(state.case);
    render();
  });
  document.getElementById('lang').addEventListener('click', () => { state.lang = state.lang === 'de' ? 'en' : 'de'; render(); });
  let lastW = 0;
  new ResizeObserver(() => {
    const w = document.getElementById('plan').clientWidth;
    if (Math.abs(w - lastW) > 2) { lastW = w; drawPlan(); renderTable(); applyHighlight(); }
  }).observe(document.getElementById('plan'));
  render();
}
main();
