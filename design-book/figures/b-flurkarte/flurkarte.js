// Variant B of the main figure of the Findbuch: a plot map. Each source is a plot, grouped by holder into districts.
// The edge of a plot grows by one step per power of ten of the entries in the source, a band filled from the bottom
// shows the share the survey took, and the status of each row stands as a cartographic signature, a nominal hatching
// whose direction, never its density, names the decision. The register below the map (the Flurbuch) carries the
// exact numbers, and map, legend and register highlight one another.
//
// A classic deferred script, so that the page shows its error line from file:// as well. Colours come from
// design/tokens.css, role words and definitions from design/labels.json. Data reach the DOM only through textContent
// and attributes.

const CASES = {
  musterland: '../../../viewer/public/cases/musterland.json',
  stress: 'stress.json',
};
const LABELS = '../../../design/labels.json';
const SVG_NS = 'http://www.w3.org/2000/svg';
const TIP_DELAY = 350;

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

// Page prose per language. Words of roles the model defines come from labels.json.
const TEXT = {
  de: {
    locale: 'de-AT', otherLanguage: 'English', otherLang: 'en',
    title: 'Flurkarte der Erhebung', invented: 'erfunden',
    cases: { musterland: 'Musterland', stress: 'Belastungsprobe' }, caseGroup: 'Fall',
    legend: 'Legende und Filter',
    groups: { survey: 'Erhebung', size: 'Größe', status: 'Status (Zeilen)', origin: 'Herkunft', parties: 'Beteiligte' },
    statusUnit: 'Zeilen der Erhebung je Status',
    sizeTip: 'Kantenlänge nach Größenklasse der Quelle: eine Stufe je Zehnerpotenz ihrer Einträge. Fläche und Kante sind kein Maßstab, eine Quelle mit 211 000 Einträgen ist nur gut doppelt so breit wie eine mit 55. Genaue Zahlen stehen im Tooltip und im Flurbuch.',
    sizeName: 'Größenklasse',
    takenWord: 'übernommen',
    takenTip: 'Füllung von unten: Anteil der übernommenen an den Einträgen der Quelle. Wo der Umfang nicht gezählt ist, steht nur ein schmaler Sockel.',
    notCountedTip: 'Gepunktete Grenze: den Umfang der Quelle hat niemand gezählt. Das Flurstück zeigt dann nur die Mindestgröße aus den übernommenen Einträgen.',
    otherwise: (w) => `${w}, wo unmarkiert`,
    allParties: 'alle (erfunden)', partiesLabel: 'Beteiligte hervorheben', illustration: 'Illustration, auf dieser Seite erfunden',
    map: 'Flurkarte: je Quelle ein Flurstück, je Verwahrer ein Bezirk',
    caption: 'Je Quelle ein Flurstück, je Verwahrer ein Bezirk. Die Kante wächst um eine Stufe je Zehnerpotenz der Einträge und ist kein Maßstab, die Füllung von unten zeigt den übernommenen Anteil.',
    register: 'Flurbuch, die Zahlen zur Karte',
    colNo: 'Nr.', colSource: 'Quelle und Teil', colSurvey: 'Erhebung', colTaken: 'Übernommen', colInSource: 'In der Quelle',
    colShare: 'Anteil', colStatus: 'Status', otherwiseHead: 'sonst', colOrigin: 'Herkunft', colParties: 'Beteiligte',
    whole: 'ganze Quelle', of: 'von', taken: 'übernommen', unknownSize: 'Umfang nicht gezählt',
    holders: { several: 'Mehrere Verwahrer', none: 'Ohne Verwahrer' },
    decidedBy: (who, when) => `${who}, ${when}`,
    ruleDatings: (n) => (n === 1 ? '1 Datierung regelbestätigt' : `${n} Datierungen regelbestätigt`),
    state: { complete: 'vollständig übernommen', partlyTaken: 'teilweise übernommen', nothingTaken: 'nichts übernommen', notCounted: 'nicht gezählt' },
    loadError: 'Die Daten des Falls ließen sich nicht laden.',
    fileError: 'Die Daten lassen sich nur über einen lokalen Webserver laden, etwa unter http://localhost:8765/design-book/figures/b-flurkarte/.',
  },
  en: {
    locale: 'en-GB', otherLanguage: 'Deutsch', otherLang: 'de',
    title: 'Plot map of the survey', invented: 'invented',
    cases: { musterland: 'Musterland', stress: 'Stress test' }, caseGroup: 'Case',
    legend: 'Legend and filter',
    groups: { survey: 'Survey', size: 'Size', status: 'Status (rows)', origin: 'Origin', parties: 'Parties' },
    statusUnit: 'Rows of the survey per status',
    sizeTip: 'Edge by size class of the source: one step per power of ten of its entries. Neither area nor edge is to scale; a source of 211,000 entries is only about twice as wide as one of 55. The tooltip and the register give the exact numbers.',
    sizeName: 'Size class',
    takenWord: 'taken',
    takenTip: 'Fill from the bottom: the share of entries taken among the entries of the source. Where the extent was not counted, only a narrow base stands.',
    notCountedTip: 'Dotted boundary: nobody counted the extent of the source. The plot then shows only the minimum size the entries taken imply.',
    otherwise: (w) => `${w} where unmarked`,
    allParties: 'all (invented)', partiesLabel: 'Highlight a party', illustration: 'illustration, invented for this page',
    map: 'Plot map: one plot per source, one district per holder',
    caption: 'One plot per source, one district per holder. The edge grows by one step per power of ten of the entries and is not to scale; the fill from the bottom shows the share taken.',
    register: 'Register, the numbers behind the map',
    colNo: 'No.', colSource: 'Source and part', colSurvey: 'Survey', colTaken: 'Taken', colInSource: 'In the source',
    colShare: 'Share', colStatus: 'Status', otherwiseHead: 'otherwise', colOrigin: 'Origin', colParties: 'Parties',
    whole: 'whole source', of: 'of', taken: 'taken', unknownSize: 'extent not counted',
    holders: { several: 'Several holders', none: 'No holder' },
    decidedBy: (who, when) => `${who}, ${when}`,
    ruleDatings: (n) => (n === 1 ? '1 dating confirmed by rule' : `${n} datings confirmed by rule`),
    state: { complete: 'taken in full', partlyTaken: 'partly taken', nothingTaken: 'nothing taken', notCounted: 'not counted' },
    loadError: 'The data of the case could not be loaded.',
    fileError: 'The data load only through a local web server, for example at http://localhost:8765/design-book/figures/b-flurkarte/.',
  },
};
// Sign names of this variant, which differ from the shared register where the variant redraws a role.
const SIGN_NAMES = {
  taken: ['Füllung von unten', 'fill from the bottom'], notCounted: ['gepunktete Grenze', 'dotted boundary'],
  notChecked: ['Drahtgitter', 'wireframe'], noResult: ['Schlitz mit Kreuz', 'slot with cross'], absenceStated: ['Schlitz mit Strich', 'slot with dash'],
  proposal: ['ohne Signatur', 'no signature'], confirmed: ['waagrecht schraffiert', 'hatched across'],
  doubted: ['senkrecht schraffiert mit Fragezeichen', 'hatched upright with question mark'], rejected: ['gestrichen', 'struck through'],
  person: ['Kreis', 'circle'], ruleProgram: ['Quadrat', 'square'], llmAgent: ['vierzackiger Funken', 'four-pointed sparkle'],
};
const ROLE_OF = {
  notChecked: 'survey.not-checked', noResult: 'survey.no-result', absenceStated: 'survey.absence-stated',
  confirmed: 'status.confirmed', confirmedByRule: 'status.confirmed-by-rule', proposal: 'status.proposal', doubted: 'status.doubted',
  rejected: 'status.rejected', person: 'producer.person', ruleProgram: 'producer.rule', llmAgent: 'provenance.ai-generated',
};

