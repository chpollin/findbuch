// Design book of the Findbuch family. A classic deferred script, because browsers refuse module scripts from file://
// and the page must then still show its one error line.
//
// The page has four parts: a working miniature of a Findbuch interface on the invented fixture case (legend and
// filter, a 2D stand-in for the landscape, table, detail), the roles with one specimen each, the perception check and
// the implementation annex. Every colour comes from a custom property of design/tokens.css; every figure about a colour
// comes from measurements.json, and every role word and definition the model defines comes from labels.json, both
// written by design/tokens.py. SIGNS below is the register of the glyph and texture roles, which the token format
// cannot carry. Page prose lives in the dictionary TEXT, one entry per language.

const FIXTURE = '../viewer/public/cases/musterland.json';
const MEASUREMENTS = '../design/measurements.json';
const LABELS = '../design/labels.json';
const SVG_NS = 'http://www.w3.org/2000/svg';
// Linked highlighting follows the pointer after a short pause; a tooltip on hover waits longer, so that one movement
// shows one effect.
const PREVIEW_DELAY = 80;
const TIP_DELAY = 400;

// One element factory for HTML and one for SVG. Data reaches the DOM only through textContent and attributes, so
// nothing from the fixture or the model is parsed as markup.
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
const path = (cls, d) => s('path', { class: cls, d });
// Standalone labels are set in sentence case; words inside a sentence keep the case of the model.
const cap = (text) => (text ? text.charAt(0).toUpperCase() + text.slice(1) : text);

// Page prose per language. Role words and definitions of roles the model defines are not here; they come from
// labels.json. The entries below cover the roles outside the model and every other text of the page.
const TEXT = {
  de: {
    locale: 'de-AT', otherLanguage: 'English', otherLang: 'en',
    title: 'Zeichen und Farben der Findbuch-Familie', case: 'am erfundenen Fall Musterland',
    display: 'Darstellung', dark: 'Dunkler Hintergrund', hue: 'KI-Farbton', ki: 'KI',
    work: 'Arbeitsfläche am Fall Musterland', legend: 'Legende und Filter',
    scene: 'Je Verwahrer eine Bodenfläche, je Quelle eine Gruppe von Säulen, je Zeile der Erhebung eine Säule',
    figcaption: 'Eine Marke steht für einen Eintrag oder, in großen Säulen, für 10, 100 oder mehr Einträge, damit keine Säule höher als 100 Marken wird. Die Stufe steht unter dem Namen der Quelle, und die Höhen zweier Säulen lassen sich nur bei gleicher Stufe vergleichen.',
    groups: { survey: 'Erhebung', origin: 'Herkunft', status: 'Status', parties: 'Beteiligte', ui: 'Bedienung', feedback: 'Rückmeldung' },
    holders: { several: 'mehrere Verwahrer', none: 'ohne Verwahrer' },
    tableRegion: 'Tabelle der Erhebung', colPart: 'Teil der Quelle', colSurvey: 'Erhebung', colTaken: 'Übernommen',
    colInSource: 'In der Quelle', colStatus: 'Status', colOrigin: 'Herkunft:', otherwiseMarked: ', sonst vermerkt',
    colParties: 'Beteiligte', illustration: 'Illustration', illustrationNote: 'Auf dieser Seite erfunden.',
    whole: 'Ganze Quelle', perMark: 'je Marke', or: 'oder', and: 'und',
    rows: (n) => (n === 1 ? '1 Zeile' : `${n} Zeilen`),
    detailRegion: 'Detail der gewählten Quelle',
    detailEmpty: 'Eine Quelle in der Grafik oder in der Tabelle wählen, um Herkunft, Entscheidungen und Beteiligte zu sehen.',
    closeDetail: 'Detail schließen', producedBy: 'Erzeugt von', decidedBy: 'Entschieden von',
    records: (n) => (n === 1 ? '1 Nachweis' : `${n} Nachweise`), noRecords: 'Aus dieser Quelle ist kein Nachweis übernommen.',
    rowState: {
      complete: 'vollständig übernommen', partlyTaken: 'teilweise übernommen', nothingTaken: 'nichts übernommen',
      notCounted: 'Umfang nicht gezählt',
    },
    hRoles: 'Rollen', right: 'Richtig', wrong: 'Falsch', light: 'Hell', darkMode: 'Dunkel', modelLabel: 'Begriff im Datenmodell:',
    signOnGround: 'Zeichen zum Hintergrund', signOnTint: 'Zeichen auf Tönung', signOnPlate: 'Zeichen auf Bodenfläche',
    kiWordOnGround: 'Wort KI zum Hintergrund', wordOnGround: 'Wort zum Hintergrund', wordOnSoft: 'Wort auf Auswahlfläche',
    inkOnGround: 'Text zum Hintergrund', mutedOnGround: 'Leiser Text zum Hintergrund',
    hPerception: 'Wahrnehmungsprüfung',
    perceptionLead: 'Die Tabelle zeigt die sieben Farbtöne der Seite bei normalem Farbsehen, bei drei vollständigen Farbfehlsichtigkeiten in der Simulation von Machado, Oliveira und Fernandes (2009) und in Graustufen. Für jede Sichtweise nennt sie den kleinsten Abstand zweier Töne im wahrnehmungsnahen Farbraum OKLab, der Lesbarkeit halber mit 100 multipliziert. Für normales Farbsehen, Rot- und Grünblindheit sind die Töne so gewählt, dass dieser Abstand möglichst groß ist und die Untergrenze der Seite nicht unterschreitet. Für Blaublindheit und Graustufen ist er nur gemessen. Dort unterscheiden vor allem Zeichen und Wort die Rollen.',
    colVision: 'Sehen', colSigns: 'Zeichen', colDistance: 'Kleinster Abstand', colFloor: 'Untergrenze',
    colPair: 'Nächstes Paar', colChoice: 'Auswahl der Töne', none: 'Keine', chosen: 'Töne dafür gewählt', measuredOnly: 'Nur gemessen',
    vision: {
      normal: 'normales Farbsehen', protanopia: 'Rotblindheit (Protanopie)', deuteranopia: 'Grünblindheit (Deuteranopie)',
      tritanopia: 'Blaublindheit (Tritanopie)', greyscale: 'Graustufen',
    },
    under: 'bei',
    hAnnex: 'Umsetzung', annexRegion: 'Rollen und Werte für die Umsetzung',
    annexLead: 'Jeder Farbwert ist an genau einer Stelle festgelegt. Ein Prüfskript leitet daraus die Token, die Messwerte und die Wörter ab und bricht ab, wenn ein Wert seine Schwelle verfehlt. Die Kette führt vom Rohwert über die Rolle zur Komponente. Wörter und Definitionen stammen aus dem Datenmodell des Findbuchs.',
    colRole: 'Rolle', colLight: 'Hell, zum Hintergrund', colDark: 'Dunkel, zum Hintergrund', colChain: 'Kette',
    glyphHead: 'Zeichen und Texturen', aliasOf: 'Alias von', notInModelHead: 'Nicht im Datenmodell', notInModel: 'Nicht im Datenmodell',
    unusedHead: 'Im Findbuch nicht verwendet',
    loadError: 'Die Beispieldaten lassen sich nur über einen lokalen Webserver laden, etwa unter http://localhost:8765/design-book/.',
  },
  en: {
    locale: 'en-GB', otherLanguage: 'Deutsch', otherLang: 'de',
    title: 'Signs and colours of the Findbuch family', case: 'for the invented case Musterland',
    display: 'Display', dark: 'Dark background', hue: 'AI hue', ki: 'AI',
    work: 'Workspace for the case Musterland', legend: 'Legend and filter',
    scene: 'One floor per holder, one group of columns per source, one column per row of the survey',
    figcaption: 'A mark stands for one entry or, in large columns, for 10, 100 or more entries, so that no column grows above 100 marks. The step stands under the name of the source, and two columns can be compared by height only if they share a step.',
    groups: { survey: 'Survey', origin: 'Origin', status: 'Status', parties: 'Parties', ui: 'Interface', feedback: 'Feedback' },
    holders: { several: 'several holders', none: 'no holder' },
    tableRegion: 'Table of the survey', colPart: 'Part of the source', colSurvey: 'Survey', colTaken: 'Taken',
    colInSource: 'In the source', colStatus: 'Status', colOrigin: 'Origin:', otherwiseMarked: ', otherwise marked',
    colParties: 'Parties', illustration: 'Illustration', illustrationNote: 'Invented for this page.',
    whole: 'Whole source', perMark: 'per mark', or: 'or', and: 'and',
    rows: (n) => (n === 1 ? '1 row' : `${n} rows`),
    detailRegion: 'Detail of the selected source',
    detailEmpty: 'Select a source in the figure or the table to see its origin, decisions and parties.',
    closeDetail: 'Close detail', producedBy: 'Produced by', decidedBy: 'Decided by',
    records: (n) => (n === 1 ? '1 record' : `${n} records`), noRecords: 'The survey took no record from this source.',
    rowState: {
      complete: 'taken in full', partlyTaken: 'partly taken', nothingTaken: 'nothing taken', notCounted: 'extent not counted',
    },
    hRoles: 'Roles', right: 'Right', wrong: 'Wrong', light: 'Light', darkMode: 'Dark', modelLabel: 'Concept in the data model:',
    signOnGround: 'Sign on background', signOnTint: 'Sign on tint', signOnPlate: 'Sign on floor',
    kiWordOnGround: 'Word AI on background', wordOnGround: 'Word on background', wordOnSoft: 'Word on selection',
    inkOnGround: 'Text on background', mutedOnGround: 'Muted text on background',
    hPerception: 'Perception check',
    perceptionLead: 'The table shows the seven hues of the page under normal colour vision, under three complete colour vision deficiencies as simulated by Machado, Oliveira and Fernandes (2009) and in greyscale. For each kind of vision it gives the smallest distance between two hues in the perceptual colour space OKLab, multiplied by 100 for legibility. For normal vision, red blindness and green blindness the hues were chosen so that this distance is as large as possible and stays above the floor of the page. For blue blindness and greyscale it is only measured, and there the signs and words distinguish the roles.',
    colVision: 'Vision', colSigns: 'Signs', colDistance: 'Smallest distance', colFloor: 'Floor',
    colPair: 'Closest pair', colChoice: 'Choice of hues', none: 'None', chosen: 'Hues chosen for it', measuredOnly: 'Measured only',
    vision: {
      normal: 'normal colour vision', protanopia: 'red blindness (protanopia)', deuteranopia: 'green blindness (deuteranopia)',
      tritanopia: 'blue blindness (tritanopia)', greyscale: 'greyscale',
    },
    under: 'under',
    hAnnex: 'Implementation', annexRegion: 'Roles and values for implementation',
    annexLead: 'Each colour value is defined in exactly one place. A check script derives the tokens, the measurements and the words from it and stops when a value misses its threshold. The chain runs from the raw value through the role to the component. Words and definitions come from the data model of the Findbuch.',
    colRole: 'Role', colLight: 'Light, on background', colDark: 'Dark, on background', colChain: 'Chain',
    glyphHead: 'Signs and textures', aliasOf: 'Alias of', notInModelHead: 'Not in the data model', notInModel: 'Not in the data model',
    unusedHead: 'Not used in the Findbuch',
    loadError: 'The example data load only through a local web server, for example at http://localhost:8765/design-book/.',
  },
};

