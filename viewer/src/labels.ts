// Every word the page writes, in the two languages a projection may name. One word per state, the same in legend,
// table and detail (yardstick rule 8). The German legend words of the survey states are the ones the researcher saw
// in the Depot view of the regional case and two fresh readers read correctly (knowledge/design.md).
import type { ProducerKind, RowState, Statement, Status } from './contract.ts';

export interface Words {
  views: { landscape: string; table: string };
  viewsWord: string;
  search: string;
  invented: string;
  countUnit: string;
  survey: Record<'taken' | 'inSource' | 'notCounted' | 'notChecked' | 'noResult' | 'absenceStated', string>;
  status: Record<Status, string>;
  producer: Record<ProducerKind, string>;
  statement: Record<Statement, string>;
  rowState: Record<RowState, string>;
  wholeSource: string;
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
  proofCol: string;
  sourceCol: string;
  query: (q: string) => string;
  undated: string;
  unplaced: string;
  restricted: string;
  decided: (verdict: string, date: string, by: string | null) => string;
  producedBy: (kind: string, label: string | null) => string;
  footerBuilt: (date: string) => string;
  release: Record<'local' | 'public', string>;
  notListed: string;
  empty: string;
  noMatch: string;
  reset: string;
  needsWebgl: string;
  loadError: (message: string) => string;
  contractError: (problems: string) => string;
  sceneLabel: string;
  sceneKeys: string;
  close: string;
  levels: string;
  records: string;
  closeAll: string;
  allHolders: (label: string) => string;
  caseSwitch: string;
}

const de: Words = {
  views: { landscape: 'Landschaft', table: 'Tabelle' },
  viewsWord: 'Ansicht',
  search: 'Verwahrer oder Quelle suchen',
  invented: 'Erfundene Beispieldaten',
  countUnit: 'Einheit',
  survey: {
    taken: 'übernommen',
    inSource: 'nur in der Quelle',
    notCounted: 'nicht gezählt',
    notChecked: 'nicht angesehen',
    noResult: 'ohne Treffer gesucht',
    absenceStated: 'laut Quelle keine',
  },
  status: {
    proposal: 'Vorschlag',
    confirmed: 'bestätigt',
    confirmedByRule: 'durch Regel bestätigt',
    doubted: 'angezweifelt',
    rejected: 'verworfen',
  },
  producer: { person: 'Person', ruleProgram: 'Regelprogramm', llmAgent: 'LLM-Agent' },
  statement: {
    complete: 'vollständig übernommen',
    partlyTaken: 'teilweise übernommen',
    nothingTaken: 'nichts übernommen',
    notCounted: 'Umfang nicht gezählt',
    notChecked: 'nicht angesehen',
    partsOnly: 'nur Teile erfasst',
    noStatement: 'ohne Angabe der Erhebung',
  },
  rowState: {
    complete: 'vollständig übernommen',
    partlyTaken: 'teilweise übernommen',
    nothingTaken: 'nichts übernommen',
    notCounted: 'Umfang nicht gezählt',
    notChecked: 'nicht angesehen',
    noResult: 'ohne Treffer gesucht',
    absenceStated: 'laut Quelle keine',
  },
  wholeSource: 'ganze Quelle',
  sources: (n) => (n === 1 ? '1 Quelle' : `${n} Quellen`),
  entries: (n) => (n === 1 ? '1 Eintrag' : `${n} Einträge`),
  claims: (n) => (n === 1 ? '1 Angabe' : `${n} Angaben`),
  stepNote: (step) => `eine Marke für ${step} Einträge`,
  takenOf: (taken, inSource) => `${taken} von ${inSource}`,
  takenUncounted: (taken) => `${taken}, Umfang nicht gezählt`,
  inSourceCol: 'in der Quelle',
  takenCol: 'übernommen',
  unitCol: 'Einheit',
  stateCol: 'Zustand',
  proofCol: 'Prüfstand',
  sourceCol: 'Quelle',
  query: (q) => `nach „${q}“`,
  undated: 'undatiert',
  unplaced: 'ohne Ort',
  restricted: 'gesperrt, nur die Kennung ist freigegeben',
  decided: (verdict, date, by) => `${verdict} am ${date}${by ? ` von ${by}` : ''}`,
  producedBy: (kind, label) => `erzeugt von ${kind}${label ? ` ${label}` : ''}`,
  footerBuilt: (date) => `Datenstand ${date}`,
  release: { local: 'nicht veröffentlicht', public: 'veröffentlicht' },
  notListed: 'Gezeigt sind nur Quellen, die die Erhebung gelistet hat.',
  empty: 'Die Erhebung hat noch keine Quelle gelistet.',
  noMatch: 'Keine Quelle passt zu Suche und Auswahl.',
  reset: 'Suche und Auswahl zurücksetzen',
  needsWebgl: 'Die Landschaft braucht WebGL 2, dieser Browser bietet es nicht.',
  loadError: (m) => `Die Projektion ließ sich nicht laden (${m}).`,
  contractError: (p) => `Die Projektion passt nicht zum Vertrag des Viewers: ${p}.`,
  sceneLabel: 'Landschaft: je Verwahrer eine Fläche, je Quelle ein Turm',
  sceneKeys:
    'Pfeiltasten wählen eine Quelle, Eingabe öffnet sie, Escape schließt sie. Umschalt mit Pfeiltasten dreht die Ansicht, Plus und Minus zoomen, Pos1 setzt sie zurück. Alle Angaben stehen auch in der Tabelle.',
  close: 'Schließen',
  levels: 'Ebene',
  records: 'Nachweise',
  closeAll: 'Ansicht zurücksetzen',
  allHolders: (label) => `${label}, alle Verwahrer zeigen`,
  caseSwitch: 'Fall',
};

