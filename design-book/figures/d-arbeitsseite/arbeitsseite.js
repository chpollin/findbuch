'use strict';
// Figure variant D of the design book, a work page in a fixed reading order: a sentence with the work bar, the work
// list sorted by status, the matrix of not-knowing and the parties. It reads a viewer projection
// (findbuch-viewer/0.1) and computes no status, relation or holder; it only counts and sorts what the projection
// states. Role words come from design/labels.json, page words from the dictionary below.
//
// Review state is drawn as pencil and ink: content no person has decided stands in graphite, content a person
// decided stands in ink. This is two-valued and never a confidence scale. Doubted is the only filled black mark.

const ROOT = '../../../';
const CASES = { musterland: ROOT + 'viewer/public/cases/musterland.json', stress: 'stress.json' };
const LABELS_URL = ROOT + 'design/labels.json';
const CONTRACT = 'findbuch-viewer/0.1';

// Order of the bar and of the list. The first two are open: a proposal awaits a decision, and a doubted part was
// questioned without settling the question.
const STATUS_ORDER = ['doubted', 'proposal', 'confirmed', 'confirmedByRule', 'rejected'];
const OPEN = new Set(['doubted', 'proposal']);
const STATUS_ROLE = {
  doubted: 'status.doubted', proposal: 'status.proposal', confirmed: 'status.confirmed',
  confirmedByRule: 'status.confirmed-by-rule', rejected: 'status.rejected',
};
// The three survey states come before the one material state, stated absence, which the source itself asserts.
const NK_SURVEY = ['notCounted', 'notChecked', 'noResult'];
const NK_SOURCE = ['absenceStated'];
const NK_ROLE = {
  notCounted: ['pageRoles', 'survey.not-counted'], notChecked: ['roles', 'survey.not-checked'],
  noResult: ['roles', 'survey.no-result'], absenceStated: ['roles', 'survey.absence-stated'],
};
const PRODUCER_ROLE = { llmAgent: 'provenance.ai-generated', ruleProgram: 'producer.rule', person: 'producer.person' };

const WORDS = {
  de: {
    title: 'Erfassungsstand der Erhebung', caseMusterland: 'Musterland', caseStress: 'Belastungsprobe',
    otherLanguage: 'English', caseLabel: 'Fall', display: 'Darstellung', work: 'Arbeitsleiste', barLabel: 'Arbeitsleiste, Legende und Filter',
    listLabel: 'Arbeitsliste', nkHeading: 'Nichtwissen je Quelle', partiesHeading: 'Beteiligte',
    // Open mixes two things, parts nobody has judged and parts a person doubts; the sentence names both.
    lead: (open, total, unreviewed, doubted) => `${open} von ${total} Quellenteilen offen: ${[unreviewed && `${unreviewed} ungeprüft`, doubted && `${doubted} bezweifelt`].filter(Boolean).join(', ')}`,
    pencilSample: 'Bleistift: ungeprüfter Vorschlag', inkSample: 'Tinte: von einer Person beurteilt',
    unsettled: 'klärt sich noch', taken: 'übernommen', extentNotCounted: 'Umfang nicht gezählt', extentShort: 'Umfang ungezählt',
    ourSurvey: 'unsere Erhebung', narrowKey: (unit) => `Quelle / Erzeuger, Vollständigkeit in ${unit} / Urteil`,
    invented: 'erfundene Daten', by: 'von',
    searchFor: (q) => `unsere Suche nach ${q}:`, ourSearch: 'unsere Suche:', sourceSays: 'laut Quelle', absent: 'fehlt',
    restHolders: (n) => `${n} weitere Verwahrer`,
    openCount: (n) => `${n} offen`,
    leadEmpty: 'Die Erhebung hat noch keine Quelle erfasst. Sobald ein Fall Quellen enthält, stehen sie hier.',
    colSource: 'Quelle und Teil', colHolder: 'Verwahrer', allHolders: 'alle Verwahrer',
    colDecided: 'Urteil', colProducer: 'erzeugt von', colComplete: (unit) => `Vollständigkeit in ${unit}`, nkSource: 'Quelle',
    ki: 'KI', whole: 'ganze Quelle', of: 'von', million: '1 Mio.',
    queryMissing: 'Suchwort fehlt in den Daten', withheld: 'zurückgehalten',
    parties: 'Die Daten nennen noch nicht, welche Personen, Körperschaften und Orte in den Quellen vorkommen.',
    loadError: 'Der Fall ließ sich nicht laden.', contractError: 'Dieser Fall folgt einem anderen Datenvertrag und wird nicht gezeigt.',
    nkEmpty: 'Zu keiner Quelle ist ein Nichtwissen vermerkt.', several: 'mehrere Verwahrer', none: 'ohne Verwahrer',
    breakTip: 'Den Umfang der Quelle hat niemand gezählt.', axisTip: 'Punkt: übernommene Einträge, Wand: Umfang der Quelle, in Zehnerstufen',
    sr: { doubted: 'bezweifelt', lit: 'hervorgehoben' },
  },
  en: {
    title: 'State of the survey', caseMusterland: 'Musterland', caseStress: 'Stress set',
    otherLanguage: 'Deutsch', caseLabel: 'Case', display: 'Display', work: 'Work bar', barLabel: 'Work bar, legend and filter',
    listLabel: 'Work list', nkHeading: 'Not-knowing per source', partiesHeading: 'Parties',
    lead: (open, total, unreviewed, doubted) => `${open} of ${total} source parts open: ${[unreviewed && `${unreviewed} unreviewed`, doubted && `${doubted} doubted`].filter(Boolean).join(', ')}`,
    pencilSample: 'Pencil: unreviewed proposal', inkSample: 'Ink: judged by a person',
    unsettled: 'unresolved', taken: 'taken', extentNotCounted: 'extent not counted', extentShort: 'extent uncounted',
    ourSurvey: 'our survey', narrowKey: (unit) => `Source / producer, completeness in ${unit} / judgement`,
    invented: 'invented data', by: 'by',
    searchFor: (q) => `our search for ${q}:`, ourSearch: 'our search:', sourceSays: 'per the source', absent: 'absent',
    restHolders: (n) => `${n} more holders`,
    openCount: (n) => `${n} open`,
    leadEmpty: 'The survey has not recorded a source yet. Once a case holds sources, they stand here.',
    colSource: 'Source and part', colHolder: 'Holder', allHolders: 'all holders',
    colDecided: 'judgement', colProducer: 'produced by', colComplete: (unit) => `Completeness in ${unit}`, nkSource: 'Source',
    ki: 'AI', whole: 'whole source', of: 'of', million: '1 M',
    queryMissing: 'search term missing from the data', withheld: 'withheld',
    parties: 'The data do not yet name the persons, corporate bodies and places that occur in the sources.',
    loadError: 'The case could not be loaded.', contractError: 'This case follows another data contract and is not shown.',
    nkEmpty: 'No source carries a kind of not-knowing.', several: 'several holders', none: 'no holder',
    breakTip: 'Nobody counted the extent of the source.', axisTip: 'Dot: entries taken, wall: extent of the source, in steps of ten',
    sr: { doubted: 'doubted', lit: 'highlighted' },
  },
};