// Words, definitions and sign names of the roles the model does not define, per language.
const PAGE_ROLES = {
  inSource: {
    de: ['nur in der Quelle', 'Einträge, die die Quelle zählt und die Erhebung nicht übernommen hat.', 'hohle Marken'],
    en: ['only in the source', 'Entries the source counts and the survey did not take.', 'hollow marks'],
  },
  notCounted: {
    de: ['nicht gezählt', 'Den Umfang der Quelle hat niemand gezählt.', 'gepunktete Kappe'],
    en: ['not counted', 'Nobody counted the extent of the source.', 'dotted cap'],
  },
  'entity:person': { de: ['Person', 'Ein Mensch, von dem die Quellen handeln.', 'Figur'], en: ['Person', 'A human being the sources are about.', 'figure'] },
  'entity:family': {
    de: ['Familie', 'Eine Familie, etwa als Bestandsbildnerin, als eigene Art des Datenmodells.', 'zwei Figuren'],
    en: ['Family', 'A family, for example as creator of the material, as a kind of its own in the data model.', 'two figures'],
  },
  'entity:body': {
    de: ['Körperschaft', 'Eine Institution, etwa ein Archiv als Verwahrer.', 'Gebäude mit Säulen'],
    en: ['Corporate body', 'An institution, for example an archive as holder.', 'building with columns'],
  },
  'entity:place': { de: ['Ort', 'Ein Ort, auf den eine Verbindung zeigt.', 'Stecknadel'], en: ['Place', 'A place a connection points to.', 'pin'] },
  'entity:subject': {
    de: ['Sache', 'Ein Werk oder Thema, von dem ein Nachweis handelt.', 'Etikett'],
    en: ['Subject', 'A work or topic a record is about.', 'tag'],
  },
  accent: { de: ['bedienbar und gewählt', 'Farbe der Bedienung und der Auswahl.', 'Farbfläche'], en: ['operable and selected', 'Colour of controls and of the selection.', 'colour swatch'] },
  error: { de: ['Fehler', 'Farbe der Fehlermeldung.', 'Farbfläche'], en: ['error', 'Colour of error messages.', 'colour swatch'] },
};
// Names of the signs of roles the model defines, per language. They form the one short clause of the legend tooltip.
const FORMS = {
  taken: ['volle Marken', 'solid marks'], notChecked: ['Drahtgitter', 'wireframe'],
  noResult: ['Bodenschlitz mit Kreuz', 'floor slot with cross'], absenceStated: ['Bodenschlitz mit Strich', 'floor slot with dash'],
  confirmed: ['volle Platte', 'solid plate'], confirmedByRule: ['volle Platte mit Aussparung', 'solid plate with notch'],
  proposal: ['schraffierte Platte', 'hatched plate'], doubted: ['licht schraffierte Platte mit Fragezeichen', 'lightly hatched plate with question mark'],
  rejected: ['gestrichelte Platte', 'dashed plate'], person: ['Kreis', 'circle'], ruleProgram: ['Quadrat', 'square'],
  llmAgent: ['vierzackiger Funken', 'four-pointed sparkle'],
};

const state = { filter: null, selected: 'v-union', mode: 'light', role: 'taken', lang: 'de' };
let data = null;
let entries = [];
let measured = null;
let labels = null;
const T = () => TEXT[state.lang];
const langIndex = () => (state.lang === 'de' ? 0 : 1);

// Sign family. Every sign is drawn on a 16 unit grid inside the live area 1.5 to 14.5. Roles with a hue are filled
// shapes; roles without a hue are drawn with one stroke of 1.5 units (classes g-line, g-hollow) or as a texture. The
// circle is drawn a little larger than the square, so that both read at the same optical size.
const cells = (cls) => [2, 9].flatMap((y) => [2, 9].map((x) => s('rect', { class: cls, x, y, width: 5, height: 5 })));
const slot = () => path('g-line', 'M1.75 8.5V13.75H14.25V8.5');
const plate = (cls) => s('rect', { class: cls, x: 1.75, y: 4.5, width: 12.5, height: 7 });
const query = () => path('g-query', 'M6.6 6.1a1.5 1.5 0 1 1 2.1 1.4c-.4.2-.7.5-.7.9M8 9.6v.05');
const bigQuery = () => path('g-query g-query-big', 'M4.9 5.4a3.1 3.1 0 1 1 4.4 2.8c-.85.42-1.3.95-1.3 1.8M8 13.2v.1');
const SPARKLE = 'M8 1.8C8.5 5.6 10.4 7.5 14.2 8 10.4 8.5 8.5 10.4 8 14.2 7.5 10.4 5.6 8.5 1.8 8 5.6 7.5 7.5 5.6 8 1.8Z';

// The register. role is the token name of the annex, group the legend group, ink the measured colour role. The
// check mark of human verification is a role of the design system that the Findbuch does not use, because the full
// plate of the status confirmed already records that a person decided; the annex lists it.
const SIGNS = {
  taken: { role: 'survey.taken', group: 'survey', ink: 'text.ink', draw: () => cells('g-solid') },
  inSource: { role: 'survey.in-source', group: 'survey', ink: 'text.muted', draw: () => cells('g-hollow') },
  notCounted: {
    role: 'survey.not-counted', group: 'survey', ink: 'text.ink',
    draw: () => [...[2, 9].map((x) => s('rect', { class: 'g-solid', x, y: 9, width: 5, height: 5 })), path('g-cap', 'M2.25 4.75H13.75')],
  },
  notChecked: {
    role: 'survey.not-checked', group: 'survey', ink: 'text.ink',
    draw: () => [s('rect', { class: 'g-wire', x: 3.25, y: 1.75, width: 9.5, height: 12.5 }), path('g-wire', 'M3.25 1.75 12.75 14.25M12.75 1.75 3.25 14.25')],
  },
  noResult: { role: 'survey.no-result', group: 'survey', ink: 'text.ink', draw: () => [slot(), path('g-line', 'M6 9.25 10 12.75M10 9.25 6 12.75')] },
  absenceStated: { role: 'survey.absence-stated', group: 'survey', ink: 'text.ink', draw: () => [slot(), path('g-line', 'M5 11H11')] },
  confirmed: { role: 'status.confirmed', group: 'status', ink: 'text.ink', draw: () => plate('t-confirmed') },
  // A status the build sets, never a person. The legend shows it only where the data hold it.
  confirmedByRule: {
    role: 'status.confirmed-by-rule', group: 'status', ink: 'text.ink',
    draw: () => [plate('t-confirmed'), s('rect', { class: 'g-cut', x: 6.5, y: 6.5, width: 3, height: 3 })],
  },
  proposal: { role: 'status.proposal', group: 'status', ink: 'text.ink', draw: () => plate('t-proposal') },
  doubted: { role: 'status.doubted', group: 'status', ink: 'text.muted', draw: () => [plate('t-doubted'), query()] },
  rejected: { role: 'status.rejected', group: 'status', ink: 'text.ink', draw: () => plate('t-rejected') },
  person: { role: 'producer.person', group: 'origin', ink: 'text.ink', draw: () => s('circle', { class: 'g-line', cx: 8, cy: 8, r: 5.6 }) },
  ruleProgram: { role: 'producer.rule', group: 'origin', ink: 'text.ink', draw: () => s('rect', { class: 'g-line', x: 3, y: 3, width: 10, height: 10 }) },
  llmAgent: {
    role: 'provenance.ai-generated', alias: 'producer.llm-agent', group: 'origin',
    ink: 'provenance.ai-generated', text: 'provenance.ai-generated-text', draw: () => path('g-ai', SPARKLE),
  },
};
const ENTITY_SIGNS = {
  person: { role: 'entity.person', draw: () => [s('circle', { cx: 8, cy: 4.9, r: 2.9 }), path(null, 'M2.5 14.25c0-4 2.4-6 5.5-6s5.5 2 5.5 6Z')] },
  family: {
    role: 'entity.family',
    draw: () => [
      s('circle', { cx: 5.5, cy: 5, r: 2.5 }), path(null, 'M1.5 14.25c0-3.6 1.8-5.4 4-5.4s4 1.8 4 5.4Z'),
      s('circle', { cx: 11.5, cy: 6.75, r: 2 }), path(null, 'M8.75 14.25c0-2.7 1.2-4.1 2.75-4.1s2.75 1.4 2.75 4.1Z'),
    ],
  },
  body: {
    role: 'entity.body',
    draw: () => [path(null, 'M1.75 6 8 2l6.25 4Z'), ...[3, 7, 11].map((x) => s('rect', { x, y: 7, width: 2, height: 5.25 })), s('rect', { x: 1.75, y: 12.75, width: 12.5, height: 1.5 })],
  },
  place: { role: 'entity.place', draw: () => [path('g-even', 'M8 1.75C5.1 1.75 3 3.9 3 6.6 3 10.1 8 14.5 8 14.5s5-4.4 5-7.9C13 3.9 10.9 1.75 8 1.75ZM8 8.35a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Z')] },
  subject: { role: 'entity.subject', draw: () => [path('g-even', 'M1.75 3.5H9.25L14.25 8 9.25 12.5H1.75ZM4.75 9.25a1.25 1.25 0 1 0 0-2.5 1.25 1.25 0 0 0 0 2.5Z')] },
};
const ENTITY_KEYS = Object.keys(ENTITY_SIGNS);
const UI_ROLES = {
  accent: { role: 'interaction.accent', ink: 'interaction.accent', soft: 'interaction.accent-soft' },
  error: { role: 'feedback.error', ink: 'feedback.error' },
};

// Word, definition and sign name of a role, in the current language. A role the model defines takes its interface
// word and its definition from labels.json. A definition the model gives only in another language is not shown.
function modelEntry(key) {
  const def = SIGNS[key];
  return def && labels.roles[def.role];
}
function word(key) {
  const m = modelEntry(key);
  if (m) return m.word[state.lang];
  return PAGE_ROLES[key][state.lang][0];
}
function definition(key) {
  const m = modelEntry(key);
  if (m) return m.definition[state.lang] ?? null;
  const note = key.startsWith('entity:') ? ` ${T().illustrationNote}` : '';
  return PAGE_ROLES[key][state.lang][1] + note;
}
function formName(key) {
  if (FORMS[key]) return FORMS[key][langIndex()];
  return PAGE_ROLES[key][state.lang][2];
}