// Illustration for Musterland, as on the design book: the fixture carries no participant roles, so the parties of
// each record and gap are invented there and here alike.
const MUSTERLAND_ENTITIES = {
  anna: { label: 'Anna Beispiel', kind: 'person' }, carl: { label: 'Carl Muster', kind: 'person' },
  familie: { label: 'Familie Beispiel', kind: 'family' }, museum: { label: 'Museum Musterstadt', kind: 'body' },
  bibliothek: { label: 'Musterbibliothek', kind: 'body' }, musterstadt: { label: 'Musterstadt', kind: 'place' },
  brief: { label: 'Brief', kind: 'subject' }, ausschnitt: { label: 'Zeitungsausschnitt', kind: 'subject' },
};
const MUSTERLAND_RECORD_PARTIES = {
  'r-estate': ['anna', 'familie'], 'r-estate-ed': ['familie', 'musterstadt'], 'r-estate-portal': ['anna'], 'r-ed-section': ['familie'],
  'r-clipping': ['carl', 'musterstadt', 'ausschnitt'], 'r-copy': ['carl', 'anna', 'brief'], 'r-cv': ['anna'],
  'r-draft': ['carl', 'anna', 'brief'], 'r-letter-cat': ['anna', 'carl', 'brief'], 'r-letter-ed': ['anna', 'carl', 'musterstadt'],
  'r-letter-portal': ['anna', 'carl'], 'r-report': ['carl', 'anna', 'museum'], 'r-union-14': ['anna', 'museum'],
  'r-union-31': ['carl', 'bibliothek'], 'r-register-carl': ['carl'],
};
const MUSTERLAND_GAP_PARTIES = { 'empty-open': 'anna', 'empty-search': 'anna', 'v-gap-carl': 'carl', 'v-gap-clippings': 'ausschnitt', 'empty-stated': 'brief' };
const ENTITY_GLYPHS = {
  person: ['M8 2a2.9 2.9 0 1 1 0 5.8A2.9 2.9 0 0 1 8 2Z', 'M2.5 14.25c0-4 2.4-6 5.5-6s5.5 2 5.5 6Z'],
  family: ['M5.5 2.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5Z', 'M1.5 14.25c0-3.6 1.8-5.4 4-5.4s4 1.8 4 5.4Z', 'M11.5 4.75a2 2 0 1 1 0 4 2 2 0 0 1 0-4Z', 'M8.75 14.25c0-2.7 1.2-4.1 2.75-4.1s2.75 1.4 2.75 4.1Z'],
  body: ['M1.75 6 8 2l6.25 4Z', 'M3 7h2v5.25H3Z', 'M7 7h2v5.25H7Z', 'M11 7h2v5.25h-2Z', 'M1.75 12.75h12.5v1.5H1.75Z'],
  place: ['M8 1.75C5.1 1.75 3 3.9 3 6.6 3 10.1 8 14.5 8 14.5s5-4.4 5-7.9C13 3.9 10.9 1.75 8 1.75ZM8 8.35a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Z'],
  subject: ['M1.75 3.5H9.25L14.25 8 9.25 12.5H1.75ZM4.75 9.25a1.25 1.25 0 1 0 0-2.5 1.25 1.25 0 0 0 0 2.5Z'],
};