// Part labels and units of the Musterland fixture per language, as the design book shows them. This is a
// fixture-bound shortcut; the upgrade path is a label per language in the projection itself.
const PART_WORDS = {
  'records after md0900, which the database did not serve': ['Nachweise nach md0900', 'Records after md0900'],
  '2/2, 2/2. Lebenslauf, selbstverfasst, 1878?, Fotokopie': ['2/2. Lebenslauf, selbstverfasst, 1878?', '2/2. CV, written by herself, 1878?'],
  'NL 12, Nachlass Anna Beispiel': ['NL 12, Nachlass Anna Beispiel', 'NL 12, papers of Anna Beispiel'],
  'Form einer Repräsentation': ['Form einer Repräsentation', 'Form of a representation'],
  letter: ['Brief', 'Letter'], 'newspaper clipping': ['Zeitungsausschnitt', 'Newspaper clipping'],
  'register of persons': ['Personenregister', 'Register of persons'],
};
const UNIT_WORDS = { 'decorative units': ['Schmuckelemente', 'decorative units'], Nachweise: ['Nachweisen', 'records'] };
const UNIT_ROW = { 'decorative units': ['Schmuckelemente', 'decorative units'], Nachweise: ['Nachweise', 'records'] };

const SVG = 'http://www.w3.org/2000/svg';
const SPARKLE = 'M8 1.8C8.5 5.6 10.4 7.5 14.2 8 10.4 8.5 8.5 10.4 8 14.2 7.5 10.4 5.6 8.5 1.8 8 5.6 7.5 7.5 5.6 8 1.8Z';

const state = { caseKey: 'musterland', lang: 'de', status: null, holder: null, nk: null };
let labels = null;
let data = null;
const NARROW = matchMedia('(max-width: 40rem)');
let parts = [];
let partsByK = new Map();
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

const $ = (id) => document.getElementById(id);
const w = () => WORDS[state.lang];
const li = () => (state.lang === 'de' ? 0 : 1);

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else node.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children) if (c !== null && c !== undefined) node.append(c);
  return node;
}
function svg(tag, attrs = {}, ...children) {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  for (const c of children) node.append(c);
  return node;
}

function role(key) {
  return labels.roles[key] || labels.pageRoles[key];
}
function roleWord(key) {
  return role(key).word[state.lang];
}
// A tooltip gives the model's definition where labels.json allows one, else the name of the sign.
function roleTip(key) {
  const r = role(key);
  // The sign names in labels.json describe the landscape of the viewer, not this page, so they never stand in.
  return (r.tip && r.tip[state.lang]) || null;
}
function nkWord(kind) {
  const [group, key] = NK_ROLE[kind];
  return labels[group][key].word[state.lang];
}
// The page shows one wording for not-knowing: the source's own absence reads "fehlt" under the head "laut Quelle";
// its model word stays the altLabel in labels.json.
function nkWordShown(kind) {
  return kind === 'absenceStated' ? w().absent : nkWord(kind);
}
function nkTip(kind) {
  const [group, key] = NK_ROLE[kind];
  const r = labels[group][key];
  return (r.tip && r.tip[state.lang]) || r.sign[state.lang];
}

