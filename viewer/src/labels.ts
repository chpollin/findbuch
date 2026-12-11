// Every word the page writes, in German and English. The words of the roles (survey states, statuses, producer kinds)
// and their tooltips come from design/labels.json, which design/tokens.py generates from the SKOS labels and
// definitions of model/core.ttl: a page decision first, then skos:altLabel, then skos:prefLabel. One state has one
// word in legend, table, detail and figure (yardstick rule 8). This file holds only the sentences of the page, the
// words of the row states that summarise a reach, and the words of the holder groups.
import type { ProducerKind, RowState, Statement, Status } from './contract.ts';
import type { SurveyKey } from './marks.ts';

export type Lang = 'de' | 'en';
export type RoleKey = SurveyKey | Status | ProducerKind;

/** One role of design/labels.json. */
export interface LabelEntry {
  word: Record<Lang, string>;
  definition: Partial<Record<Lang, string>>;
  tip: Partial<Record<Lang, string | null>>;
  sign: Record<Lang, string>;
}

export interface ModelLabels {
  roles: Record<string, LabelEntry>;
  pageRoles: Record<string, LabelEntry>;
}

/** The token path of each role in design/labels.json. */
export const ROLE_PATH: Record<RoleKey, string> = {
  taken: 'survey.taken',
  inSource: 'survey.in-source',
  notCounted: 'survey.not-counted',
  notChecked: 'survey.not-checked',
  noResult: 'survey.no-result',
  absenceStated: 'survey.absence-stated',
  confirmed: 'status.confirmed',
  confirmedByRule: 'status.confirmed-by-rule',
  proposal: 'status.proposal',
  doubted: 'status.doubted',
  rejected: 'status.rejected',
  person: 'producer.person',
  ruleProgram: 'producer.rule',
  llmAgent: 'provenance.ai-generated',
};

/** A role as the page uses it: its word, the one-line definition for a tooltip, and the name of its sign. */
export interface Role {
  word: string;
  tip: string | null;
  sign: string;
}

export interface Words {
  lang: Lang;
  otherLang: Lang;
  otherLanguage: string;
  role: Record<RoleKey, Role>;
  /** The fixed word beside the sparkle. */
  ai: string;
  groups: { survey: string; origin: string; status: string };
  holders: { several: string; none: string };
  looseSign: string;
  views: { landscape: string; table: string };
  viewsWord: string;
  search: string;
  invented: string;
  countUnit: string;
  statement: Record<Statement, string>;
  rowState: Record<RowState, string>;
  wholeSource: string;
  num: (n: number) => string;
  sources: (n: number) => string;
  entries: (n: number) => string;
  claims: (n: number) => string;
  stepNote: (step: number) => string;
  takenOf: (taken: number, inSource: number) => string;
  takenUncounted: (taken: number) => string;
  inSourceCol: string;
  takenCol: string;
  unitCol: string;
  stateCol: string;
  statusCol: string;
  originCol: string;
  otherwiseMarked: string;
  holderGroup: string;
  heldAt: string;
  approximate: string;
  inferred: string;
  sourceCol: string;
  query: (q: string) => string;
  undated: string;
  unplaced: string;
  restricted: string;
  decided: (verdict: string, date: string, by: string | null) => string;
  footerBuilt: (date: string) => string;
  release: Record<'local' | 'public', string>;
  notListed: string;
  empty: string;
  noMatch: string;
  reset: string;
  needsWebgl: string;
  loadError: (message: string) => string;
  contractError: string;
  sceneLabel: string;
  sceneKeys: string;
  legend: string;
  close: string;
  records: string;
  allHolders: (label: string) => string;
  caseSwitch: string;
}

const LOCALE: Record<Lang, string> = { de: 'de-AT', en: 'en-GB' };

/** Standalone labels are set in sentence case; words inside a sentence keep the case of the model. */
export const cap = (text: string): string => (text ? text.charAt(0).toUpperCase() + text.slice(1) : text);

function roles(labels: ModelLabels, lang: Lang): Record<RoleKey, Role> {
  const out = {} as Record<RoleKey, Role>;
  for (const [key, path] of Object.entries(ROLE_PATH) as [RoleKey, string][]) {
    const entry = labels.roles[path] ?? labels.pageRoles[path];
    if (!entry) throw new Error(`design/labels.json has no role ${path}`);
    out[key] = { word: entry.word[lang], tip: entry.tip[lang] ?? null, sign: entry.sign[lang] };
  }
  return out;
}