const state = { lang: 'de', caseKey: 'musterland', filter: null, party: '', hot: null, selected: null };
let labels = null;
let model = null;
const T = () => TEXT[state.lang];
const li = () => (state.lang === 'de' ? 0 : 1);
const fmt = (n, digits = 0) => new Intl.NumberFormat(T().locale, { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(n);
const fmtDate = (iso) => new Intl.DateTimeFormat(T().locale, { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC' }).format(new Date(iso));
function fmtShare(x) {
  if (x === 0) return fmt(0);
  const pct = x * 100;
  if (pct < 1) return `${fmt(pct, 2)} %`;
  return `${fmt(pct, pct < 10 ? 1 : 0)} %`;
}
const word = (key) => labels.roles[ROLE_OF[key]]?.word[state.lang] ?? key;
const definition = (key) => labels.roles[ROLE_OF[key]]?.definition?.[state.lang] ?? null;
const pageWord = (role) => labels.pageRoles[role]?.word[state.lang];

// Derivation. One source becomes one plot with its rows, its size class, its share and its parties.
const STATUSES = ['proposal', 'confirmed', 'doubted', 'rejected'];
const GAPS = ['notChecked', 'noResult', 'absenceStated'];
function sizeClass(n) {
  return Math.max(1, Math.ceil(Math.log10(Math.max(n, 1)) - 1e-9));
}
function derive(fx, caseKey) {
  const entities = caseKey === 'musterland' ? MUSTERLAND_ENTITIES : fx.illustration.entities;
  const partiesOf = new Map();
  if (caseKey === 'musterland') {
    for (const r of fx.records) for (const e of MUSTERLAND_RECORD_PARTIES[r.key] ?? []) {
      if (!partiesOf.has(r.source)) partiesOf.set(r.source, new Set());
      partiesOf.get(r.source).add(e);
    }
    for (const src of fx.sources) for (const row of src.rows) if (MUSTERLAND_GAP_PARTIES[row.key]) {
      if (!partiesOf.has(src.key)) partiesOf.set(src.key, new Set());
      partiesOf.get(src.key).add(MUSTERLAND_GAP_PARTIES[row.key]);
    }
  } else {
    for (const [k, list] of Object.entries(fx.illustration.parties)) partiesOf.set(k, new Set(list));
  }
  const ruleDatings = new Map();
  for (const r of fx.records ?? []) for (const d of r.datings ?? []) if (d.proof.status === 'confirmedByRule') ruleDatings.set(r.source, (ruleDatings.get(r.source) ?? 0) + 1);
  const rows = [];
  const plots = fx.sources.map((src) => {
    const reach = src.rows.filter((r) => r.kind === 'reach');
    const gaps = src.rows.filter((r) => r.kind === 'gap');
    const taken = reach.length ? reach.reduce((a, r) => a + (r.taken ?? 0), 0) : null;
    const counted = reach.length > 0 && reach.every((r) => r.inSource !== null);
    const inSource = counted ? reach.reduce((a, r) => a + r.inSource, 0) : null;
    const whole = gaps.find((g) => g.whole) ?? null;
    let cls;
    let shape;
    if (whole) { shape = whole.state; cls = 2; }
    else if (!reach.length) { shape = 'partsOnly'; cls = 2; }
    else if (counted) { shape = 'counted'; cls = sizeClass(inSource); }
    else { shape = 'notCounted'; cls = sizeClass(taken); }
    const plot = {
      key: src.key, src, title: src.title, holder: src.holder, reach, gaps, partGaps: gaps.filter((g) => !g.whole), whole,
      taken, inSource, counted, share: counted && inSource > 0 ? taken / inSource : null, cls, shape,
      parties: [...(partiesOf.get(src.key) ?? [])], ruleDatings: ruleDatings.get(src.key) ?? 0,
      rows: [...reach, ...gaps.filter((g) => g.whole), ...gaps.filter((g) => !g.whole)],
    };
    for (const row of plot.rows) rows.push({ plot, row, status: row.proof.status, producer: row.proof.producerKind });
    return plot;
  });
  // Composition check of the status count in the legend: every row stands in exactly one status, and the parts sum
  // to the number of rows. A failure stops the page, because the legend would then show numbers that do not add up.
  const byStatus = Object.fromEntries(STATUSES.map((k) => [k, rows.filter((r) => r.status === k).length]));
  const other = rows.filter((r) => !STATUSES.includes(r.status));
  if (other.length || Object.values(byStatus).reduce((a, b) => a + b, 0) !== rows.length) {
    throw new Error(`status count does not decompose the rows (${other.map((r) => r.status).join(', ')})`);
  }
  const tally = new Map();
  for (const r of rows) tally.set(r.producer, (tally.get(r.producer) ?? 0) + 1);
  const dominant = [...tally].sort((a, b) => b[1] - a[1])[0][0];
  const partyCount = new Map();
  for (const p of plots) for (const e of p.parties) partyCount.set(e, (partyCount.get(e) ?? 0) + 1);
  const partyOrder = [...partyCount].sort((a, b) => b[1] - a[1] || entities[a[0]].label.localeCompare(entities[b[0]].label)).map(([k]) => k);
  return { fx, plots, rows, byStatus, dominant, entities, partyOrder };
}

// Which legend keys a row answers to, for the filter and the linked highlighting.
function rowKeys(r) {
  const k = [r.status, r.producer];
  if (r.row.kind === 'reach') {
    if ((r.row.taken ?? 0) > 0) k.push('taken');
    if (r.row.inSource === null) k.push('notCounted');
  } else k.push(r.row.state);
  return k;
}
const plotRows = (p) => model.rows.filter((r) => r.plot === p);
function plotMatches(p) {
  if (state.party && !p.parties.includes(state.party)) return false;
  if (!state.filter) return true;
  return plotRows(p).some((r) => rowKeys(r).includes(state.filter));
}
const rowMatches = (r) => (!state.party || r.plot.parties.includes(state.party)) && (!state.filter || rowKeys(r).includes(state.filter));

// Signs on a 16 unit grid, drawn with one stroke weight. Status signs are plates, producer signs small figures, survey
// signs follow the shared register (wireframe, slot with cross, slot with dash).
const SPARKLE = 'M8 1.8C8.5 5.6 10.4 7.5 14.2 8 10.4 8.5 8.5 10.4 8 14.2 7.5 10.4 5.6 8.5 1.8 8 5.6 7.5 7.5 5.6 8 1.8Z';
const QUERY = 'M11.3 4.4a1.7 1.7 0 1 1 2.4 1.55c-.45.22-.75.55-.75 1.05M12.95 9v.05';
const SIGN = {
  taken: () => [s('rect', { class: 'k-edge', x: 2.25, y: 2.25, width: 11.5, height: 11.5 }), s('rect', { class: 'k-fill', x: 2.25, y: 8.5, width: 11.5, height: 5.25 })],
  notCounted: () => [s('rect', { class: 'k-dotted', x: 2.25, y: 2.25, width: 11.5, height: 11.5 }), s('rect', { class: 'k-fill', x: 2.25, y: 12, width: 11.5, height: 1.75 })],
  notChecked: () => [s('rect', { class: 'k-edge', x: 2.25, y: 2.25, width: 11.5, height: 11.5 }), s('path', { class: 'k-edge', d: 'M2.25 2.25 13.75 13.75M13.75 2.25 2.25 13.75' })],
  noResult: () => [s('path', { class: 'k-line', d: 'M1.75 8.5V13.75H14.25V8.5' }), s('path', { class: 'k-line', d: 'M6 9.25 10 12.75M10 9.25 6 12.75' })],
  absenceStated: () => [s('path', { class: 'k-line', d: 'M1.75 8.5V13.75H14.25V8.5' }), s('path', { class: 'k-line', d: 'M5 11H11' })],
  // Status signs are plates, as in the shared register, with the hatching drawn line by line, so that its direction
  // reads at legend size and no plate looks like the square of the rule program.
  proposal: () => s('rect', { class: 'k-edge', x: 1.25, y: 4.25, width: 13.5, height: 7.5 }),
  confirmed: () => [s('rect', { class: 'k-edge', x: 1.25, y: 4.25, width: 13.5, height: 7.5 }), s('path', { class: 'k-hatch', d: 'M1.25 6.75H14.75M1.25 9.25H14.75' })],
  doubted: () => [s('rect', { class: 'k-edge', x: 0.75, y: 4.25, width: 9.5, height: 7.5 }), s('path', { class: 'k-hatch', d: 'M3.1 4.25V11.75M5.5 4.25V11.75M7.9 4.25V11.75' }), s('path', { class: 'k-query', d: QUERY })],
  rejected: () => [s('rect', { class: 'k-edge k-muted', x: 1.25, y: 4.25, width: 13.5, height: 7.5 }), s('path', { class: 'k-strike', d: 'M1.25 11.75 14.75 4.25' })],
  person: () => s('circle', { class: 'k-line', cx: 8, cy: 8, r: 5.25 }),
  ruleProgram: () => s('rect', { class: 'k-line', x: 3.25, y: 3.25, width: 9.5, height: 9.5 }),
  llmAgent: () => s('path', { class: 'k-ai', d: SPARKLE }),
};
function signSvg(key, label = '') {
  return s('svg', { class: `sign sign-${key}`, viewBox: '0 0 16 16', focusable: 'false', role: label ? 'img' : null, 'aria-label': label || null, 'aria-hidden': label ? null : 'true' }, SIGN[key]());
}
function entityChip(kind) {
  return h('span', { class: `chip chip-${kind}` }, s('svg', { class: 'sign', viewBox: '0 0 16 16', 'aria-hidden': 'true', focusable: 'false' },
    ENTITY_GLYPHS[kind].map((d) => s('path', { d, 'fill-rule': 'evenodd' }))));
}
const kiWord = () => h('span', { class: 'ki-word', text: state.lang === 'de' ? 'KI' : 'AI' });
// The word of a producer; the LLM agent keeps the fixed word KI or AI beside its sparkle.
const producerWord = (key) => (key === 'llmAgent' ? (state.lang === 'de' ? 'KI' : 'AI') : word(key));

// Hatch patterns of the status signatures. Both have the same pitch and stroke, so they differ in direction alone.
function installPatterns() {
  const pat = (id, d) => s('pattern', { id, width: 4, height: 4, patternUnits: 'userSpaceOnUse' }, s('path', { class: 'hatch', d }));
  document.body.prepend(s('svg', { class: 'defs', width: 0, height: 0, 'aria-hidden': 'true', focusable: 'false' },
    s('defs', {}, pat('sig-confirmed', 'M0 2H4'), pat('sig-doubted', 'M2 0V4'))));
}

// Tooltip: opens on keyboard focus at once and on pointer rest after a pause, closes on leave, blur and Escape. It
// repeats what the register states and holds nothing the task needs only there.
let tipTimer = 0;
function showTip(target, content) {
  const tip = document.getElementById('tip');
  tip.replaceChildren(...[content].flat());
  tip.hidden = false;
  const r = target.getBoundingClientRect();
  const tw = tip.offsetWidth;
  const th = tip.offsetHeight;
  const x = Math.min(Math.max(8, r.left + r.width / 2 - tw / 2), document.documentElement.clientWidth - tw - 8);
  const below = r.bottom + 8 + th < window.innerHeight;
  tip.style.left = `${x + window.scrollX}px`;
  tip.style.top = `${(below ? r.bottom + 8 : r.top - th - 8) + window.scrollY}px`;
  target.setAttribute('aria-describedby', 'tip');
}
function hideTip(target) {
  clearTimeout(tipTimer);
  document.getElementById('tip').hidden = true;
  target?.removeAttribute?.('aria-describedby');
}
function tipped(el, content) {
  el.addEventListener('pointerenter', () => { clearTimeout(tipTimer); tipTimer = setTimeout(() => showTip(el, content()), TIP_DELAY); });
  el.addEventListener('pointerleave', () => { if (!el.matches(':focus-visible')) hideTip(el); });
  el.addEventListener('focus', () => { if (el.matches(':focus-visible')) showTip(el, content()); });
  el.addEventListener('blur', () => hideTip(el));
  return el;
}

// Legend and filter, in two aligned rows at 1280 px: survey and size, then status, origin and parties. Pressing an
// entry dims every plot without a matching row; resting on it previews the same.
function legendButton(key, face, tip) {
  const pressed = state.filter === key;
  const b = h('button', { type: 'button', class: 'entry', 'aria-pressed': pressed ? 'true' : 'false', 'data-key': key }, face);
  b.addEventListener('click', () => { state.filter = state.filter === key ? null : key; render(); });
  b.addEventListener('pointerenter', () => preview(key));
  b.addEventListener('pointerleave', () => preview(null));
  return tipped(b, () => tip);
}
function group(name, label, ...entries) {
  return h('div', { class: `legend-group group-${name}`, role: 'group', 'aria-label': label },
    h('span', { class: 'legend-name', 'aria-hidden': 'true', text: label }), entries);
}
function renderLegend() {
  const t = T();
  const focused = document.activeElement?.closest?.('.entry')?.dataset.key;
  const sn = (k) => SIGN_NAMES[k][li()];
  const tipFor = (k, w) => `${cap(w)}, ${sn(k)}. ${definition(k) ?? ''}`.trim();
  // The sign with the weightiest meaning leads its group, because at 360 px the group scrolls sideways (rule 43):
  // a source nobody checked, then a doubted row.
  const survey = group('survey', t.groups.survey,
    legendButton('notChecked', [signSvg('notChecked'), h('span', { text: cap(word('notChecked')) })], tipFor('notChecked', word('notChecked'))),
    legendButton('notCounted', [signSvg('notCounted'), h('span', { text: cap(pageWord('survey.not-counted')) })], t.notCountedTip),
    ['noResult', 'absenceStated'].map((k) => legendButton(k, [signSvg(k), h('span', { text: cap(word(k)) })], tipFor(k, word(k)))),
    legendButton('taken', [signSvg('taken'), h('span', { text: cap(t.takenWord) })], t.takenTip));
  const sizes = [1, 2, 3, 4, 5, 6];
  const size = h('div', { class: 'legend-group group-size', role: 'group', 'aria-label': t.groups.size },
    h('span', { class: 'legend-name', 'aria-hidden': 'true', text: t.groups.size }),
    tipped(h('span', { class: 'scale', tabindex: 0, role: 'img', 'aria-label': `${t.sizeName}: ${sizes.map((k) => fmt(10 ** k)).join(', ')}` },
      sizes.map((k) => h('span', { class: 'scale-step' },
        s('svg', { class: 'scale-sq', width: 6 + k * 2, height: 6 + k * 2, viewBox: `0 0 ${6 + k * 2} ${6 + k * 2}`, 'aria-hidden': 'true' },
          s('rect', { class: 'k-edge', x: 0.5, y: 0.5, width: 5 + k * 2, height: 5 + k * 2 })),
        // Like the bar of a map scale, every other step is labelled.
        k % 2 ? h('span', { text: k === 6 ? (state.lang === 'de' ? '1 Mio.' : '1 m') : fmt(10 ** k) }) : null))), () => t.sizeTip));
  const status = h('div', { class: 'legend-group group-status', role: 'group', 'aria-label': `${t.groups.status}, ${t.statusUnit}` },
    h('span', { class: 'legend-name', 'aria-hidden': 'true', text: t.groups.status }),
    ['doubted', 'proposal', 'confirmed', 'rejected'].map((k) => legendButton(k, [signSvg(k), h('span', { text: cap(word(k)) }), h('span', { class: 'count', text: fmt(model.byStatus[k]) })],
      `${tipFor(k, word(k))} ${t.statusUnit}: ${fmt(model.byStatus[k])}.`)));
  const producers = [model.dominant, ...['person', 'ruleProgram', 'llmAgent'].filter((k) => k !== model.dominant)];
  const origin = group('origin', t.groups.origin, producers.map((k) => {
    const w = producerWord(k);
    const text = k === model.dominant ? t.otherwise(w) : w;
    const face = k === 'llmAgent' ? [signSvg(k), h('span', {}, kiWord(), k === model.dominant ? text.slice(w.length) : '')] : [signSvg(k), h('span', { text: cap(text) })];
    return legendButton(k, face, tipFor(k, word(k)));
  }));
  // The projection carries no parties, so every place that shows them says they are an invented illustration.
  const select = h('select', { class: 'party-select', 'aria-label': `${t.partiesLabel}, ${t.illustration}`, title: cap(t.illustration) },
    h('option', { value: '', text: t.allParties }),
    model.partyOrder.map((k) => h('option', { value: k, text: model.entities[k].label, selected: state.party === k })));
  select.addEventListener('change', () => { state.party = select.value; render(); });
  const parties = h('div', { class: 'legend-group group-parties', role: 'group', 'aria-label': t.groups.parties },
    h('span', { class: 'legend-name', 'aria-hidden': 'true', text: t.groups.parties }), select);
  const legend = document.getElementById('legend');
  legend.setAttribute('aria-label', t.legend);
  legend.replaceChildren(h('div', { class: 'legend-row' }, survey, size), h('div', { class: 'legend-row' }, status, origin, parties));
  const back = focused && legend.querySelector(`[data-key="${CSS.escape(focused)}"]`);
  if (back) back.focus();
}

// Layout. Plot edge in units per size class; districts are packed in shelves, and the scale is the largest that
// keeps the map within a height budget, so that a small case fills the width and a large one stays one screen tall.
const EDGE = (cls) => 16 + 12 * Math.min(cls, 7);
const GAP = 4;
const PAD = 6;
const NAME_H = 17;
// A district packs its plots in shelves, largest first, and is at least as wide as its name.
function packDistrict(plots, z, cap, maxW, nameW, fixed = 0) {
  const items = [...plots].sort((a, b) => b.cls - a.cls || a.title.localeCompare(b.title));
  const edges = items.map((p) => EDGE(p.cls) * z);
  const shelvesFor = (target) => {
    const shelves = [];
    items.forEach((p, i) => {
      const e = edges[i];
      const last = shelves.at(-1);
      if (last && last.w + GAP + e <= target) { last.items.push(i); last.w += GAP + e; last.h = Math.max(last.h, e); } else shelves.push({ items: [i], w: e, h: e });
    });
    return shelves;
  };
  // The narrowest width whose shelves fit under the tallest plot of the map, so that small plots stack beside a
  // large one and every district of a row stands on the same height.
  const heightOf = (sh) => sh.reduce((a, x) => a + x.h + GAP, -GAP);
  let target = fixed || Math.max(...edges);
  let shelves = shelvesFor(target);
  while (!fixed && heightOf(shelves) > cap + 0.5 && target < maxW) { target += 4; shelves = shelvesFor(target); }
  const pos = [];
  let y = 0;
  for (const sh of shelves) {
    let x = 0;
    for (const i of sh.items) { pos.push({ p: items[i], x, y: y + sh.h - edges[i], e: edges[i] }); x += edges[i] + GAP; }
    y += sh.h + GAP;
  }
  return { pos, shelves, w: Math.max(nameW, Math.max(...shelves.map((sh) => sh.w)) + 2 * PAD), h: y - GAP + 2 * PAD + NAME_H };
}
const HOLDER_RANK = { node: 0, several: 1, none: 2 };
const DGAP = 6;
function layout(width, z) {
  const holders = model.fx.holders.filter((hd) => model.plots.some((p) => p.holder === hd.key));
  const cap = Math.max(...model.plots.map((p) => EDGE(p.cls) * z));
  const pack = (holder, fixed = 0) => packDistrict(model.plots.filter((p) => p.holder === holder.key), z, cap, width - 2 * PAD, holderName(holder).length * 8 + 2 * PAD, fixed);
  const districts = holders.map((holder) => ({ holder, ...pack(holder) }));
  // Districts of similar height share a row, so that rows waste little floor; the two holder groups close the map.
  districts.sort((a, b) => HOLDER_RANK[a.holder.kind] - HOLDER_RANK[b.holder.kind] || b.h - a.h || b.pos.length - a.pos.length || a.holder.label.localeCompare(b.holder.label));
  const rows = [];
  for (const d of districts) {
    const last = rows.at(-1);
    if (last && last.w + DGAP + d.w <= width) { last.items.push(d); last.w += DGAP + d.w; } else rows.push({ items: [d], w: d.w });
  }
  let y = 0;
  for (const r of rows) {
    // A row stretches its districts to the full width, in proportion to their width, so that the map keeps one
    // right edge. A stretched district packs its plots again into the wider strip, which can only lower it.
    const inner = r.w - DGAP * (r.items.length - 1);
    const free = width - r.w;
    let x = 0;
    for (const d of r.items) {
      const w = d.w + free * (d.w / inner);
      Object.assign(d, pack(d.holder, w - 2 * PAD), { w, x });
      x += w + DGAP;
    }
    r.h = Math.max(...r.items.map((d) => d.h));
    for (const d of r.items) {
      d.y = y; d.h = r.h;
      // The spare width spreads over the gaps of each shelf, at most one small plot per gap, so that the parcels of
      // a stretched district stand apart evenly instead of leaving an empty floor at its right.
      let k = 0;
      for (const sh of d.shelves) {
        const n = sh.items.length;
        const spare = d.w - 2 * PAD - sh.w;
        const step = n > 1 ? Math.min(spare / (n - 1), EDGE(1) * z) : 0;
        for (let j = 0; j < n; j += 1) d.pos[k + j].dx = step * j;
        k += n;
      }
    }
    y += r.h + DGAP;
  }
  return { districts, height: y - DGAP, fits: districts.every((d) => d.w <= width + 0.5) };
}
function chooseLayout(width) {
  const budget = Math.max(380, Math.min(window.innerHeight - 170, 720));
  let best = null;
  for (let z = 4.5; z >= 0.6; z -= 0.05) {
    const l = layout(width, z);
    if (!l.fits) continue;
    best = { ...l, z };
    if (l.height <= budget) break;
  }
  return best ?? { ...layout(width, 0.6), z: 0.6 };
}

// Numbering follows the map, district by district and within a district from the largest plot, as a cadastral
// survey numbers its parcels; the register uses the same numbers.
function numberPlots(districts) {
  let n = 0;
  for (const d of districts) for (const { p } of d.pos) { n += 1; p.no = n; }
}
const holderName = (hd) => T().holders[hd.kind] ?? hd.label;

function renderMap() {
  const svg = document.getElementById('map');
  const width = Math.max(280, Math.floor(svg.parentElement.clientWidth));
  const L = chooseLayout(width);
  numberPlots(L.districts);
  // Parcel numbers stand on the map while it holds few plots and has room; on a crowded or narrow map the tooltip and
  // the register carry them, so that the numbers do not outweigh the signs.
  const numbered = model.plots.length <= 60 && width >= 500;
  const g = s('g');
  for (const d of L.districts) {
    const dg = s('g', { class: `district district-${d.holder.kind}` });
    if (d.holder.kind !== 'none') dg.append(s('rect', { class: 'district-ground', x: d.x, y: d.y, width: d.w, height: d.h }));
    dg.append(s('text', { class: 'district-name', x: d.x + PAD, y: d.y + 14, text: holderName(d.holder).toLocaleUpperCase(T().locale) }));
    for (const it of d.pos) dg.append(drawPlot(it.p, d.x + PAD + it.x + (it.dx ?? 0), d.y + PAD + NAME_H + it.y, it.e, numbered));
    g.append(dg);
  }
  svg.setAttribute('viewBox', `0 0 ${width} ${Math.ceil(L.height)}`);
  svg.setAttribute('width', width);
  svg.setAttribute('height', Math.ceil(L.height));
  svg.setAttribute('aria-label', T().map);
  svg.replaceChildren(g);
}

// A plot. Its parcel ground carries the signature of the whole-source row (the reach, or a gap for the whole
// source); each gap for a part stands as a small sign in the upper right, on its own tile with its own signature.
function drawPlot(p, x, y, e, numbered) {
  const main = p.reach[0] ?? p.whole;
  const mainStatus = main ? main.proof.status : 'proposal';
  const deviating = (main && main.proof.producerKind !== model.dominant) ? main.proof.producerKind : null;
  const g = s('g', {
    class: `plot shape-${p.shape}${plotMatches(p) ? '' : ' is-dimmed'}${state.selected === p.key ? ' is-selected' : ''}${mainStatus === 'rejected' ? ' is-rejected' : ''}`,
    tabindex: 0, role: 'button', 'data-source': p.key, 'aria-pressed': state.selected === p.key ? 'true' : 'false',
    'aria-label': plotSummary(p),
  });
  // Ground, then the share taken, then the signature over both, so that a hatching stays legible on a full plot.
  g.append(s('rect', { class: 'plot-ground', x, y, width: e, height: e }));
  if (p.shape === 'counted' && p.taken > 0) {
    const bh = Math.max(2, e * p.share);
    g.append(s('rect', { class: 'plot-fill', x, y: y + e - bh, width: e, height: bh }));
  } else if (p.shape === 'notCounted' && p.taken > 0) {
    g.append(s('rect', { class: 'plot-fill', x, y: y + e - 3, width: e, height: 3 }));
  }
  if (mainStatus === 'confirmed' || mainStatus === 'doubted') g.append(s('rect', { class: `plot-sig sig-${mainStatus}`, x, y, width: e, height: e }));
  const edgeClass = p.shape === 'notCounted' ? 'plot-edge is-open' : p.shape === 'notChecked' ? 'plot-edge is-wire' : 'plot-edge';
  g.append(s('rect', { class: edgeClass, x: x + 0.5, y: y + 0.5, width: e - 1, height: e - 1 }));
  if (p.shape === 'notChecked') g.append(s('path', { class: 'plot-wire', d: `M${x} ${y}L${x + e} ${y + e}M${x + e} ${y}L${x} ${y + e}` }));
  if (p.shape === 'noResult' || p.shape === 'absenceStated') {
    const k = Math.min(e * 0.55, 30);
    g.append(s('g', { class: 'plot-sign', transform: `translate(${x + e / 2 - k / 2} ${y + e / 2 - k / 2}) scale(${k / 16})` }, SIGN[p.shape]()));
  }
  if (mainStatus === 'rejected') g.append(s('path', { class: 'plot-strike', d: `M${x} ${y + e}L${x + e} ${y}` }));
  // Head line of the plot: number, the question mark of a doubted row, the sign of a deviating producer.
  let hx = x + 3;
  if (numbered && e >= 20) {
    const t = s('text', { class: 'plot-no', x: hx, y: y + 11, text: String(p.no) });
    g.append(t);
    hx += 6 * String(p.no).length + 3;
  }
  if (mainStatus === 'doubted') { g.append(queryMark(hx, y + 2)); hx += 12; }
  if (deviating) { g.append(s('g', { class: 'plot-producer', transform: `translate(${hx - 1} ${y + 2}) scale(0.62)` }, SIGN[deviating]())); hx += 11; }
  // Signs of the gaps for parts, from the upper right leftwards and then down. Each stands on its own tile, freed
  // from the ground of the plot, with the signature of its own row.
  const n = p.partGaps.length;
  // The largest tile, up to 16 px, at which all signs fit inside the plot; on the smallest plots they shrink.
  let tile = 16;
  const fits = (k) => Math.ceil(n / Math.max(1, Math.floor((e - 2) / (k + 2)))) * (k + 2) <= e - 2;
  while (tile > 6 && !fits(tile)) tile -= 1;
  const perRow = Math.max(1, Math.floor((e - 2) / (tile + 2)));
  p.partGaps.forEach((r, i) => {
    const col = i % perRow;
    const row = Math.floor(i / perRow);
    const tx = x + e - 2 - (col + 1) * (tile + 2) + 2;
    const ty = y + 2 + row * (tile + 2);
    const st = r.proof.status;
    const tg = s('g', { class: `gap-tile${st === 'rejected' ? ' is-rejected' : ''}` });
    tg.append(s('rect', { class: 'gap-free', x: tx - 1, y: ty - 1, width: tile + 2, height: tile + 2 }));
    if (st === 'confirmed' || st === 'doubted') tg.append(s('rect', { class: `gap-ground sig-${st}`, x: tx, y: ty, width: tile, height: tile }));
    tg.append(s('g', { class: 'gap-sign', transform: `translate(${tx} ${ty}) scale(${tile / 16})` }, SIGN[r.state]()));
    if (st === 'rejected') tg.append(s('path', { class: 'plot-strike', d: `M${tx} ${ty + tile}L${tx + tile} ${ty}` }));
    if (st === 'doubted') tg.append(queryMark(tx - 8, ty + 1));
    g.append(tg);
  });
  // A plot large enough carries its title, so that the large plots are named on the map itself. On a filled plot
  // the title is set in the ground colour on the fill; on a hatched or crossed one it stands on a freed band.
  if (e >= 100) {
    const textBottom = y + 62;
    const fillTop = p.shape === 'counted' && p.taken > 0 ? y + e - Math.max(2, e * p.share) : y + e;
    const onFill = fillTop < textBottom;
    const freed = !onFill && (mainStatus === 'confirmed' || mainStatus === 'doubted' || p.shape === 'notChecked');
    g.append(s('foreignObject', { x: x + 4, y: y + 17, width: e - 8, height: 48 },
      h('div', { class: `plot-title${onFill ? ' on-fill' : ''}${freed ? ' is-freed' : ''}` }, h('span', { text: p.title }))));
  }
  g.addEventListener('pointerenter', () => hot(p.key));
  g.addEventListener('pointerleave', () => hot(null));
  g.addEventListener('click', () => select(p.key));
  g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); select(p.key); } });
  return tipped(g, () => plotTip(p));
}
// The question mark of a doubted row, drawn as a path with a freed outline so that it reads on any hatching.
function queryMark(x, y) {
  const d = 'M1 2.6a2.1 2.1 0 1 1 3 1.9c-.55.27-.9.7-.9 1.3M4.1 8.6v.05';
  return s('g', { class: 'query', transform: `translate(${x} ${y}) scale(1.5)` }, s('path', { class: 'query-free', d }), s('path', { class: 'query-ink', d }));
}
function reachText(p) {
  const t = T();
  if (!p.reach.length) return null;
  if (!p.counted) return `${fmt(p.taken)} ${t.taken}, ${t.unknownSize}`;
  return `${fmt(p.taken)} ${t.of} ${fmt(p.inSource)} ${t.taken} (${fmtShare(p.share)})`;
}
function plotSummary(p) {
  const parts = [`${p.no ?? ''} ${p.title}`.trim(), reachText(p)];
  for (const r of p.gaps) parts.push(`${partLabel(r)}: ${word(r.state)}`);
  const statuses = [...new Set(p.rows.map((r) => r.proof.status))].map(word);
  parts.push(statuses.join(', '));
  return parts.filter(Boolean).join('. ');
}
// Part labels of the Musterland fixture per language, as the design book shows them; other labels stay as recorded.
const PART_LABELS = {
  'records after md0900, which the database did not serve': ['Nachweise nach md0900, die die Datenbank nicht ausgab', 'Records after md0900, which the database did not serve'],
  '2/2, 2/2. Lebenslauf, selbstverfasst, 1878?, Fotokopie': ['2/2. Lebenslauf, selbstverfasst, 1878?, Fotokopie', '2/2. CV, written by herself, 1878?, photocopy'],
  'NL 12, Nachlass Anna Beispiel': ['NL 12, Nachlass Anna Beispiel', 'NL 12, papers of Anna Beispiel'],
  'Form einer Repräsentation': ['Form einer Repräsentation', 'Form of a representation'],
  letter: ['Brief', 'Letter'], 'newspaper clipping': ['Zeitungsausschnitt', 'Newspaper clipping'], 'register of persons': ['Personenregister', 'Register of persons'],
};
const partLabel = (r) => (r.whole ? T().whole : PART_LABELS[r.part?.label]?.[li()] ?? r.part?.label ?? '');
function plotTip(p) {
  const out = [h('strong', { text: `${p.no}  ${p.title}` })];
  const rt = reachText(p);
  if (rt) out.push(h('span', { text: rt }));
  for (const r of p.gaps) out.push(h('span', { text: `${cap(partLabel(r))}: ${word(r.state)}, ${word(r.proof.status)}` }));
  const decided = p.rows.filter((r) => r.proof.decision);
  for (const r of decided) out.push(h('span', { text: `${cap(word(r.proof.status))}: ${T().decidedBy(r.proof.decision.by, fmtDate(r.proof.decision.on))}` }));
  return out;
}