function partLabel(row) {
  if (row.whole || !row.part) return w().whole;
  const label = row.part.label;
  if (label === null) return w().withheld;
  return PART_WORDS[label] ? PART_WORDS[label][li()] : label;
}
function sourceTitle(source) {
  return source.title === null ? w().withheld : source.title;
}
function holderLabel(key) {
  if (key === '_several') return w().several;
  if (key === '_none') return w().none;
  const h = data.holders.find((x) => x.key === key);
  return h ? h.label : key;
}
// Numbers in groups of three with a narrow no-break space, in both languages.
function num(n) {
  return new Intl.NumberFormat(state.lang === 'de' ? 'de-DE' : 'en-GB').format(n).replace(/[.,](?=\d{3}\b)/g, ' ');
}
function quote(text) {
  return state.lang === 'de' ? `„${text}“` : `“${text}”`;
}

// Position on the shared completeness axis, in percent of its width: decade steps from 1 to one million. Zero, which
// a logarithm cannot place, has its own labelled place at the left end, apart from 1.
const AXIS_DECADES = 6;
const AXIS_ONE = 10;
function axisX(n) {
  if (n <= 0) return 1.5;
  return AXIS_ONE + ((94 - AXIS_ONE) * Math.min(Math.log10(n), AXIS_DECADES)) / AXIS_DECADES;
}

function statusCell(status, k) {
  const cell = el('span', { class: `cell s-${status}`, 'aria-hidden': 'true' });
  if (k) {
    // A bar cell is a target of its own: one tab stop for all cells, arrow keys move between them.
    const p = partsByK.get(k);
    cell.dataset.k = k;
    cell.removeAttribute('aria-hidden');
    cell.setAttribute('role', 'button');
    cell.setAttribute('tabindex', '-1');
    cell.setAttribute('aria-label', `${partTitle(p)}, ${roleWord(STATUS_ROLE[status])}`);
  }
  return cell;
}
function partTitle(p) {
  return p.row.whole || !p.row.part ? sourceTitle(p.source) : `${sourceTitle(p.source)}: ${partLabel(p.row)}`;
}

function producerSign(kind) {
  const box = svg('svg', { viewBox: '0 0 16 16', class: `sign p-${kind}`, 'aria-hidden': 'true', focusable: 'false' });
  if (kind === 'llmAgent') box.append(svg('path', { d: SPARKLE }));
  else if (kind === 'ruleProgram') box.append(svg('rect', { x: 3, y: 3, width: 10, height: 10 }));
  else box.append(svg('circle', { cx: 8, cy: 8, r: 5 }));
  return box;
}
function producerWord(kind) {
  return kind === 'llmAgent' ? w().ki : roleWord(PRODUCER_ROLE[kind]);
}

function breakMark() {
  return svg('path', { class: 'break', d: 'M0 2L4 6.5L0 10L4 14' });
}

// Completeness: a dot at the entries taken and a back wall at the size of the source, both on the shared axis. Unknown
// size has no wall and ends in a break line after the dot.
function completeness(row) {
  const fig = svg('svg', { class: 'axis-row', 'aria-hidden': 'true', focusable: 'false' });
  const x = axisX(row.taken);
  if (row.inSource !== null) {
    const wx = axisX(row.inSource);
    fig.append(svg('line', { class: 'wall', x1: `${wx}%`, x2: `${wx}%`, y1: 1, y2: 15 }));
  } else {
    const brk = svg('svg', { x: `${x}%`, y: 0, width: 12, height: 16, overflow: 'visible' });
    const g = svg('g', { transform: 'translate(6 0)' });
    g.append(breakMark());
    brk.append(g);
    fig.append(brk);
  }
  fig.append(svg('circle', { class: 'dot', cx: `${x}%`, cy: 8, r: 3.5 }));
  return fig;
}

function countText(row) {
  const unit = row.unit && data.case.countUnit && row.unit.label !== data.case.countUnit.label
    ? ` ${(UNIT_ROW[row.unit.label] || [row.unit.label, row.unit.label])[li()]}` : '';
  if (row.inSource === null) return `${num(row.taken)} ${w().taken}${unit}, ${w().extentNotCounted}`;
  return `${num(row.taken)} ${w().of} ${num(row.inSource)}${unit}`;
}