export function wordsFor(lang: Lang, labels: ModelLabels): Words {
  const role = roles(labels, lang);
  const format = new Intl.NumberFormat(LOCALE[lang]);
  const num = (n: number) => format.format(n);
  const de = lang === 'de';
  const L = (a: string, b: string) => (de ? a : b);
  // The row states that summarise a reach are sentences of the page; the gap states are the roles of the model.
  const rowState: Record<RowState, string> = {
    complete: L('vollständig übernommen', 'taken in full'),
    partlyTaken: L('teilweise übernommen', 'partly taken'),
    nothingTaken: L('nichts übernommen', 'nothing taken'),
    notCounted: role.notCounted.word,
    notChecked: role.notChecked.word,
    noResult: role.noResult.word,
    absenceStated: role.absenceStated.word,
  };
  return {
    lang,
    otherLang: de ? 'en' : 'de',
    otherLanguage: L('English', 'Deutsch'),
    role,
    ai: L('KI', 'AI'),
    groups: { survey: L('Erhebung', 'Survey'), origin: L('Herkunft', 'Origin'), status: 'Status' },
    holders: { several: L('mehrere Verwahrer', 'several holders'), none: L('ohne Verwahrer', 'no holder') },
    looseSign: L('gestrichelter Rand ohne Fläche', 'dashed edge without floor'),
    views: { landscape: L('Landschaft', 'Landscape'), table: L('Tabelle', 'Table') },
    viewsWord: L('Ansicht', 'View'),
    search: L('Verwahrer oder Quelle suchen', 'Search holder or source'),
    invented: L('Erfundene Beispieldaten', 'Invented example data'),
    countUnit: L('Einheit', 'Unit'),
    statement: {
      complete: rowState.complete,
      partlyTaken: rowState.partlyTaken,
      nothingTaken: rowState.nothingTaken,
      notCounted: rowState.notCounted,
      notChecked: rowState.notChecked,
      partsOnly: L('nur Teile erfasst', 'only parts recorded'),
      noStatement: L('ohne Angabe der Erhebung', 'no statement of the survey'),
    },
    rowState,
    wholeSource: L('Ganze Quelle', 'Whole source'),
    num,
    sources: (n) => (n === 1 ? L('1 Quelle', '1 source') : `${num(n)} ${L('Quellen', 'sources')}`),
    entries: (n) => (n === 1 ? L('1 Eintrag', '1 entry') : `${num(n)} ${L('Einträge', 'entries')}`),
    claims: (n) => (n === 1 ? L('1 Angabe', '1 statement') : `${num(n)} ${L('Angaben', 'statements')}`),
    stepNote: (step) => L(`eine Marke für ${num(step)} Einträge`, `one mark for ${num(step)} entries`),
    takenOf: (taken, inSource) =>
      L(`${num(taken)} von ${num(inSource)} übernommen`, `${num(taken)} of ${num(inSource)} taken`),
    takenUncounted: (taken) =>
      L(`${num(taken)} übernommen, Umfang nicht gezählt`, `${num(taken)} taken, extent not counted`),
    inSourceCol: L('In der Quelle', 'In the source'),
    takenCol: L('Übernommen', 'Taken'),
    unitCol: L('Einheit', 'Unit'),
    stateCol: L('Zustand', 'State'),
    statusCol: 'Status',
    originCol: L('Herkunft:', 'Origin:'),
    holderGroup: L('Verwahrer', 'Holder'),
    heldAt: L('bei', 'at'),
    approximate: L('ungefähr', 'approximate'),
    inferred: L('erschlossen', 'inferred'),
    otherwiseMarked: L(', wo nicht anders vermerkt', ' unless marked otherwise'),
    sourceCol: L('Quelle', 'Source'),
    query: (q) => L(`nach „${q}“`, `for “${q}”`),
    undated: L('undatiert', 'undated'),
    unplaced: L('ohne Ort', 'no place'),
    restricted: L('gesperrt, nur die Kennung ist freigegeben', 'restricted, only the key is released'),
    decided: (verdict, date, by) =>
      de ? `${verdict} am ${date}${by ? ` von ${by}` : ''}` : `${verdict} on ${date}${by ? ` by ${by}` : ''}`,
    footerBuilt: (date) => L(`Datenstand ${date}`, `Data as of ${date}`),
    release: { local: L('nicht veröffentlicht', 'not published'), public: L('veröffentlicht', 'published') },
    notListed: L(
      'Gezeigt sind nur Quellen, die die Erhebung gelistet hat.',
      'Only sources the survey has listed are shown.',
    ),
    empty: L('Die Erhebung hat noch keine Quelle gelistet.', 'The survey has not listed a source yet.'),
    noMatch: L('Keine Quelle passt zu Suche und Auswahl.', 'No source matches the search and selection.'),
    reset: L('Suche und Auswahl zurücksetzen', 'Reset search and selection'),
    needsWebgl: L(
      'Die Landschaft braucht WebGL 2, dieser Browser bietet es nicht.',
      'The landscape needs WebGL 2, which this browser does not offer.',
    ),
    loadError: (m) => L(`Die Projektion ließ sich nicht laden (${m}).`, `The projection could not be loaded (${m}).`),
    contractError: L(
      'Diese Projektion passt nicht zu dieser Fassung des Viewers und wird nicht angezeigt.',
      'This projection does not fit this version of the viewer and is not shown.',
    ),
    sceneLabel: L(
      'Landschaft: je Verwahrer eine Fläche, je Quelle ein Turm',
      'Landscape: one area per holder, one tower per source',
    ),
    sceneKeys: L(
      'Pfeiltasten wählen eine Quelle, Eingabe öffnet sie, Escape schließt sie. Umschalt mit Pfeiltasten dreht die Ansicht, Plus und Minus zoomen, Pos1 setzt sie zurück. Alle Angaben stehen auch in der Tabelle.',
      'Arrow keys choose a source, Enter opens it, Escape closes it. Shift with arrow keys turns the view, plus and minus zoom, Home resets it. Every statement is also in the table.',
    ),
    legend: L('Legende und Filter', 'Legend and filter'),
    close: L('Schließen', 'Close'),
    records: L('Nachweise', 'Records'),
    allHolders: (label) => L(`${label}, alle Verwahrer zeigen`, `${label}, show all holders`),
    caseSwitch: L('Fall', 'Case'),
  };
}

export function dateWords(iso: string, language: Lang): string {
  return new Intl.DateTimeFormat(LOCALE[language], {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(new Date(iso));
}