// Register. One group per district, its name as group row; one line per row of the survey, the number and the
// source on its first line. A row names its origin only where it differs from the origin most rows share.
function renderRegister() {
  const t = T();
  const table = document.getElementById('register');
  const wrapEl = document.getElementById('register-wrap');
  wrapEl.setAttribute('aria-label', t.register);
  const head = h('thead', {}, h('tr', {},
    h('th', { scope: 'col', class: 'num', text: t.colNo }), h('th', { scope: 'col', text: t.colSource }), h('th', { scope: 'col', text: t.colSurvey }),
    h('th', { scope: 'col', class: 'num', text: t.colTaken }), h('th', { scope: 'col', class: 'num', text: t.colInSource }),
    // The value most lines share stands once in the column head, and a line names its own only where it differs.
    h('th', { scope: 'col', class: 'num', text: t.colShare }),
    h('th', { scope: 'col' }, t.colStatus, h('span', { class: 'quiet head-note', text: `, ${t.otherwiseHead} ${word('proposal')}` })),
    h('th', { scope: 'col' }, t.colOrigin, h('span', { class: 'quiet head-note' }, `, ${t.otherwiseHead} `,
      model.dominant === 'llmAgent' ? [signSvg('llmAgent'), kiWord()] : word(model.dominant))),
    h('th', { scope: 'col' }, t.colParties, h('span', { class: 'quiet head-note', text: `, ${t.illustration}` }))));
  const bodies = [];
  const byDistrict = new Map();
  for (const p of [...model.plots].sort((a, b) => a.no - b.no)) {
    if (!byDistrict.has(p.holder)) byDistrict.set(p.holder, []);
    byDistrict.get(p.holder).push(p);
  }
  for (const [hk, plots] of byDistrict) {
    const holder = model.fx.holders.find((x) => x.key === hk);
    const trs = [h('tr', { class: 'district-row' }, h('th', { scope: 'rowgroup', colspan: 9, text: holderName(holder) }))];
    for (const p of plots) {
      p.rows.forEach((row, i) => {
        const r = model.rows.find((x) => x.row === row);
        const first = i === 0;
        const surveyKey = row.kind === 'reach' ? (row.inSource === null ? 'notCounted' : 'taken') : row.state;
        // One word per state on every view (rule 8): a counted row is "übernommen" like its legend entry, and the
        // share column says how much.
        const surveyWord = row.kind === 'reach' ? (row.inSource === null ? pageWord('survey.not-counted') : t.takenWord) : word(row.state);
        const share = row.kind === 'reach' && row.inSource ? fmtShare(row.taken / row.inSource) : '';
        const decision = row.proof.decision;
        const status = row.proof.status === 'proposal' ? ''
          : h('span', { class: 'signed' }, signSvg(row.proof.status), h('span', { text: cap(word(row.proof.status)) }),
            decision ? h('span', { class: 'quiet', text: decision.by }) : null);
        const pk = row.proof.producerKind;
        const origin = pk === model.dominant ? '' : h('span', { class: 'signed' }, signSvg(pk), pk === 'llmAgent' ? kiWord() : h('span', { text: word(pk) }));
        const sourceCell = first
          ? h('td', { class: 'source' }, h('button', { type: 'button', class: 'source-link', 'data-source': p.key, text: p.title, onclick: () => select(p.key) }),
            row.whole ? null : h('span', { class: 'part', text: ` ${partLabel(row)}` }),
            p.ruleDatings ? h('span', { class: 'quiet', text: ` ${t.ruleDatings(p.ruleDatings)}` }) : null)
          : h('td', { class: 'source part', text: partLabel(row) });
        trs.push(h('tr', {
          class: `${first ? 'first' : 'cont'}${rowMatches(r) ? '' : ' is-dimmed'}${state.selected === p.key ? ' is-selected' : ''}`,
          'data-source': p.key, onpointerenter: () => hot(p.key), onpointerleave: () => hot(null),
        },
        h('td', { class: 'num no', text: first ? String(p.no) : '' }),
        sourceCell,
        h('td', {}, h('span', { class: 'signed' }, signSvg(surveyKey), h('span', { text: cap(surveyWord) }))),
        h('td', { class: 'num', text: row.taken === null ? '' : fmt(row.taken) }),
        h('td', { class: 'num', text: row.inSource === null ? '' : fmt(row.inSource) }),
        h('td', { class: 'num', text: share }),
        h('td', {}, status),
        h('td', {}, origin),
        h('td', {}, first && p.parties.length ? h('div', { class: 'parties' }, p.parties.map((e) => h('span', { class: 'party' }, entityChip(model.entities[e].kind), h('span', { text: model.entities[e].label })))) : null)));
      });
    }
    bodies.push(h('tbody', {}, trs));
  }
  table.replaceChildren(head, ...bodies);
}