// The genre of a kind of not-knowing, used in the list and the matrix alike: a break line where nobody knows the
// size, nothing drawn where nobody looked, the search term with its result, and the source's own word in italics.
function nkMark(row, inMatrix) {
  const kind = row.notKnowing;
  const label = partLabel(row);
  if (kind === 'notCounted') {
    const s = el('span', { class: 'nk nk-notCounted' });
    const fig = svg('svg', { class: 'break-sign', viewBox: '0 0 6 16', 'aria-hidden': 'true', focusable: 'false' });
    fig.append(svg('g', { transform: 'translate(1 0)' }, breakMark()));
    s.append(fig, label);
    return s;
  }
  if (kind === 'notChecked') return el('span', { class: 'nk nk-notChecked', text: inMatrix ? label : nkWord(kind) });
  // The survey speaks for no result, so the words say it was our search; the source speaks for stated absence.
  if (kind === 'noResult') {
    if (row.query) return el('span', { class: 'nk nk-noResult', text: `${w().searchFor(quote(row.query))} ${nkWord(kind)}` });
    return el('span', { class: 'nk nk-noResult', text: inMatrix ? `${label}: ${w().queryMissing}` : `${w().ourSearch} ${nkWord(kind)}, ${w().queryMissing}` });
  }
  if (kind === 'absenceStated') {
    // In the matrix the group head says who speaks; in the list the words say it.
    const s = el('span', { class: 'nk nk-absenceStated' });
    if (inMatrix) s.append(el('i', { text: label }), ` ${w().absent}`);
    else s.append(`${w().sourceSays}: `, el('i', { text: w().absent }));
    return s;
  }
  return null;
}

function flatten(projection) {
  const out = [];
  projection.sources.forEach((source, si) => {
    source.rows.forEach((row, ri) => {
      out.push({
        k: `${source.key}/${row.key}`, source, row, si, ri,
        status: row.proof.status, holder: source.holder, decided: row.proof.decision,
      });
    });
  });
  const collator = new Intl.Collator('de');
  out.sort((a, b) => STATUS_ORDER.indexOf(a.status) - STATUS_ORDER.indexOf(b.status)
    || collator.compare(sourceTitle(a.source), sourceTitle(b.source)) || a.ri - b.ri);
  return out;
}

function checkContract(p) {
  return p && p.contract === CONTRACT && Array.isArray(p.sources) && Array.isArray(p.holders)
    && p.sources.every((s) => Array.isArray(s.rows) && s.rows.every((r) => r.proof && 'status' in r.proof));
}

// Head: the sentence and the work bar. Each group of the bar is its legend entry and its filter.
function renderBar() {
  const bar = $('bar');
  const multiples = $('multiples');
  bar.replaceChildren();
  multiples.replaceChildren();
  const open = parts.filter((p) => OPEN.has(p.status)).length;
  const count = (st) => parts.filter((p) => p.status === st).length;
  $('lead').textContent = parts.length ? w().lead(open, parts.length, count('proposal'), count('doubted')) : w().leadEmpty;
  renderSamples();
  if (!parts.length) return;
  const small = state.caseKey === 'stress';
  let firstDecided = true;
  for (const status of STATUS_ORDER) {
    const mine = parts.filter((p) => p.status === status);
    if (!mine.length) continue;
    const group = el('div', { class: 'group' });
    if (!OPEN.has(status) && firstDecided) {
      group.classList.add('first-decided');
      firstDecided = false;
    }
    const key = el('button', {
      type: 'button', class: 'key', 'data-status': status, 'aria-pressed': String(state.status === status),
      'data-tip': roleTip(STATUS_ROLE[status]),
    });
    key.append(statusCell(status), el('span', { class: 'key-word', text: `${roleWord(STATUS_ROLE[status])} ${num(mine.length)}` }));
    group.append(key);
    if (!small) {
      const cells = el('div', { class: 'cells' });
      for (const p of mine) cells.append(statusCell(status, p.k));
      group.append(cells);
    }
    bar.append(group);
  }
  multiples.hidden = !small;
  if (small) renderMultiples(multiples);
}

// The second row of the legend: pencil and ink as samples of themselves, and the sparkle, which AI rows carry alone.
function renderSamples() {
  const host = $('samples');
  host.replaceChildren();
  if (!parts.length) return;
  host.append(
    el('span', { class: 'sample pencil', text: w().pencilSample }),
    el('span', { class: 'sample ink', text: w().inkSample }),
  );
  if (parts.some((p) => p.row.proof.producerKind === 'llmAgent')) {
    host.append(el('span', { class: 'sample ki', tabindex: '0', 'data-tip': roleTip(PRODUCER_ROLE.llmAgent) }, producerSign('llmAgent'), roleWord(PRODUCER_ROLE.llmAgent)));
  }
}