function signSvg(def, extraClass, label) {
  return s('svg', {
    class: `sign ${extraClass}`.trim(), viewBox: '0 0 16 16', focusable: 'false',
    role: label ? 'img' : null, 'aria-label': label || null, 'aria-hidden': label ? null : 'true',
  }, def.draw());
}
const sign = (key, label = '') => signSvg(SIGNS[key], '', label);
const entitySign = (kind, label = '') => signSvg(ENTITY_SIGNS[kind], `entity entity-${kind}`, label);
// An entity chip: the sign in its hue on the tint of its kind. Words stay in text colour beside it.
const entityChip = (kind, label = '') => h('span', { class: `chip chip-${kind}` }, entitySign(kind, label));
// A sign with its word beside it. Where a definition exists in the current language, it is the tooltip; otherwise
// the pair has none, because the word already names the sign.
function signed(face, key, text) {
  const tip = definition(key);
  return h('span', { class: `signed${tip ? ' tipped' : ''}`, tabindex: tip ? 0 : null, 'data-tip': tip }, face, h('span', { text }));
}
// The fixed pairing of sparkle and word. The word is the name, so the sparkle is decorative for assistive tech.
const kiSign = () => h('span', { class: 'ki' }, sign('llmAgent'), h('span', { class: 'ki-word', text: T().ki }));
// Names from the fixture, such as the function and institution of the person who decided, are data and stay in the
// language of the fixture on both pages; translate="no" marks them.
const datum = (text) => h('span', { class: 'datum', translate: 'no', text });

// Illustration. The fixture names Anna Beispiel and Carl Muster and the concepts letter and newspaper clipping, but
// carries no kind of local node and no participant role. Kinds, family, place and roles below are invented for this
// page and marked as illustration wherever they appear.
const ENTITIES = {
  anna: { label: 'Anna Beispiel', kind: 'person' },
  carl: { label: 'Carl Muster', kind: 'person' },
  familie: { label: 'Familie Beispiel', kind: 'family' },
  museum: { label: 'Museum Musterstadt', kind: 'body' },
  bibliothek: { label: 'Musterbibliothek', kind: 'body' },
  musterstadt: { label: 'Musterstadt', kind: 'place' },
  brief: { label: ['Brief', 'Letter'], kind: 'subject' },
  ausschnitt: { label: ['Zeitungsausschnitt', 'Newspaper clipping'], kind: 'subject' },
};
const entityLabel = (k) => (Array.isArray(ENTITIES[k].label) ? ENTITIES[k].label[langIndex()] : ENTITIES[k].label);
const ROLE_WORDS = {
  creator: ['Bestandsbildner', 'creator'], sender: ['Absender', 'sender'], addressee: ['Empfänger', 'addressee'], subject: ['Gegenstand', 'subject'],
};
const CONNECTIONS = {
  'r-estate': [['anna', 'creator'], ['familie', 'creator']],
  'r-estate-ed': [['familie', 'subject'], ['musterstadt', 'subject']],
  'r-estate-portal': [['anna', 'creator']],
  'r-ed-section': [['familie', 'subject']],
  'r-clipping': [['carl', 'subject'], ['musterstadt', 'subject'], ['ausschnitt', 'subject']],
  'r-copy': [['carl', 'sender'], ['anna', 'addressee'], ['brief', 'subject']],
  'r-cv': [['anna', 'subject']],
  'r-draft': [['carl', 'sender'], ['anna', 'addressee'], ['brief', 'subject']],
  'r-letter-cat': [['anna', 'sender'], ['carl', 'addressee'], ['brief', 'subject']],
  'r-letter-ed': [['anna', 'sender'], ['carl', 'addressee'], ['musterstadt', 'subject']],
  'r-letter-portal': [['anna', 'sender'], ['carl', 'addressee']],
  'r-report': [['carl', 'sender'], ['anna', 'addressee'], ['museum', 'subject']],
  'r-union-14': [['anna', 'sender'], ['museum', 'addressee']],
  'r-union-31': [['carl', 'sender'], ['bibliothek', 'addressee']],
  'r-register-carl': [['carl', 'subject']],
};
// The entity a gap row is about, by the key of the row.
const GAP_ENTITY = { 'empty-open': 'anna', 'empty-search': 'anna', 'v-gap-carl': 'carl', 'v-gap-clippings': 'ausschnitt', 'empty-stated': 'brief' };
// The part labels of the fixture per language, with a short display form where the label would wrap at 1280 px.
// Each entry: [short, full] in German, then in English; the full form is the tooltip of the short one.
const PART_LABELS = {
  'records after md0900, which the database did not serve': [
    ['Nachweise nach md0900', 'Nachweise nach md0900, die die Datenbank nicht ausgab'],
    ['Records after md0900', 'Records after md0900, which the database did not serve'],
  ],
  '2/2, 2/2. Lebenslauf, selbstverfasst, 1878?, Fotokopie': [
    ['2/2. Lebenslauf, 1878?', '2/2, 2/2. Lebenslauf, selbstverfasst, 1878?, Fotokopie'],
    ['2/2. CV, 1878?', '2/2, 2/2. CV, written by herself, 1878?, photocopy'],
  ],
  'NL 12, Nachlass Anna Beispiel': [['NL 12, Nachlass Anna Beispiel'], ['NL 12, papers of Anna Beispiel']],
  'Form einer Repräsentation': [['Form einer Repräsentation'], ['Form of a representation']],
  letter: [['Brief'], ['Letter']],
  'newspaper clipping': [['Zeitungsausschnitt'], ['Newspaper clipping']],
  'register of persons': [['Personenregister'], ['Register of persons']],
};
function partOf(row) {
  if (row.whole) return { short: T().whole, full: null };
  const raw = row.part?.label ?? '';
  const [short, full] = PART_LABELS[raw]?.[langIndex()] ?? [raw];
  return { short, full: full ?? null };
}
const partCell = (row) => {
  const p = partOf(row);
  return p.full ? h('span', { class: 'tipped', tabindex: 0, 'data-tip': p.full, text: p.short }) : p.short;
};
const holderName = (holder) => T().holders[holder.kind] ?? holder.label;
const HOLDER_ORDER = { node: 0, several: 1, none: 2 };