// Linked highlighting. Resting on a plot or a register line marks the source in both; resting on a legend entry
// previews its filter on the map.
function hot(key) {
  state.hot = key;
  for (const el of document.querySelectorAll('[data-source]')) el.classList.toggle('is-hot', key !== null && el.dataset.source === key);
}
function preview(key) {
  const map = document.getElementById('map');
  map.classList.toggle('is-previewing', key !== null);
  for (const g of map.querySelectorAll('.plot')) {
    const p = model.plots.find((x) => x.key === g.dataset.source);
    g.classList.toggle('is-preview', key !== null && plotRows(p).some((r) => rowKeys(r).includes(key)));
  }
}
function select(key) {
  state.selected = state.selected === key ? null : key;
  render();
  const focus = document.querySelector(`#map .plot[data-source="${CSS.escape(key)}"]`);
  if (focus) focus.focus({ preventScroll: true });
  if (state.selected) {
    const line = document.querySelector(`#register tr.first[data-source="${CSS.escape(key)}"]`);
    const wrapEl = document.getElementById('register-wrap');
    if (line) wrapEl.scrollTop = line.offsetTop - wrapEl.querySelector('thead').offsetHeight - 8;
  }
}

function renderStatic() {
  const t = T();
  document.documentElement.lang = state.lang;
  document.title = t.title;
  document.getElementById('title').textContent = t.title;
  const c = model.fx.case;
  document.getElementById('case-name').textContent = `${t.cases[state.caseKey]}, ${t.invented}`;
  document.getElementById('caption').textContent = t.caption;
  const lang = document.getElementById('toggle-lang');
  lang.textContent = t.otherLanguage;
  lang.lang = t.otherLang;
  const cs = document.getElementById('case-switch');
  cs.setAttribute('aria-label', t.caseGroup);
  cs.replaceChildren(...Object.keys(CASES).map((k) => h('button', {
    type: 'button', class: 'toggle', 'aria-pressed': state.caseKey === k ? 'true' : 'false', text: t.cases[k],
    onclick: () => { if (state.caseKey !== k) loadCase(k); },
  })));
  void c;
}
function render() {
  renderStatic();
  renderLegend();
  renderMap();
  renderRegister();
  writeHash();
}