// Stress set: one bar per holder, sorted by open parts. Only here does the holder get position.
function renderMultiples(host) {
  const byHolder = new Map();
  for (const p of parts) {
    if (!byHolder.has(p.holder)) byHolder.set(p.holder, []);
    byHolder.get(p.holder).push(p);
  }
  const collator = new Intl.Collator('de');
  const ordered = [...byHolder.entries()].sort((a, b) =>
    b[1].filter((p) => OPEN.has(p.status)).length - a[1].filter((p) => OPEN.has(p.status)).length
    || collator.compare(holderLabel(a[0]), holderLabel(b[0])));
  // Narrow screens show the four holders with the most open parts as one line each and point to the rest,
  // since forty bars would push the list out of the first screen.
  const NARROW_SHOWN = 4;
  ordered.forEach(([holder, mine], i) => {
    const open = mine.filter((p) => OPEN.has(p.status)).length;
    const row = el('div', { class: `mult${i >= NARROW_SHOWN ? ' beyond' : ''}`, 'data-holder': holder });
    row.append(el('span', { class: 'mult-name', text: holderLabel(holder) }));
    row.append(el('span', { class: 'mult-line', text: `${holderLabel(holder)}, ${w().openCount(num(open))}` }));
    const cells = el('span', { class: 'cells' });
    for (const status of STATUS_ORDER) for (const p of mine.filter((x) => x.status === status)) cells.append(statusCell(status, p.k));
    row.append(cells);
    host.append(row);
  });
  if (ordered.length > NARROW_SHOWN) {
    host.append(el('p', { class: 'mult-rest', text: w().restHolders(num(ordered.length - NARROW_SHOWN)) }));
  }
}

function axisHead() {
  const fig = svg('svg', { class: 'axis-head', 'aria-hidden': 'true', focusable: 'false' });
  const steps = [0, 1, 10, 100, 1000, 10000, 100000, 1000000];
  // Labels at 0, 1, 100, 10 000 and one million, ticks at every decade; a label at every decade would collide.
  // The narrow layout drops 10 000.
  const labelled = { 0: 'l-zero', 1: 'l-one', 100: 'l-hundred', 10000: 'l-tenthousand', 1000000: 'l-million' };
  for (const n of steps) {
    const x = axisX(n);
    fig.append(svg('line', { class: 'tick', x1: `${x}%`, x2: `${x}%`, y1: 14, y2: 18 }));
    if (!labelled[n]) continue;
    const t = svg('text', { x: `${x}%`, y: 11, class: labelled[n], 'text-anchor': 'middle' });
    t.textContent = n === 1000000 ? w().million : num(n).replace(/\u202f/g, '\u00a0');
    fig.append(t);
  }
  return fig;
}

function countUnitWord() {
  return data.case.countUnit ? (UNIT_WORDS[data.case.countUnit.label] || [data.case.countUnit.label, data.case.countUnit.label])[li()] : '';
}

function renderList() {
  const table = $('list');
  table.replaceChildren();
  if (!parts.length) return;
  const unit = countUnitWord();

  const select = el('select', { id: 'holder-filter', 'aria-label': w().colHolder });
  select.append(el('option', { value: '', text: w().allHolders }));
  const collator = new Intl.Collator('de');
  const holderKeys = [...new Set(parts.map((p) => p.holder))].sort((a, b) => collator.compare(holderLabel(a), holderLabel(b)));
  for (const h of holderKeys) select.append(el('option', { value: h, text: holderLabel(h), selected: state.holder === h }));
  select.addEventListener('change', () => { state.holder = select.value || null; applyFilter(); });

  const colgroup = el('colgroup');
  for (const c of ['c-source', 'c-holder', 'c-producer', 'c-decided', 'c-complete']) colgroup.append(el('col', { class: c }));
  const thead = el('thead');
  thead.append(el('tr', {},
    el('th', { class: 'c-source', scope: 'col', text: w().colSource }),
    el('th', { class: 'c-holder', scope: 'col' }, select),
    el('th', { class: 'c-producer', scope: 'col', text: w().colProducer }),
    el('th', { class: 'c-decided', scope: 'col', text: w().colDecided }),
    el('th', { class: 'c-complete', scope: 'col', 'data-tip': w().axisTip, tabindex: '0' },
      el('span', { class: 'complete-word', text: w().colComplete(unit) }), axisHead()),
  ));
  table.append(colgroup, thead);

  const tbody = el('tbody');
  let current = null;
  for (const p of parts) {
    if (p.status !== current) {
      current = p.status;
      tbody.append(el('tr', { class: 'status-row', 'data-status': current },
        el('th', { colspan: '5', scope: 'rowgroup' }, statusCell(current), roleWord(STATUS_ROLE[current]))));
    }
    const ink = p.decided ? 'ink' : 'pencil';
    const tr = el('tr', { class: `part ${ink} st-${p.status}`, tabindex: '0', 'data-k': p.k, 'data-source': p.source.key });
    // A whole source is named by its title alone; a part follows the title after a colon.
    const title = partTitle(p);
    // A doubted part carries the inverse black label in place of its cell, the only strong mark of the page.
    const inner = el('div', { class: 'in' });
    if (p.status === 'doubted') inner.append(el('span', { class: 'doubted-label' }, el('span', { class: 'sr-only', text: w().sr.doubted }), title));
    else inner.append(statusCell(p.status), el('span', { class: 't' }, title));
    const titleCell = el('td', { class: 'c-source' }, inner);
    const pk = p.row.proof.producerKind;
    // The judgement names its verb; the narrow stacked rows write the date in numbers to save words.
    const dateForm = NARROW.matches ? { day: 'numeric', month: 'numeric', year: 'numeric' } : { day: 'numeric', month: 'short', year: 'numeric' };
    const decided = p.decided ? el('span', { class: 'decided-text', text:
      `${roleWord(STATUS_ROLE[p.decided.verdict])} ${w().by} ${p.decided.by}, ${new Intl.DateTimeFormat(state.lang === 'de' ? 'de-DE' : 'en-GB', dateForm).format(new Date(p.decided.on)).replace(/ /g, '\u00a0')}${p.status === 'doubted' ? `, ${w().unsettled}` : ''}` }) : null;
    const completeIn = el('div', { class: 'in' });
    if (p.row.kind === 'reach') {
      const count = el('span', { class: 'count' });
      // The narrow stress layout runs out of words; there the uncounted extent gets its short form.
      if (p.row.inSource === null) {
        count.append(el('span', { class: 'count-long', text: countText(p.row) }),
          el('span', { class: 'count-short', text: `${num(p.row.taken)}, ${w().extentShort}` }));
      } else count.textContent = countText(p.row);
      completeIn.append(completeness(p.row), count);
    }
    else completeIn.append(nkMark(p.row, false));
    const complete = el('td', { class: 'c-complete' }, completeIn);
    tr.append(
      titleCell,
      el('td', { class: 'c-holder', text: holderLabel(p.holder) }),
      pk === 'llmAgent'
        ? el('td', { class: 'c-producer' }, producerSign(pk), el('span', { class: 'sr-only', text: producerWord(pk) }))
        : el('td', { class: 'c-producer' }, producerSign(pk), el('span', { class: 'pword', text: producerWord(pk) })),
      // On narrow screens the producer word of a non-AI row moves into this line, beside the decision.
      el('td', { class: `c-decided${decided || pk !== 'llmAgent' ? '' : ' is-empty'}` },
        pk !== 'llmAgent' ? el('span', { class: 'pword-narrow', text: decided ? `${producerWord(pk)},` : producerWord(pk) }) : null,
        decided),
      complete,
    );
    tbody.append(tr);
  }
  table.append(tbody);
}