const en: Words = {
  views: { landscape: 'Landscape', table: 'Table' },
  viewsWord: 'View',
  search: 'Search holder or source',
  invented: 'Invented example data',
  countUnit: 'Unit',
  survey: {
    taken: 'taken',
    inSource: 'only in the source',
    notCounted: 'not counted',
    notChecked: 'not checked',
    noResult: 'searched without result',
    absenceStated: 'none according to the source',
  },
  status: {
    proposal: 'proposal',
    confirmed: 'confirmed',
    confirmedByRule: 'confirmed by rule',
    doubted: 'doubted',
    rejected: 'rejected',
  },
  producer: { person: 'person', ruleProgram: 'rule program', llmAgent: 'LLM agent' },
  statement: {
    complete: 'taken in full',
    partlyTaken: 'partly taken',
    nothingTaken: 'nothing taken',
    notCounted: 'extent not counted',
    notChecked: 'not checked',
    partsOnly: 'only parts recorded',
    noStatement: 'no statement of the survey',
  },
  rowState: {
    complete: 'taken in full',
    partlyTaken: 'partly taken',
    nothingTaken: 'nothing taken',
    notCounted: 'extent not counted',
    notChecked: 'not checked',
    noResult: 'searched without result',
    absenceStated: 'none according to the source',
  },
  wholeSource: 'whole source',
  sources: (n) => (n === 1 ? '1 source' : `${n} sources`),
  entries: (n) => (n === 1 ? '1 entry' : `${n} entries`),
  claims: (n) => (n === 1 ? '1 statement' : `${n} statements`),
  stepNote: (step) => `one mark for ${step} entries`,
  takenOf: (taken, inSource) => `${taken} of ${inSource}`,
  takenUncounted: (taken) => `${taken}, extent not counted`,
  inSourceCol: 'in the source',
  takenCol: 'taken',
  unitCol: 'Unit',
  stateCol: 'State',
  proofCol: 'Proof',
  sourceCol: 'Source',
  query: (q) => `for “${q}”`,
  undated: 'undated',
  unplaced: 'no place',
  restricted: 'restricted, only the key is released',
  decided: (verdict, date, by) => `${verdict} on ${date}${by ? ` by ${by}` : ''}`,
  producedBy: (kind, label) => `made by ${kind}${label ? ` ${label}` : ''}`,
  footerBuilt: (date) => `Data as of ${date}`,
  release: { local: 'not published', public: 'published' },
  notListed: 'Only sources the survey has listed are shown.',
  empty: 'The survey has not listed a source yet.',
  noMatch: 'No source matches the search and selection.',
  reset: 'Reset search and selection',
  needsWebgl: 'The landscape needs WebGL 2, which this browser does not offer.',
  loadError: (m) => `The projection could not be loaded (${m}).`,
  contractError: (p) => `The projection does not fit the contract of the viewer: ${p}.`,
  sceneLabel: 'Landscape: one area per holder, one tower per source',
  sceneKeys:
    'Arrow keys choose a source, Enter opens it, Escape closes it. Shift with arrow keys turns the view, plus and minus zoom, Home resets it. Every statement is also in the table.',
  close: 'Close',
  levels: 'Level',
  records: 'Records',
  closeAll: 'Reset view',
  allHolders: (label) => `${label}, show all holders`,
  caseSwitch: 'Case',
};

export const WORDS = { de, en };

export function dateWords(iso: string, language: 'de' | 'en'): string {
  return new Intl.DateTimeFormat(language === 'de' ? 'de-AT' : 'en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(new Date(iso));
}