// Numbers and dates follow the language.
const fmtNumber = (n, digits = 0) =>
  new Intl.NumberFormat(T().locale, { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(n);
const ratio = (x) => `${fmtNumber(x, 2)} : 1`;
const dateWords = (iso) =>
  new Intl.DateTimeFormat(T().locale, { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC' }).format(new Date(iso));
const rowStateWord = (row) => T().rowState[row.state] ?? word(row.state);

// Derivation of the survey forms of one row, as marks.ts of the viewer does it.
function formsOf(row) {
  const f = { solid: 0, hollow: 0, cap: false, frame: false, slot: null };
  if (row.kind === 'reach') {
    f.solid = row.taken ?? 0;
    if (row.inSource === null) f.cap = true;
    else f.hollow = Math.max(row.inSource - f.solid, 0);
  } else if (row.state === 'noResult') f.slot = 'x';
  else if (row.state === 'absenceStated') f.slot = 'dash';
  else f.frame = true;
  return f;
}
function surveyKeys(f) {
  const k = [];
  if (f.solid > 0) k.push('taken');
  if (f.hollow > 0) k.push('inSource');
  if (f.cap) k.push('notCounted');
  if (f.frame) k.push('notChecked');
  if (f.slot === 'x') k.push('noResult');
  if (f.slot === 'dash') k.push('absenceStated');
  return k;
}
function stepFor(n) {
  let step = 1;
  while (Math.ceil(n / step) > 100) step *= 10;
  return step;
}

function derive(fixture) {
  const recordsBySource = new Map();
  for (const r of fixture.records) {
    if (!recordsBySource.has(r.source)) recordsBySource.set(r.source, []);
    recordsBySource.get(r.source).push(r);
  }
  const out = [];
  for (const src of fixture.sources) {
    for (const row of src.rows) {
      const forms = formsOf(row);
      const ents = new Set();
      if (row.kind === 'reach') {
        for (const rec of recordsBySource.get(src.key) ?? []) for (const [e] of CONNECTIONS[rec.key] ?? []) ents.add(e);
      } else if (GAP_ENTITY[row.key]) ents.add(GAP_ENTITY[row.key]);
      out.push({
        key: row.key, src, row, forms, survey: surveyKeys(forms), status: row.proof.status,
        producer: row.proof.producerKind, entities: [...ents],
      });
    }
  }
  return { fixture, entries: out, recordsBySource };
}

function matches(entry, key) {
  if (!key) return true;
  if (key.startsWith('entity:')) return entry.entities.some((e) => ENTITIES[e].kind === key.slice(7));
  const group = SIGNS[key].group;
  if (group === 'survey') return entry.survey.includes(key);
  if (group === 'status') return entry.status === key;
  return entry.producer === key;
}
// A rejected row is drawn only while the reader filters for rejected rows (knowledge/design.md, Mark language).
const drawn = (entry) => entry.status !== 'rejected' || state.filter === 'rejected';
// Whether an entry stands in full under the current filter; only such entries take part in the linked highlighting.
const active = (entry) => drawn(entry) && matches(entry, state.filter);

// Tooltips. The legend explains its entries in one line in the band below the bar; every other tooltip floats beside
// its target. Both open on keyboard focus at once and on pointer hover after a pause, close on leave, blur and Escape,
// and hold nothing a task needs (yardstick rule 30).
let tipTimer = 0;
function showTip(target) {
  const text = target.dataset.tip;
  if (!text) return;
  const inLegend = target.closest('#legend');
  const tip = document.getElementById(inLegend ? 'legend-tip' : 'tip');
  tip.textContent = text;
  tip.hidden = false;
  const r = target.getBoundingClientRect();
  if (inLegend) {
    const host = tip.parentElement.getBoundingClientRect();
    const bar = document.getElementById('legend').getBoundingClientRect();
    const left = Math.min(Math.max(0, r.left - host.left), Math.max(0, host.width - tip.offsetWidth));
    tip.style.left = `${left}px`;
    tip.style.top = `${bar.bottom - host.top + 2}px`;
  } else {
    const tw = tip.offsetWidth;
    const x = Math.min(Math.max(8, r.left + r.width / 2 - tw / 2), document.documentElement.clientWidth - tw - 8);
    const below = r.bottom + 8 + tip.offsetHeight < window.innerHeight;
    tip.style.left = `${x + window.scrollX}px`;
    tip.style.top = `${(below ? r.bottom + 8 : r.top - tip.offsetHeight - 8) + window.scrollY}px`;
  }
  target.setAttribute('aria-describedby', tip.id);
}
function hideTips(target) {
  clearTimeout(tipTimer);
  for (const id of ['tip', 'legend-tip']) document.getElementById(id).hidden = true;
  target?.removeAttribute?.('aria-describedby');
}
function wireTips(root) {
  root.addEventListener('pointerover', (e) => {
    const t = e.target.closest?.('[data-tip]');
    if (!t) return;
    clearTimeout(tipTimer);
    // In the legend the hover first highlights; the tooltip follows only if the pointer rests.
    if (t.closest('#legend')) tipTimer = setTimeout(() => showTip(t), TIP_DELAY);
    else showTip(t);
  });
  root.addEventListener('pointerout', (e) => {
    const t = e.target.closest?.('[data-tip]');
    if (!t || t.contains(e.relatedTarget)) return;
    clearTimeout(tipTimer);
    // A mouse click leaves focus on the button without :focus-visible, so the tooltip closes with the pointer.
    if (!t.matches(':focus-visible')) hideTips(t);
  });
  root.addEventListener('focusin', (e) => {
    const t = e.target.closest?.('[data-tip]');
    if (t && t.matches(':focus-visible')) showTip(t);
  });
  root.addEventListener('focusout', (e) => { const t = e.target.closest?.('[data-tip]'); if (t) hideTips(t); });
}

// Legend and filter. Two aligned rows at 1280 px: survey forms with origins, status with the parties. A status the
// data do not hold gets no entry. The count of the pressed entry stands in the band below the bar, under its entry,
// so that pressing does not move the other entries.
function legendGroups() {
  const statuses = ['confirmed', 'confirmedByRule', 'proposal', 'doubted', 'rejected'].filter((k) => entries.some((e) => e.status === k));
  return [
    ['survey', ['taken', 'inSource', 'notCounted', 'notChecked', 'noResult', 'absenceStated']],
    // KI leads its group: it is the origin of most rows, and on a phone the group scrolls sideways.
    ['origin', ['llmAgent', 'person', 'ruleProgram']],
    ['status', statuses],
    ['parties', ENTITY_KEYS.map((k) => `entity:${k}`)],
  ];
}
const LEGEND_KEYS = () => legendGroups().flatMap(([, keys]) => keys);
const keysOf = (e) => LEGEND_KEYS().filter((k) => matches(e, k));
// The legend tooltip is one line: the word and the name of its sign.
const legendTip = (key) => `${cap(word(key))}: ${formName(key)}${key.startsWith('entity:') ? `, ${T().illustration}` : ''}`;

function legendButton(key) {
  const pressed = state.filter === key;
  const entity = key.startsWith('entity:') ? key.slice(7) : null;
  const face = key === 'llmAgent' ? kiSign() : [entity ? entityChip(entity) : sign(key), h('span', { text: cap(word(key)) })];
  return h('button', {
    type: 'button', class: 'entry', 'aria-pressed': pressed ? 'true' : 'false', 'data-key': key, 'data-tip': legendTip(key),
    'aria-describedby': pressed ? 'legend-count' : null,
  }, face);
}
function renderLegend() {
  const bar = document.getElementById('legend');
  const focused = document.activeElement?.closest?.('.entry')?.dataset.key;
  const groups = legendGroups().map(([name, keys]) =>
    h('div', { class: 'legend-group', role: 'group', 'aria-label': T().groups[name] },
      h('span', { class: 'legend-name', 'aria-hidden': 'true', text: T().groups[name] }), keys.map(legendButton)));
  bar.replaceChildren(groups[0], groups[1], h('span', { class: 'legend-break', 'aria-hidden': 'true' }), groups[2], groups[3]);
  const count = document.getElementById('legend-count');
  const pressed = state.filter && bar.querySelector(`[data-key="${CSS.escape(state.filter)}"]`);
  count.hidden = !pressed;
  if (pressed) {
    count.textContent = T().rows(entries.filter((e) => active(e)).length);
    const host = count.parentElement.getBoundingClientRect();
    const r = pressed.getBoundingClientRect();
    count.style.left = `${Math.max(0, r.left - host.left)}px`;
    count.style.top = `${bar.getBoundingClientRect().bottom - host.top + 2}px`;
  }
  const back = focused && bar.querySelector(`[data-key="${CSS.escape(focused)}"]`);
  if (back) back.focus();
}

// The landscape, a 2D stand-in: one quiet floor per holder, one plot per source on it, one column per row.
const CELL = 8;
const PITCH = 9;
const PER_LAYER = 3;
const COL_W = PER_LAYER * PITCH - 1;
const COL_GAP = 14;
const PLOT_MIN = 116;
const PLATE_PAD = 14;
const PLATE_GAP = 18;
const NOMINAL = 8 * PITCH;
const GLYPH = 24;
const LABEL_H = 50;
const TILE_H = 6;
const HOLDER_LABEL = 22;

function columnMarks(f) {
  const step = stepFor(f.solid + f.hollow);
  const marks = [];
  for (const style of ['solid', 'hollow']) {
    const n = f[style];
    for (let i = 0; i < Math.floor(n / step); i += 1) marks.push({ style, weight: step });
    if (n % step) marks.push({ style, weight: n % step });
  }
  return { step, marks };
}
function columnHeight(e) {
  const f = e.forms;
  if (f.frame) return NOMINAL;
  if (f.slot) return 0;
  return Math.ceil(columnMarks(f).marks.length / PER_LAYER) * PITCH + (f.cap ? 6 : 0);
}
function wrapWords(text, maxChars, maxLines) {
  const lines = [];
  let line = '';
  for (const w of text.split(/\s+/)) {
    if ((`${line} ${w}`).trim().length > maxChars && line) { lines.push(line); line = w; } else line = (`${line} ${w}`).trim();
  }
  if (line) lines.push(line);
  if (lines.length <= maxLines) return lines;
  const kept = lines.slice(0, maxLines);
  kept[maxLines - 1] = `${kept[maxLines - 1].replace(/[,.;]?$/, '')} …`;
  return kept;
}

function renderScene() {
  const svgEl = document.getElementById('scene');
  const width = Math.max(300, Math.floor(svgEl.parentElement.clientWidth));
  const { fixture } = data;
  const holders = [...fixture.holders].sort((a, b) =>
    HOLDER_ORDER[a.kind] - HOLDER_ORDER[b.kind] || (a.place ? 0 : 1) - (b.place ? 0 : 1) || (a.place?.lon ?? 0) - (b.place?.lon ?? 0));
  const plates = holders.map((holder) => {
    const plots = fixture.sources.filter((src) => src.holder === holder.key).map((src) => {
      const cols = entries.filter((e) => e.src === src);
      return { src, cols, w: Math.max(cols.length * COL_W + (cols.length - 1) * COL_GAP, PLOT_MIN), h: Math.max(...cols.map(columnHeight)) };
    });
    const lines = [];
    for (const p of plots) {
      const last = lines.at(-1);
      if (last && last.w + PLATE_GAP + p.w <= width - 2 * PLATE_PAD) { last.plots.push(p); last.w += PLATE_GAP + p.w; } else lines.push({ plots: [p], w: p.w });
    }
    for (const l of lines) l.h = Math.max(...l.plots.map((p) => p.h)) + GLYPH + TILE_H + LABEL_H;
    return { holder, lines, w: Math.max(...lines.map((l) => l.w)) + 2 * PLATE_PAD, h: lines.reduce((a, l) => a + l.h, 0) + PLATE_PAD };
  });
  const rows = [];
  for (const p of plates) {
    const last = rows.at(-1);
    if (last && last.w + PLATE_GAP + p.w <= width) { last.plates.push(p); last.w += PLATE_GAP + p.w; } else rows.push({ plates: [p], w: p.w });
  }
  // Each row is stretched to the full width. A plate takes a share of the free width in proportion to its number
  // of columns, so that a plate with one short column does not widen into an empty floor, and each line of a plate
  // hands its share evenly to its plots. Lines with the same index share one height across the row, so that all
  // plates of a row stand on one floor line and heights compare across holders.
  const colCount = (pl) => pl.lines.reduce((a, l) => a + l.plots.reduce((b, p) => b + p.cols.length, 0), 0);
  for (const row of rows) {
    const depth = Math.max(...row.plates.map((p) => p.lines.length));
    for (let i = 0; i < depth; i += 1) {
      const lh = Math.max(...row.plates.map((p) => p.lines[i]?.h ?? 0));
      for (const pl of row.plates) if (pl.lines[i]) pl.lines[i].h = lh;
    }
    for (const pl of row.plates) pl.h = pl.lines.reduce((a, l) => a + l.h, 0) + PLATE_PAD;
    const free = width - row.w;
    const sum = row.plates.reduce((a, p) => a + colCount(p), 0);
    for (const pl of row.plates) {
      pl.w += free * (colCount(pl) / sum);
      for (const line of pl.lines) {
        const spare = pl.w - 2 * PLATE_PAD - line.w;
        for (const plot of line.plots) plot.w += spare / line.plots.length;
        line.w += spare;
      }
    }
  }
  const g = s('g');
  let y = 0;
  for (const row of rows) {
    const rowH = Math.max(...row.plates.map((p) => p.h));
    let x = 0;
    for (const pl of row.plates) { g.append(drawPlate(pl, x, y + HOLDER_LABEL, rowH)); x += pl.w + PLATE_GAP; }
    y += HOLDER_LABEL + rowH + PLATE_GAP;
  }
  y -= PLATE_GAP;
  svgEl.setAttribute('viewBox', `0 0 ${width} ${y}`);
  svgEl.setAttribute('width', width);
  svgEl.setAttribute('height', y);
  svgEl.replaceChildren(g);
}

function drawPlate(pl, x0, y0, rowH) {
  const g = s('g', { class: `plate plate-${pl.holder.kind}` });
  g.append(s('rect', { class: 'plate-floor', x: x0, y: y0, width: pl.w, height: rowH, rx: 2 }));
  g.append(s('text', { class: 'plate-label', x: x0 + 1, y: y0 - 7, text: cap(holderName(pl.holder)) }));
  let y = y0 + PLATE_PAD / 2;
  for (const line of pl.lines) {
    let x = x0 + PLATE_PAD;
    const floor = y + line.h - LABEL_H;
    for (const plot of line.plots) { g.append(drawPlot(plot, x, floor)); x += plot.w + PLATE_GAP; }
    y += line.h;
  }
  return g;
}

function drawPlot(plot, x0, floor) {
  const { src, cols } = plot;
  const selected = state.selected === src.key;
  const anyMatch = cols.some(active);
  const g = s('g', {
    class: `plot${selected ? ' is-selected' : ''}${anyMatch ? '' : ' is-dimmed'}`, tabindex: 0, role: 'button',
    'aria-pressed': selected ? 'true' : 'false', 'data-source': src.key,
    'aria-label': `${src.title}, ${cols.map((e) => rowStateWord(e.row)).join(', ')}`,
  });
  const top = floor - plot.h - GLYPH;
  g.append(s('rect', { class: 'plot-hit', x: x0 - 6, y: top - 4, width: plot.w + 12, height: floor - top + LABEL_H - 4, rx: 3 }));
  const inner = cols.length * COL_W + (cols.length - 1) * COL_GAP;
  let x = x0 + (plot.w - inner) / 2;
  for (const e of cols) { g.append(drawColumn(e, x, floor)); x += COL_W + COL_GAP; }
  const steps = stepsOf(cols);
  const lines = wrapWords(src.title, Math.floor(Math.min(plot.w, 190) / 6.4), steps.length ? 2 : 3);
  g.append(s('text', { class: 'plot-label', x: x0 + plot.w / 2, y: floor + TILE_H + 15 },
    lines.map((l, i) => s('tspan', { x: x0 + plot.w / 2, dy: i ? 14 : 0, text: l })),
    steps.length ? s('tspan', { class: 'plot-step', x: x0 + plot.w / 2, dy: 14, text: `${steps.map((st) => fmtNumber(st)).join(` ${T().or} `)} ${T().perMark}` }) : null));
  return g;
}
// The steps above one that the columns of a plot use, shown under its title.
function stepsOf(cols) {
  return [...new Set(cols.filter((e) => !e.forms.frame && !e.forms.slot)
    .map((e) => stepFor(e.forms.solid + e.forms.hollow)).filter((st) => st > 1))];
}

const TEXTURE = { confirmed: 't-confirmed', confirmedByRule: 't-confirmed', proposal: 't-proposal', doubted: 't-doubted', rejected: 't-rejected' };
function drawColumn(e, x0, floor) {
  // data-keys names every legend entry the column answers to, for the linked highlighting; a column that is not
  // drawn answers to none.
  const g = s('g', {
    class: `column${matches(e, state.filter) ? '' : ' is-dimmed'}`, 'data-row': e.key, 'data-keys': drawn(e) ? keysOf(e).join(' ') : '',
  });
  if (!drawn(e)) return g;
  const f = e.forms;
  // The tile under every column shows the status texture, so status reads even where no solid mark stands.
  g.append(s('rect', { class: `tile ${TEXTURE[e.status]}`, x: x0 - 3, y: floor, width: COL_W + 6, height: TILE_H }));
  let top = floor;
  if (f.slot) {
    g.append(path('g-line', `M${x0} ${floor - 9}V${floor - 1}H${x0 + COL_W}V${floor - 9}`));
    g.append(f.slot === 'x'
      ? path('g-line', `M${x0 + 8} ${floor - 7.5}L${x0 + COL_W - 8} ${floor - 3}M${x0 + 8} ${floor - 3}L${x0 + COL_W - 8} ${floor - 7.5}`)
      : path('g-line', `M${x0 + 6} ${floor - 5}H${x0 + COL_W - 6}`));
    top = floor - 10;
  } else if (f.frame) {
    top = floor - NOMINAL;
    g.append(s('rect', { class: 'g-wire', x: x0, y: top, width: COL_W, height: NOMINAL }));
    g.append(path('g-wire', `M${x0} ${top}L${x0 + COL_W} ${floor}M${x0 + COL_W} ${top}L${x0} ${floor}`));
  } else {
    const { marks, step } = columnMarks(f);
    marks.forEach((mk, i) => {
      const layer = Math.floor(i / PER_LAYER);
      const cx = x0 + (i % PER_LAYER) * PITCH;
      // A remainder below the step is one smaller mark whose area stays proportional to its entries.
      const side = mk.weight === step ? CELL : Math.max(4, CELL * Math.sqrt(mk.weight / step));
      const cy = floor - (layer + 1) * PITCH + 1 + (CELL - side);
      const cls = mk.style === 'solid' ? 'mark g-solid' : `mark g-hollow${e.status === 'rejected' ? ' is-rejected' : ''}`;
      g.append(s('rect', { class: cls, x: cx, y: cy, width: side, height: side }));
    });
    top = floor - Math.ceil(marks.length / PER_LAYER) * PITCH;
    if (f.cap) { g.append(path('g-cap', `M${x0 + 1} ${top - 3}H${x0 + COL_W - 1}`)); top -= 6; }
  }
  g.append(drawGlyph(e, x0 + COL_W / 2, top - 12));
  // A transparent target over the whole column, so that hovering anywhere on it highlights its entries.
  g.append(s('rect', { class: 'column-hit', x: x0 - 3, y: top - 22, width: COL_W + 6, height: floor - top + 22 + TILE_H }));
  return g;
}
// Producer glyph above the column, with the question mark of a doubted row beside it. The KI sparkle stands here
// without its word, under the legend that pairs them.
function drawGlyph(e, cx, cy) {
  const g = s('g', { class: 'glyph', transform: `translate(${cx - 7} ${cy - 7}) scale(0.875)` });
  g.append(...[SIGNS[e.producer].draw()].flat());
  if (e.status === 'doubted') g.append(s('g', { transform: 'translate(15 0)' }, bigQuery()));
  return g;
}

// Table. One group per source, its title as group row, one row per row of the survey. Every sign stands with its
// word; the origin most rows share stands once in the column head, and a row names its origin only where it differs.
// The parties of a source stand in its detail, with name and role, and not again as a column here: with their words
// beside the signs the column would push the table beyond its width at 1280 px, and the detail shows them anyway.
function producerFace(kind) {
  return kind === 'llmAgent' ? kiSign() : signed(sign(kind), kind, cap(word(kind)));
}
function renderTable() {
  const table = document.getElementById('rows');
  const tally = new Map();
  for (const e of entries) tally.set(e.producer, (tally.get(e.producer) ?? 0) + 1);
  const dominant = [...tally].sort((a, b) => b[1] - a[1])[0][0];
  document.getElementById('head-producer').replaceChildren(T().colOrigin, ' ',
    dominant === 'llmAgent' ? kiSign() : h('span', { text: word(dominant) }), T().otherwiseMarked);
  const bodies = data.fixture.sources.map((src) => {
    const cols = entries.filter((e) => e.src === src);
    const holder = data.fixture.holders.find((x) => x.key === src.holder);
    const selected = state.selected === src.key;
    const head = h('tr', { class: `group${cols.some(active) ? '' : ' is-dimmed'}` },
      h('th', { scope: 'rowgroup', colspan: 6 },
        h('button', { type: 'button', class: 'source-link', 'data-source': src.key, 'aria-pressed': selected ? 'true' : 'false', text: src.title }),
        h('span', { class: 'group-holder', text: holderName(holder) })));
    const body = cols.map((e) => {
      const row = e.row;
      const surveySigns = h('span', { class: 'signs' }, e.survey.map((k) => sign(k)));
      return h('tr', { class: active(e) ? null : 'is-dimmed', 'data-row': e.key, 'data-keys': drawn(e) ? keysOf(e).join(' ') : '' },
        h('td', { class: 'part' }, partCell(row)),
        h('td', {}, signed(surveySigns, e.survey.at(-1), cap(rowStateWord(row)))),
        h('td', { class: 'num', text: row.taken === null ? '' : fmtNumber(row.taken) }),
        h('td', { class: 'num', text: row.inSource === null ? '' : fmtNumber(row.inSource) }),
        h('td', {}, signed(sign(e.status), e.status, cap(word(e.status)))),
        h('td', {}, e.producer === dominant ? null : producerFace(e.producer)));
    });
    return h('tbody', { class: selected ? 'is-selected' : null }, head, body);
  });
  table.querySelectorAll('tbody').forEach((b) => b.remove());
  table.append(...bodies);
}

// Detail. Only what the table row does not show: the producer by name, who decided which row and when, the
// participants of the source and its records. Part and status stand in the row and are not repeated here.
function renderDetail() {
  const panel = document.getElementById('detail');
  const src = data.fixture.sources.find((x) => x.key === state.selected);
  if (!src) {
    panel.replaceChildren(h('p', { class: 'quiet', text: T().detailEmpty }));
    return;
  }
  const producers = Object.fromEntries(data.fixture.producers.map((p) => [p.key, p]));
  const rows = src.rows.filter((row) => row.proof.status !== 'rejected' || state.filter === 'rejected');
  const producerLines = [...new Set(rows.map((row) => row.proof.producer))].map((k) => {
    const p = producers[k];
    const face = p.kind === 'llmAgent' ? kiSign() : [sign(p.kind), h('span', { text: word(p.kind) })];
    return h('p', { class: 'by' }, h('span', { class: 'quiet', text: T().producedBy }), face, p.label ? datum(p.label) : null);
  });
  // Decisions per person who decided, each row with its date. The part identifies the row.
  const deciders = new Map();
  for (const row of rows) {
    const d = row.proof.decision;
    if (!d) continue;
    if (!deciders.has(d.by)) deciders.set(d.by, []);
    deciders.get(d.by).push([partOf(row).short, dateWords(d.on)]);
  }
  const decisions = [...deciders].map(([by, items]) => h('div', { class: 'decisions' },
    h('p', { class: 'by' }, h('span', { class: 'quiet', text: T().decidedBy }), datum(by)),
    h('ul', {}, items.map(([part, day]) => h('li', {}, h('span', { text: part }), h('span', { class: 'quiet', text: day }))))));
  const records = data.recordsBySource.get(src.key) ?? [];
  const kinds = new Set(rows.map((row) => row.proof.producerKind));
  const oneOrigin = kinds.size === 1 ? [...kinds][0] : null;
  const people = new Map();
  for (const r of records) for (const [k, role] of CONNECTIONS[r.key] ?? []) if (!people.has(k)) people.set(k, role);
  const participants = people.size
    ? h('div', { class: 'participants' },
      h('p', { class: 'detail-label' }, T().colParties, h('span', { class: 'illustration', text: T().illustration })),
      h('ul', { class: 'chip-list' }, [...people].map(([k, role]) => {
        const kind = ENTITIES[k].kind;
        return h('li', {}, signed(entityChip(kind), `entity:${kind}`, entityLabel(k)),
          h('span', { class: 'quiet', text: ROLE_WORDS[role][langIndex()] }));
      })))
    : null;
  const recordList = records.length
    ? h('div', { class: 'records' },
      h('p', { class: 'detail-label', text: T().records(records.length) }),
      // A record names its origin only where it differs from the one origin the producer line already names.
      h('ul', {}, records.map((r) => h('li', { class: 'record' },
        oneOrigin === r.proof.producerKind ? null : producerFace(r.proof.producerKind),
        h('span', { class: 'record-label', translate: 'no', text: r.label })))))
    : h('p', { class: 'quiet', text: T().noRecords });
  panel.replaceChildren(
    h('div', { class: 'detail-head' },
      h('p', { class: 'detail-title', text: src.title }),
      h('button', { type: 'button', class: 'close', 'aria-label': T().closeDetail, 'data-tip': T().closeDetail },
        s('svg', { class: 'sign', viewBox: '0 0 16 16', 'aria-hidden': 'true', focusable: 'false' }, path('g-line', 'M4 4 12 12M12 4 4 12')))),
    ...producerLines, ...decisions, participants, recordList);
}

// Roles and specimens. The role list is one line per role, sign and word, the signs in one column, the group name
// leading, in the group order of the legend. Selecting a role shows its specimen beside the list: the sign, the word,
// the model concept where it differs, the definition where the model gives one in the current language, the value
// per mode with its measured contrast, and one right and one wrong use.
const ex = (...parts) => h('span', { class: 'ex' }, parts);
const dot = (kind) => h('span', { class: `dot dot-${kind}` });
const flatPlate = (cls) => s('svg', { class: 'sign', viewBox: '0 0 16 16', 'aria-hidden': 'true' }, s('rect', { class: cls, x: 1.75, y: 4.5, width: 12.5, height: 7 }));
const filled = (cls, shape) => s('svg', { class: 'sign', viewBox: '0 0 16 16', 'aria-hidden': 'true' }, shape === 'circle'
  ? s('circle', { class: cls, cx: 8, cy: 8, r: 5.6 }) : s('rect', { class: cls, x: 3, y: 3, width: 10, height: 10 }));

// The right and the wrong use of every role: example and caption per language. Examples name sources of the fixture.
function uses(key) {
  const de = state.lang === 'de';
  const L = (a, b) => (de ? a : b);
  const U = {
    taken: [[ex(sign('taken'), `Katalog Nachlass Anna Beispiel, 54 ${L('übernommen', 'taken')}`), L('Jede volle Marke zählt Einträge, die die Erhebung übernommen hat.', 'Each solid mark counts entries the survey took.')],
      [ex(flatPlate('wrong-place'), `54 ${L('übernommen', 'taken')}`), L('Ein grüner Farbton für übernommen fällt mit dem Farbton des Orts zusammen.', 'A green hue for taken coincides with the hue of places.')]],
    inSource: [[ex(sign('inSource'), `Bilddatenbank der Musterbibliothek, ${fmtNumber(211000)} ${L('in der Quelle', 'in the source')}`), L('Hohle Marken zählen, was nur die Quelle enthält.', 'Hollow marks count what only the source holds.')],
      [ex(h('span', { class: 'zero', text: fmtNumber(211242) }), L('Einträge', 'entries')), L('Eine einzige Summe verdeckt, wie viel davon die Erhebung tatsächlich hat.', 'A single total hides how much of it the survey actually has.')]],
    notCounted: [[ex(sign('notCounted'), 'Briefwechsel Beispiel und Muster. Edition'), L('Die gepunktete Kappe steht dort, wo niemand den Umfang der Quelle gezählt hat.', 'The dotted cap stands where nobody counted the extent of the source.')],
      [ex(h('span', { class: 'zero', text: L('4 von 4', '4 of 4') }), 'Briefwechsel Beispiel und Muster. Edition'), L('Ohne Kappe liest sich die Zahl der übernommenen Einträge als ganzer Umfang.', 'Without the cap, the number of entries taken reads as the full extent.')]],
    notChecked: [[ex(sign('notChecked'), 'Pfarrarchiv Musterdorf'), L('Das Drahtgitter hat eine feste Höhe, weil niemand die Quelle angesehen hat.', 'The wireframe has a fixed height, because nobody looked at the source.')],
      [ex(sign('taken'), 'Pfarrarchiv Musterdorf'), L('Eine gefüllte Säule täuscht einen Bestand vor, den niemand angesehen hat.', 'A filled column suggests holdings nobody looked at.')]],
    noResult: [[ex(sign('noResult'), 'Kulturportal Musterland, Anna Beispiel'), L('Der Bodenschlitz mit Kreuz hat keine eigene Höhe und zeigt eine Suche ohne Treffer.', 'The floor slot with a cross has no height of its own and shows a search without result.')],
      [ex(h('span', { class: 'zero', text: '0' }), 'Kulturportal Musterland, Anna Beispiel'), L('Eine Null behauptet eine Zählung, wo eine Suche nichts gefunden hat.', 'A zero claims a count where a search found nothing.')]],
    absenceStated: [[ex(sign('absenceStated'), `Katalog Nachlass Anna Beispiel, ${L('Brief', 'letter')}`), L('Der Bodenschlitz mit Strich zeigt, dass die Quelle das Fehlen selbst angibt.', 'The floor slot with a dash shows that the source itself states the absence.')],
      [ex(sign('noResult'), `Katalog Nachlass Anna Beispiel, ${L('Brief', 'letter')}`), L('Mit dem Kreuz der erfolglosen Suche geht verloren, dass die Quelle selbst Auskunft gibt.', 'With the cross of a failed search, the statement of the source is lost.')]],
    confirmed: [[ex(sign('confirmed'), 'Inventar des Museums Musterstadt, Band 2'), L('Die volle Platte zeigt eine Angabe, die eine Person als gültig entschieden hat.', 'The solid plate shows a statement a person decided holds.')],
      [ex(flatPlate('wrong-place'), 'Inventar des Museums Musterstadt, Band 2'), L('Grün als Farbe für eine gültige Angabe gäbe dem Farbton des Orts eine zweite Bedeutung.', 'Green for a valid statement would give the hue of places a second meaning.')]],
    confirmedByRule: [[ex(sign('confirmedByRule'), 'Bilddatenbank der Musterbibliothek'), L('Die Aussparung zeigt, dass eine geprüfte Regel die Angabe bestätigt hat und keine Person.', 'The notch shows that a checked rule confirmed the statement, not a person.')],
      [ex(sign('confirmed'), 'Bilddatenbank der Musterbibliothek'), L('Ohne Aussparung liest sich die Regel als Entscheidung einer Person.', 'Without the notch, the rule reads as the decision of a person.')]],
    proposal: [[ex(sign('proposal'), 'Kulturportal Musterland'), L('Die schraffierte Platte zeigt eine Angabe, über die noch niemand entschieden hat.', 'The hatched plate shows a statement nobody has decided on yet.')],
      [ex(flatPlate('wrong-family'), 'Kulturportal Musterland'), L('Gelb als Warnfarbe wertet einen offenen Vorschlag ab und belegt den Farbton der Familie.', 'Yellow as a warning colour devalues an open proposal and takes the hue of families.')]],
    doubted: [[ex(sign('doubted'), 'Gesamtverzeichnis der Briefe in Musterland'), L('Lichte Schraffur und Fragezeichen zeigen einen begründeten Zweifel.', 'Light hatching and a question mark show a reasoned doubt.')],
      [ex(sign('proposal'), 'Gesamtverzeichnis der Briefe in Musterland'), L('Ohne Fragezeichen gleicht eine bezweifelte Angabe einem Vorschlag.', 'Without the question mark, a doubted statement looks like a proposal.')]],
    rejected: [[ex(sign('rejected'), 'Gesamtverzeichnis, Carl Muster'), L('Die gestrichelte Platte erscheint nur, solange der Filter verworfen gedrückt ist.', 'The dashed plate appears only while the filter rejected is pressed.')],
      [ex(flatPlate('wrong-error'), 'Gesamtverzeichnis, Carl Muster'), L('Rot ist der Fehlermeldung vorbehalten, und eine verworfene Angabe ist eine Entscheidung.', 'Red is reserved for error messages, and a rejected statement is a decision.')]],
    person: [[ex(sign('person'), datum('Archivist, Stadtarchiv Musterstadt')), L(`Die Rolle ${cap(word('person'))} erscheint mit Funktion und Institution, ohne Namen.`, `The role ${cap(word('person'))} appears with function and institution, without a name.`)],
      [ex(filled('wrong-person', 'circle'), datum('Archivist, Stadtarchiv Musterstadt')), L(`Im Farbton der Person vermischt sich die Rolle ${cap(word('person'))} mit den Personen der Quellen.`, `In the hue of persons, the role ${cap(word('person'))} merges with the persons of the sources.`)]],
    ruleProgram: [[ex(sign('ruleProgram'), 'Bilddatenbank der Musterbibliothek'), L('Das Quadrat steht für ein Programm, hier einen Parser, der den Umfang der Datenbank ableitet.', 'The square stands for a program, here a parser that derives the extent of the database.')],
      [ex(filled('wrong-ink', 'square'), 'Bilddatenbank der Musterbibliothek'), L('Ein gefülltes Quadrat liest sich als Fläche eines Status.', 'A filled square reads as the plate of a status.')]],
    llmAgent: [[ex(kiSign(), L('2/3. Zeitungsausschnitt über einen Vortrag von Carl Muster', '2/3. Newspaper clipping on a lecture by Carl Muster')), L('Der Funken markiert nur Inhalte, die ein Large Language Model (LLM) erzeugt hat. Funken und Wort stehen in Legende, Tabellenkopf und Detail zusammen, in der Grafik steht der Funken allein unter der Legende.', 'The sparkle marks only content a large language model (LLM) produced. Sparkle and word stand together in the legend, the table head and the detail, while in the figure the sparkle stands alone under the legend.')],
      [ex(h('span', { class: 'wrong-button' }, sign('llmAgent'), L('Zusammenfassen', 'Summarise'))), L('Auf einem Knopf, der eine KI-Aktion startet, bezeichnet der Funken eine Funktion und verliert seine Bedeutung als Herkunft.', 'On a button that starts an AI action, the sparkle names a function and loses its meaning as origin.')]],
    'entity:person': [[ex(entityChip('person'), 'Anna Beispiel'), L('Das Zeichen steht im Farbton auf seiner Tönung, der Name in Textfarbe.', 'The sign stands in its hue on its tint, the name in text colour.')],
      [ex(dot('person'), 'Anna Beispiel'), L('Ein Farbpunkt ohne Zeichen lässt sich nur mit der Legende deuten.', 'A dot of colour without a sign can be read only with the legend.')]],
    'entity:family': [[ex(entityChip('family'), 'Familie Beispiel'), L('Die Familie ist eine eigene Art, weil sie Verwahrerin und Bestandsbildnerin sein kann.', 'The family is a kind of its own, because it can be holder and creator.')],
      [ex(h('span', { class: 'chip chip-person' }, signSvg(ENTITY_SIGNS.family, 'entity entity-person', '')), 'Familie Beispiel'), L('Im Farbton der Person verschwimmt die Unterscheidung des Datenmodells.', 'In the hue of persons, the distinction of the data model blurs.')]],
    'entity:body': [[ex(entityChip('body'), 'Stadtarchiv Musterstadt'), L('Die Körperschaft erscheint als Verwahrer und als Beteiligte im Detail.', 'The corporate body appears as holder and as party in the detail.')],
      [ex(h('span', { class: 'wrong-word-body', text: 'Stadtarchiv Musterstadt' })), L('Ein farbiger Name verliert Kontrast, der Farbton gehört dem Zeichen.', 'A coloured name loses contrast, and the hue belongs to the sign.')]],
    'entity:place': [[ex(entityChip('place'), 'Musterstadt'), L('Der Ort erscheint im Detail als Ziel einer Verbindung.', 'The place appears in the detail as the target of a connection.')],
      [ex(h('span', { class: 'wrong-floor' }), 'Stadtarchiv Musterstadt'), L('Eine eingefärbte Bodenfläche konkurriert mit Status und Erhebung.', 'A tinted floor competes with status and survey.')]],
    'entity:subject': [[ex(entityChip('subject'), 'Admonitio Mustermundi'), L('Die Sache bezeichnet ein Werk oder Thema, von dem ein Nachweis handelt.', 'The subject names a work or topic a record is about.')],
      [ex(h('span', { class: 'wrong-hover', text: 'Katalog Nachlass Anna Beispiel' })), L('Rosa als Hervorhebung beim Überfahren gibt einem Datenfarbton eine Bedienrolle.', 'Pink as a hover highlight gives a data hue a role in operation.')]],
    accent: [[ex(h('span', { class: 'entry entry-sample' }, sign('proposal'), h('span', { text: cap(word('proposal')) }))), L('Der Akzent markiert den gedrückten Eintrag der Legende.', 'The accent marks the pressed entry of the legend.')],
      [ex(h('span', { class: 'wrong-accent', text: 'Musterbibliothek' })), L('Ein Verwahrer in Blau wirkt anklickbar.', 'A holder in blue looks clickable.')]],
    error: [[ex(h('span', { class: 'error-sample', text: L('Die Beispieldaten ließen sich nicht laden.', 'The example data could not be loaded.') })), L('Die Fehlermeldung steht als ein Satz an der Stelle, die nicht laden konnte.', 'The error message is one sentence at the place that failed to load.')],
      [ex(sign('notChecked'), h('span', { class: 'error-sample', text: 'Pfarrarchiv Musterdorf' })), L('Rot an einer Lücke macht aus einem Stand der Erhebung einen Fehler.', 'Red on a gap turns a state of the survey into an error.')]],
  };
  return U[key];
}

// The role list follows the group order of the legend and adds the roles of the interface.
const ROLE_GROUPS = () => [
  ['survey', ['taken', 'inSource', 'notCounted', 'notChecked', 'noResult', 'absenceStated']],
  ['origin', ['llmAgent', 'person', 'ruleProgram']],
  ['status', ['confirmed', 'confirmedByRule', 'proposal', 'doubted', 'rejected']],
  ['parties', ENTITY_KEYS.map((k) => `entity:${k}`)],
  ['ui', ['accent']],
  ['feedback', ['error']],
];
function roleDef(key) {
  if (key.startsWith('entity:')) {
    const k = key.slice(7);
    return { ...ENTITY_SIGNS[k], ink: `entity.${k}`, tint: `entity.${k}-tint`, kind: k };
  }
  return SIGNS[key] ?? UI_ROLES[key];
}
function roleFace(key) {
  const def = roleDef(key);
  if (def.kind) return [entityChip(def.kind), h('span', { text: cap(word(key)) })];
  if (UI_ROLES[key]) return [h('span', { class: `swatch swatch-${key}` }), h('span', { text: cap(word(key)) })];
  return [sign(key), h('span', { text: cap(word(key)) })];
}
function renderRoleList() {
  const host = document.getElementById('role-list');
  host.replaceChildren(...ROLE_GROUPS().map(([name, keys]) => {
    const id = `rg-${name}`;
    return h('div', { class: 'role-group' },
      h('p', { class: 'role-group-name', id, text: T().groups[name] }),
      h('ul', { 'aria-labelledby': id }, keys.map((k) => h('li', {}, h('button', {
        type: 'button', class: 'role', 'aria-pressed': state.role === k ? 'true' : 'false', 'data-role': k,
      }, roleFace(k))))));
  }));
}

function valueLines(def) {
  // Each line: what is measured, its value and contrast in light and dark mode.
  const lines = [];
  const add = (label, rolePath, surface) => {
    lines.push(h('tr', {}, h('th', { scope: 'row', text: label }),
      ['light', 'dark'].map((m) => {
        const r = measured.modes[m].roles[rolePath];
        const c = r.against[surface]?.ratio;
        return h('td', {}, h('span', { class: 'swatch', style: `background:${r.value}` }), h('span', { class: 'value', text: r.value }),
          c ? h('span', { class: 'ratio', text: ratio(c) }) : null);
      })));
  };
  if (def.kind) {
    add(T().signOnGround, def.ink, 'surface.ground');
    add(T().signOnTint, def.ink, def.tint);
  } else if (def.text) {
    add(T().signOnGround, def.ink, 'surface.ground');
    add(T().signOnPlate, def.ink, 'surface.plate');
    add(T().kiWordOnGround, def.text, 'surface.ground');
  } else if (def.soft) {
    add(T().wordOnGround, def.ink, 'surface.ground');
    add(T().wordOnSoft, def.ink, def.soft);
  } else if (UI_ROLES[state.role]) {
    add(T().wordOnGround, def.ink, 'surface.ground');
  } else {
    add(def.ink === 'text.muted' ? T().mutedOnGround : T().inkOnGround, def.ink, 'surface.ground');
  }
  return h('table', { class: 'values' },
    h('thead', {}, h('tr', {}, h('td', {}), h('th', { scope: 'col', text: T().light }), h('th', { scope: 'col', text: T().darkMode }))),
    h('tbody', {}, lines));
}
function renderSpecimen() {
  const key = state.role;
  const def = roleDef(key);
  let big;
  if (key === 'llmAgent') big = h('span', { class: 'big-ki' }, sign('llmAgent'), h('span', { class: 'ki-word', text: T().ki }));
  else if (def.kind) big = h('span', { class: `chip chip-${def.kind}` }, entitySign(def.kind));
  else if (UI_ROLES[key]) big = h('span', { class: `swatch swatch-${key}` });
  else big = sign(key);
  const [right, wrong] = uses(key);
  const m = modelEntry(key);
  const modelLabel = m && m.label[state.lang] !== m.word[state.lang] ? m.label[state.lang] : null;
  const d = definition(key);
  const use = (verdict, [example, caption]) => h('div', { class: 'use' },
    h('p', { class: 'verdict', text: verdict }), example, h('p', { class: 'caption', text: caption }));
  document.getElementById('specimen').replaceChildren(...[
    h('div', { class: 'spec-head' }, h('span', { class: 'spec-sign' }, big), h('p', { class: 'spec-word', text: cap(word(key)) })),
    modelLabel ? h('p', { class: 'spec-definition', text: `${T().modelLabel} ${modelLabel}` }) : null,
    d ? h('p', { class: 'spec-definition', text: d }) : null,
    valueLines(def),
    h('div', { class: 'uses' }, use(T().right, right), use(T().wrong, wrong)),
  ].filter(Boolean));
}

// Perception check. The signs of every hue role drawn in the colours design/tokens.py simulated, with the smallest
// distance between two of them per kind of vision, for the mode shown.
const PATH_KEYS = {
  'entity.person': 'entity:person', 'entity.family': 'entity:family', 'entity.body': 'entity:body', 'entity.place': 'entity:place',
  'entity.subject': 'entity:subject', 'provenance.ai-generated': 'llmAgent', 'feedback.error': 'error',
};
function renderPerception() {
  const per = measured.modes[state.mode].perception;
  const scored = new Set(measured.method.scored);
  const tbody = document.querySelector('#vision tbody');
  tbody.replaceChildren(...Object.entries(per).map(([vision, p]) => {
    const marks = measured.method.set.map((rolePath) => {
      const label = `${word(PATH_KEYS[rolePath])} ${T().under} ${T().vision[vision]}`;
      let svg;
      if (rolePath.startsWith('entity.')) svg = signSvg(ENTITY_SIGNS[rolePath.slice(7)], '', label);
      else if (rolePath === 'feedback.error') svg = s('svg', { class: 'sign', viewBox: '0 0 16 16', role: 'img', 'aria-label': label }, s('rect', { x: 2, y: 2, width: 12, height: 12, rx: 2 }));
      else svg = s('svg', { class: 'sign', viewBox: '0 0 16 16', role: 'img', 'aria-label': label }, s('path', { d: SPARKLE }));
      svg.style.fill = p.simulated[rolePath]; // data-driven value from measurements.json
      return svg;
    });
    return h('tr', {},
      h('th', { scope: 'row', text: cap(T().vision[vision]) }),
      h('td', {}, h('span', { class: 'sim-marks' }, marks)),
      h('td', { class: 'num', text: fmtNumber(p.minDistance, 1) }),
      h('td', { class: 'num', text: scored.has(vision) ? fmtNumber(measured.method.distanceFloor) : T().none }),
      h('td', { text: cap(p.closestPair.map((x) => word(PATH_KEYS[x])).join(` ${T().and} `)) }),
      h('td', { class: 'quiet', text: scored.has(vision) ? T().chosen : T().measuredOnly }));
  }));
}

// Implementation annex: every colour role with its values and its alias chain, then every glyph and texture role
// with its concept in the model, then the roles outside the model and the roles the Findbuch does not use.
function renderAnnex() {
  document.getElementById('annex-lead').textContent = T().annexLead;
  const tbody = document.querySelector('#annex tbody');
  const light = measured.modes.light.roles;
  const dark = measured.modes.dark.roles;
  const cell = (r) => h('td', {}, h('span', { class: 'swatch', style: `background:${r.value}` }), h('code', { text: r.value }),
    r.against['surface.ground'] ? h('span', { class: 'ratio', text: ratio(r.against['surface.ground'].ratio) }) : null);
  const colourRows = Object.keys(light).map((p) => h('tr', {},
    h('td', {}, h('code', { text: p })),
    cell(light[p]), cell(dark[p]),
    h('td', { class: 'chain' }, h('code', { text: [...light[p].chain, ...light[p].usedBy].join(' → ') }))));
  const concept = (role) => {
    const m = labels.roles[role];
    return m ? h('code', { text: m.curie }) : h('span', { class: 'quiet', text: T().notInModel });
  };
  const glyphRows = [
    ...Object.entries(SIGNS),
    ...ENTITY_KEYS.map((k) => [`entity:${k}`, ENTITY_SIGNS[k]]),
  ].flatMap(([key, d]) => {
    const face = key.startsWith('entity:') ? entityChip(key.slice(7)) : sign(key);
    const rows = [h('tr', {}, h('td', {}, h('code', { text: d.role })), h('td', {}, face),
      h('td', { text: `${cap(word(key))}, ${formName(key)}` }), h('td', {}, concept(d.role)))];
    if (d.alias) rows.push(h('tr', {}, h('td', {}, h('code', { text: d.alias })), h('td', {}), h('td', { text: `${T().aliasOf} ${d.role}` }), h('td', {})));
    return rows;
  });
  const reasonRows = (dict) => Object.entries(dict).map(([role, reason]) =>
    h('tr', {}, h('td', {}, h('code', { text: role })), h('td', { colspan: 3, class: 'reason', text: cap(reason[state.lang]) })));
  const head = (text) => h('tr', { class: 'annex-break' }, h('th', { scope: 'rowgroup', colspan: 4, text }));
  tbody.replaceChildren(...colourRows,
    head(T().glyphHead), ...glyphRows,
    head(T().notInModelHead), ...reasonRows(labels.notInModel),
    head(T().unusedHead), ...reasonRows(labels.unused));
}

// Linked highlighting. Hovering or focusing a legend entry brings its marks and table rows forward; hovering a column
// or keyboard focus on a plot brings its legend entries and table rows forward. Only what stands in full under the
// filter takes part, so a preview never lifts anything above the filter state. It only adds classes, so leaving
// restores the pressed filter state exactly.
let previewTimer = 0;
let quietFocus = false;
const ITEMS = '#scene .column, #rows tbody tr[data-row]';
function clearPreview() {
  clearTimeout(previewTimer);
  for (const el of document.querySelectorAll('.previewing')) el.classList.remove('previewing');
  for (const el of document.querySelectorAll('.is-lit')) el.classList.remove('is-lit');
}
function schedulePreview(fn) {
  clearTimeout(previewTimer);
  previewTimer = setTimeout(() => { clearPreview(); fn(); }, PREVIEW_DELAY);
}
function light(items, legendKeys) {
  if (!items.length) return;
  for (const id of legendKeys ? ['scene', 'rows', 'legend'] : ['scene', 'rows']) document.getElementById(id).classList.add('previewing');
  for (const el of items) el.classList.add('is-lit');
  if (legendKeys) for (const b of document.querySelectorAll('#legend .entry')) if (legendKeys.has(b.dataset.key)) b.classList.add('is-lit');
}
function previewKey(key) {
  light([...document.querySelectorAll(ITEMS)].filter((el) => el.dataset.keys.split(' ').includes(key) && !el.classList.contains('is-dimmed')));
}
function previewRows(rowKeys) {
  const items = [...document.querySelectorAll(ITEMS)].filter((el) => rowKeys.includes(el.dataset.row) && el.dataset.keys && !el.classList.contains('is-dimmed'));
  light(items, new Set(items.flatMap((el) => el.dataset.keys.split(' '))));
}
// After the pointer leaves, the element that holds keyboard focus keeps its preview.
function restoreFocusPreview() {
  clearPreview();
  const el = document.activeElement;
  if (!el?.matches?.(':focus-visible')) return;
  if (el.matches('#legend .entry')) previewKey(el.dataset.key);
  else if (el.matches('#scene .plot')) previewRows([...el.querySelectorAll('.column')].map((c) => c.dataset.row));
}
function wirePreview() {
  const legend = document.getElementById('legend');
  const scene = document.getElementById('scene');
  legend.addEventListener('pointerover', (e) => { const b = e.target.closest?.('.entry'); if (b) schedulePreview(() => previewKey(b.dataset.key)); });
  legend.addEventListener('focusin', (e) => {
    const b = e.target.closest?.('.entry');
    if (b && b.matches(':focus-visible')) schedulePreview(() => previewKey(b.dataset.key));
  });
  legend.addEventListener('pointerleave', restoreFocusPreview);
  legend.addEventListener('focusout', clearPreview);
  scene.addEventListener('pointerover', (e) => {
    const c = e.target.closest?.('.column');
    if (c) schedulePreview(() => previewRows([c.dataset.row]));
    else schedulePreview(restoreFocusPreview);
  });
  scene.addEventListener('pointerleave', restoreFocusPreview);
  scene.addEventListener('focusin', (e) => {
    const p = e.target.closest?.('.plot');
    if (p && !quietFocus && p.matches(':focus-visible')) schedulePreview(() => previewRows([...p.querySelectorAll('.column')].map((c) => c.dataset.row)));
  });
  scene.addEventListener('focusout', clearPreview);
}
// Focus moved by the page itself, after a choice, opens no preview.
function focusQuietly(el) {
  if (!el) return;
  quietFocus = true;
  el.focus();
  quietFocus = false;
}

// Hatch patterns used by every sign on the page. Patterns are document-wide, so one hidden SVG holds them.
function installPatterns() {
  document.body.prepend(s('svg', { class: 'patterns', 'aria-hidden': 'true', width: 0, height: 0, focusable: 'false' },
    s('defs', {},
      s('pattern', { id: 'hatch', width: 3, height: 3, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' },
        s('line', { class: 'hatch-line', x1: 0, y1: 0, x2: 0, y2: 3 })),
      s('pattern', { id: 'hatch-light', width: 5, height: 5, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)' },
        s('line', { class: 'hatch-line hatch-light', x1: 0, y1: 0, x2: 0, y2: 5 })))));
}

// Static texts: elements with data-t take their text, elements with data-t-label their accessible name.
function renderStatic() {
  document.documentElement.lang = state.lang;
  document.title = T().title;
  for (const el of document.querySelectorAll('[data-t]')) el.textContent = T()[el.dataset.t];
  for (const el of document.querySelectorAll('[data-t-label]')) el.setAttribute('aria-label', T()[el.dataset.tLabel]);
  document.getElementById('toggle-lang').lang = T().otherLang;
}

function renderWork() {
  renderLegend();
  renderScene();
  renderTable();
  renderDetail();
}
function renderAll() {
  clearPreview();
  renderStatic();
  renderWork();
  renderRoleList();
  renderSpecimen();
  renderPerception();
  renderAnnex();
}
// Selecting or closing a source re-renders figure, table and detail and puts focus back on the source, in the
// figure if it came from there, in the table otherwise.
function refocusSource(key, inScene) {
  if (!key) return;
  focusQuietly(document.querySelector(`${inScene ? '#scene .plot' : '#rows .source-link'}[data-source="${CSS.escape(key)}"]`));
}
function select(key) {
  const inScene = Boolean(document.activeElement?.closest?.('#scene'));
  clearPreview();
  state.selected = state.selected === key ? null : key;
  renderScene();
  renderTable();
  renderDetail();
  refocusSource(key, inScene);
}
function deselect(inScene) {
  const key = state.selected;
  state.selected = null;
  clearPreview();
  renderScene();
  renderTable();
  renderDetail();
  refocusSource(key, inScene);
}

function wire() {
  let pointerKind = 'mouse';
  let explained = null;
  document.getElementById('legend').addEventListener('pointerdown', (e) => { pointerKind = e.pointerType; });
  document.getElementById('legend').addEventListener('click', (e) => {
    const b = e.target.closest('.entry');
    if (!b) return;
    // On touch the first tap explains an entry and the second filters.
    if (pointerKind === 'touch' && explained !== b.dataset.key) {
      explained = b.dataset.key;
      showTip(b);
      return;
    }
    explained = null;
    state.filter = state.filter === b.dataset.key ? null : b.dataset.key;
    clearPreview();
    hideTips(b);
    renderWork();
  });
  const scene = document.getElementById('scene');
  scene.addEventListener('click', (e) => { const p = e.target.closest('.plot'); if (p) select(p.dataset.source); });
  scene.addEventListener('keydown', (e) => {
    const p = e.target.closest('.plot');
    if (!p) return;
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(p.dataset.source); }
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      const all = [...scene.querySelectorAll('.plot')];
      e.preventDefault();
      all[(all.indexOf(p) + (e.key === 'ArrowRight' ? 1 : all.length - 1)) % all.length].focus();
    }
  });
  document.getElementById('rows').addEventListener('click', (e) => { const b = e.target.closest('.source-link'); if (b) select(b.dataset.source); });
  document.getElementById('detail').addEventListener('click', (e) => { if (e.target.closest('.close')) deselect(false); });
  document.getElementById('role-list').addEventListener('click', (e) => {
    const b = e.target.closest('.role');
    if (!b) return;
    state.role = b.dataset.role;
    for (const x of document.querySelectorAll('#role-list .role')) x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
    renderSpecimen();
    const spec = document.getElementById('specimen');
    if (spec.getBoundingClientRect().top > window.innerHeight) spec.scrollIntoView({ block: 'nearest' });
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    if (!document.getElementById('tip').hidden || !document.getElementById('legend-tip').hidden) { hideTips(document.activeElement); return; }
    if (state.selected) deselect(Boolean(document.activeElement?.closest?.('#scene')));
  });
  document.querySelector('.switches').addEventListener('click', (e) => {
    const b = e.target.closest('.toggle');
    if (!b) return;
    const root = document.documentElement;
    if (b.id === 'toggle-lang') {
      state.lang = state.lang === 'de' ? 'en' : 'de';
      renderAll();
      b.focus();
      return;
    }
    const on = b.getAttribute('aria-pressed') !== 'true';
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    if (b.id === 'toggle-dark') {
      state.mode = on ? 'dark' : 'light';
      root.dataset.mode = state.mode;
      renderPerception();
    } else root.dataset.aiHue = on ? 'on' : 'off';
  });
  wireTips(document.body);
  wirePreview();
  let lastWidth = 0;
  new ResizeObserver(([entry]) => {
    const w = Math.floor(entry.contentRect.width);
    if (w !== lastWidth) { lastWidth = w; renderScene(); renderLegend(); }
  }).observe(document.getElementById('figure'));
}

async function main() {
  installPatterns();
  // A language asked for in the address, ?lang=en, opens the page in that language.
  const asked = new URLSearchParams(location.search).get('lang');
  if (asked === 'en' || asked === 'de') state.lang = asked;
  try {
    const [fx, ms, lb] = await Promise.all([fetch(FIXTURE), fetch(MEASUREMENTS), fetch(LABELS)]);
    if (!fx.ok || !ms.ok || !lb.ok) throw new Error('not found');
    data = derive(await fx.json());
    measured = await ms.json();
    labels = await lb.json();
  } catch {
    const err = document.getElementById('load-error');
    err.textContent = T().loadError;
    err.hidden = false;
    document.querySelectorAll('main > section').forEach((el) => { el.hidden = true; });
    return;
  }
  entries = data.entries;
  wire();
  renderAll();
}

main();