function renderMatrix() {
  const table = $('matrix');
  table.replaceChildren();
  const bySource = new Map();
  for (const p of parts) {
    if (!p.row.notKnowing || !NK_ROLE[p.row.notKnowing]) continue;
    if (!bySource.has(p.source.key)) bySource.set(p.source.key, { source: p.source, items: [] });
    bySource.get(p.source.key).items.push(p);
  }
  if (!bySource.size) {
    table.append(el('caption', { text: w().nkEmpty }));
    return;
  }
  // Two group heads say who speaks: our survey for the first three kinds, the source for the last.
  const thead = el('thead');
  thead.append(el('tr', { class: 'm-groups' },
    el('th', { scope: 'col', rowspan: '2', class: 'm-source', text: w().nkSource }),
    el('th', { scope: 'colgroup', colspan: String(NK_SURVEY.length), text: w().ourSurvey }),
    el('th', { scope: 'colgroup', class: 'm-material', text: w().sourceSays })));
  const head = el('tr');
  for (const kind of [...NK_SURVEY, ...NK_SOURCE]) {
    const th = el('th', { scope: 'col', class: `m-kind m-${kind}${NK_SOURCE.includes(kind) ? ' m-material' : ''}`, tabindex: '0', 'data-tip': nkTip(kind) });
    // The break mark gets its legend sample here, beside the word it stands for.
    if (kind === 'notCounted') {
      const fig = svg('svg', { class: 'break-sign', viewBox: '0 0 6 16', 'aria-hidden': 'true', focusable: 'false' });
      fig.append(svg('g', { transform: 'translate(1 0)' }, breakMark()));
      th.append(fig, ' ');
    }
    th.append(nkWordShown(kind));
    head.append(th);
  }
  thead.append(head);
  table.append(thead);
  const tbody = el('tbody');
  const collator = new Intl.Collator('de');
  for (const { source, items } of [...bySource.values()].sort((a, b) => collator.compare(sourceTitle(a.source), sourceTitle(b.source)))) {
    const tr = el('tr', { 'data-source': source.key }, el('th', { scope: 'row', class: 'm-source', text: sourceTitle(source) }));
    for (const kind of [...NK_SURVEY, ...NK_SOURCE]) {
      // data-word names the kind beside its items where the narrow layout stacks the columns.
      const td = el('td', { class: `m-kind m-${kind}${NK_SOURCE.includes(kind) ? ' m-material' : ''}`, 'data-word': kind === 'absenceStated' ? w().sourceSays : nkWord(kind) });
      for (const p of items.filter((x) => x.row.notKnowing === kind)) {
        const item = el('span', {
          class: `m-item ${p.decided ? 'ink' : 'pencil'} st-${p.status}`, role: 'button', tabindex: '0',
          'data-k': p.k, 'data-source': source.key, 'data-kind': kind, 'aria-pressed': 'false',
        }, nkMark(p.row, true));
        td.append(item);
      }
      tr.append(td);
    }
    tbody.append(tr);
  }
  table.append(tbody);
}