function writeHash() {
  const q = new URLSearchParams({ case: state.caseKey, lang: state.lang });
  if (state.filter) q.set('filter', state.filter);
  history.replaceState(null, '', `#${q}`);
}
function readHash() {
  const q = new URLSearchParams(location.hash.slice(1));
  if (CASES[q.get('case')]) state.caseKey = q.get('case');
  if (TEXT[q.get('lang')]) state.lang = q.get('lang');
  if (q.get('filter')) state.filter = q.get('filter');
}

async function loadCase(key) {
  const res = await fetch(CASES[key]);
  if (!res.ok) throw new Error(`${CASES[key]}: ${res.status}`);
  const fx = await res.json();
  state.caseKey = key;
  state.selected = null;
  state.party = '';
  model = derive(fx, key);
  render();
}

async function main() {
  readHash();
  installPatterns();
  try {
    const res = await fetch(LABELS);
    if (!res.ok) throw new Error(`${LABELS}: ${res.status}`);
    labels = await res.json();
    await loadCase(state.caseKey);
  } catch (err) {
    const el = document.getElementById('load-error');
    // Opened from disk the browser refuses the fetch, which needs another advice than a missing file on a server.
    el.textContent = `${location.protocol === 'file:' ? T().fileError : T().loadError} (${err.message})`;
    el.hidden = false;
    return;
  }
  document.getElementById('toggle-lang').addEventListener('click', () => { state.lang = T().otherLang; render(); });
  document.addEventListener('keydown', (ev) => {
    if (ev.key !== 'Escape') return;
    hideTip(document.activeElement);
    if (state.filter || state.selected || state.party) { state.filter = null; state.selected = null; state.party = ''; render(); }
  });
  let rt = 0;
  window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(renderMap, 120); });
}
main();