function renderText() {
  document.documentElement.lang = state.lang;
  document.title = w().title;
  for (const node of document.querySelectorAll('[data-t]')) {
    const v = w()[node.dataset.t];
    if (typeof v === 'string') node.textContent = v;
  }
  for (const node of document.querySelectorAll('[data-t-label]')) node.setAttribute('aria-label', w()[node.dataset.tLabel]);
  $('toggle-lang').lang = state.lang === 'de' ? 'en' : 'de';
  $('case').value = state.caseKey;
  $('parties-text').textContent = w().parties;
  $('narrow-key').textContent = parts.length ? w().narrowKey(countUnitWord()) : '';
  $('invented').textContent = data && data.case.invented ? w().invented : '';
}

function render() {
  renderText();
  if (!data) return;
  document.body.classList.toggle('is-stress', state.caseKey === 'stress');
  renderBar();
  renderList();
  renderMatrix();
  applyFilter();
  resetRoving();
}

// Filters dim and never remove. A status, a holder and one matrix item can be active at once.
function matches(p) {
  if (state.status && p.status !== state.status) return false;
  if (state.holder && p.holder !== state.holder) return false;
  if (state.nk && !(p.source.key === state.nk.source && p.row.notKnowing === state.nk.kind)) return false;
  return true;
}
function applyFilter() {
  const active = Boolean(state.status || state.holder || state.nk);
  const byK = new Map(parts.map((p) => [p.k, p]));
  for (const node of document.querySelectorAll('#list tr.part, #bar .cell[data-k], #multiples .cell[data-k]')) {
    node.classList.toggle('is-dim', active && !matches(byK.get(node.dataset.k)));
  }
  for (const tr of document.querySelectorAll('#list tr.status-row')) tr.classList.toggle('is-dim', active && state.status !== null && tr.dataset.status !== state.status);
  for (const b of document.querySelectorAll('#bar .key')) b.setAttribute('aria-pressed', String(state.status === b.dataset.status));
  for (const m of document.querySelectorAll('#multiples .mult')) m.classList.toggle('is-dim', Boolean(state.holder) && m.dataset.holder !== state.holder);
  const matchingSources = new Set(parts.filter(matches).map((p) => p.source.key));
  for (const tr of document.querySelectorAll('#matrix tbody tr')) tr.classList.toggle('is-dim', active && !matchingSources.has(tr.dataset.source));
  for (const item of document.querySelectorAll('#matrix .m-item')) {
    item.setAttribute('aria-pressed', String(Boolean(state.nk) && state.nk.source === item.dataset.source && state.nk.kind === item.dataset.kind));
  }
  const select = $('holder-filter');
  if (select) select.value = state.holder || '';
}

function clearFilter() {
  state.status = null;
  state.holder = null;
  state.nk = null;
  applyFilter();
}

// Linked highlighting: a row lights its cell in the bar and its row in the matrix.
function light(k, source, on) {
  for (const c of document.querySelectorAll(`.cell[data-k="${CSS.escape(k)}"]`)) c.classList.toggle('is-lit', on);
  for (const tr of document.querySelectorAll(`#matrix tbody tr[data-source="${CSS.escape(source)}"]`)) tr.classList.toggle('is-lit', on);
}

function firstMatchIntoView() {
  const first = [...document.querySelectorAll('#list tr.part')].find((tr) => !tr.classList.contains('is-dim'));
  if (first) first.scrollIntoView({ block: 'nearest', behavior: reducedMotion.matches ? 'auto' : 'smooth' });
}

// One tooltip, one line, opening on hover and on keyboard focus and closing on leave, click and Escape.
function showTip(target) {
  const text = target.dataset.tip;
  const tip = $('tip');
  if (!text) return;
  tip.textContent = text;
  tip.hidden = false;
  const r = target.getBoundingClientRect();
  const tw = tip.offsetWidth;
  const left = Math.max(8, Math.min(innerWidth - tw - 8, r.left));
  const below = r.bottom + 6;
  tip.style.left = `${left}px`;
  tip.style.top = `${below + tip.offsetHeight > innerHeight ? r.top - tip.offsetHeight - 6 : below}px`;
}
function hideTip() {
  $('tip').hidden = true;
}

function wire() {
  $('case').addEventListener('change', () => {
    state.caseKey = $('case').value;
    state.status = null; state.holder = null; state.nk = null;
    writeHash();
    load();
  });
  $('toggle-lang').addEventListener('click', () => {
    state.lang = state.lang === 'de' ? 'en' : 'de';
    writeHash();
    const focusLang = document.activeElement === $('toggle-lang');
    render();
    if (focusLang) $('toggle-lang').focus();
  });

  document.addEventListener('click', (e) => {
    hideTip();
    const key = e.target.closest('#bar .key');
    if (key) {
      state.status = state.status === key.dataset.status ? null : key.dataset.status;
      applyFilter();
      return;
    }
    // A bar cell is pointer-only; its keyboard path is the legend entry of its group.
    const cell = e.target.closest('#bar .cell[data-k], #multiples .cell[data-k]');
    if (cell) {
      activateCell(cell);
      return;
    }
    const item = e.target.closest('#matrix .m-item');
    if (item) toggleNk(item);
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      hideTip();
      clearFilter();
      return;
    }
    const cell = e.target.closest && e.target.closest('.cell[data-k]');
    if (cell) {
      const cells = cellsInOrder();
      const i = cells.indexOf(cell);
      const next = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: cells.length - 1 }[e.key];
      if (next !== undefined && cells[next]) {
        e.preventDefault();
        cell.tabIndex = -1;
        cells[next].tabIndex = 0;
        cells[next].focus();
        return;
      }
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        activateCell(cell);
        cell.focus();
        return;
      }
    }
    const item = e.target.closest && e.target.closest('#matrix .m-item');
    if (item && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault();
      toggleNk(item);
    }
  });

  const list = $('list');
  const onRow = (e, on) => {
    const tr = e.target.closest('tr.part');
    if (tr) light(tr.dataset.k, tr.dataset.source, on);
  };
  list.addEventListener('mouseover', (e) => onRow(e, true));
  list.addEventListener('mouseout', (e) => onRow(e, false));
  list.addEventListener('focusin', (e) => onRow(e, true));
  list.addEventListener('focusout', (e) => onRow(e, false));
  const onCell = (e, on) => {
    const cell = e.target.closest && e.target.closest('.cell[data-k]');
    if (!cell) return;
    const p = partsByK.get(cell.dataset.k);
    light(p.k, p.source.key, on);
    const tr = document.querySelector(`#list tr.part[data-k="${CSS.escape(p.k)}"]`);
    if (tr) tr.classList.toggle('is-lit', on);
  };
  document.addEventListener('focusin', (e) => onCell(e, true));
  document.addEventListener('focusout', (e) => onCell(e, false));

  let hoverTimer = 0;
  document.addEventListener('mouseover', (e) => {
    const t = e.target.closest('[data-tip]');
    clearTimeout(hoverTimer);
    if (t) hoverTimer = setTimeout(() => showTip(t), 350);
  });
  document.addEventListener('mouseout', (e) => {
    if (e.target.closest('[data-tip]')) { clearTimeout(hoverTimer); hideTip(); }
  });
  document.addEventListener('focusin', (e) => {
    clearTimeout(hoverTimer);
    const t = e.target.closest && e.target.closest('[data-tip]');
    if (t) showTip(t); else hideTip();
  });
  document.addEventListener('focusout', hideTip);
}

function cellsInOrder() {
  return [...document.querySelectorAll('#bar .cell[data-k], #multiples .cell[data-k]')].filter((c) => c.getClientRects().length);
}
function resetRoving() {
  const cells = cellsInOrder();
  for (const c of document.querySelectorAll('.cell[data-k]')) c.tabIndex = -1;
  if (cells.length) cells[0].tabIndex = 0;
}
function activateCell(cell) {
  const p = partsByK.get(cell.dataset.k);
  const holder = cell.closest('#multiples') ? p.holder : state.holder;
  const same = state.status === p.status && state.holder === holder;
  state.status = same ? null : p.status;
  state.holder = same ? null : holder;
  applyFilter();
  if (!same) firstMatchIntoView();
}

function toggleNk(item) {
  const same = state.nk && state.nk.source === item.dataset.source && state.nk.kind === item.dataset.kind;
  state.nk = same ? null : { source: item.dataset.source, kind: item.dataset.kind };
  applyFilter();
  if (!same) firstMatchIntoView();
  item.focus();
}

function readHash() {
  const params = new URLSearchParams(location.hash.slice(1));
  if (CASES[params.get('case')]) state.caseKey = params.get('case');
  if (['de', 'en'].includes(params.get('lang'))) state.lang = params.get('lang');
}
function writeHash() {
  history.replaceState(null, '', `#case=${state.caseKey}&lang=${state.lang}`);
}

function showError(message) {
  const box = $('load-error');
  box.textContent = message;
  box.hidden = false;
  for (const id of ['work', 'list-section']) $(id).hidden = true;
  for (const s of document.querySelectorAll('.nk-section, .parties')) s.hidden = true;
}

async function load() {
  $('load-error').hidden = true;
  for (const id of ['work', 'list-section']) $(id).hidden = false;
  for (const s of document.querySelectorAll('.nk-section, .parties')) s.hidden = false;
  try {
    if (!labels) labels = await (await fetch(LABELS_URL)).json();
    const res = await fetch(CASES[state.caseKey]);
    if (!res.ok) throw new Error(`${res.status} ${res.url}`);
    const projection = await res.json();
    if (!checkContract(projection)) {
      console.error('Projection does not follow', CONTRACT, projection && projection.contract);
      data = null;
      renderText();
      showError(w().contractError);
      return;
    }
    data = projection;
    parts = flatten(data);
    partsByK = new Map(parts.map((p) => [p.k, p]));
    render();
  } catch (err) {
    console.error(err);
    data = null;
    renderText();
    showError(w().loadError);
  }
}

readHash();
wire();
// The narrow layout hides cells and writes dates in numbers, so the list is drawn again when the width crosses it.
NARROW.addEventListener('change', render);
load();
