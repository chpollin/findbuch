// Every word the page writes, in German and English. The words of the roles (survey states, statuses, producer kinds)
// and their tooltips come from design/labels.json, which design/tokens.py generates from the SKOS labels and
// definitions of model/core.ttl: a page decision first, then skos:altLabel, then skos:prefLabel. One state has one
// word everywhere on the page (yardstick rule 8). This file holds the words and sentences of the page itself, among
// them the words of the work page that the model does not define, such as ungeprüft, Urteil, laut Quelle, unsere
// Erhebung, klärt sich noch, Bleistift and Tinte.
import type { ProducerKind, Status } from './contract.ts';
import type { SurveyKey } from './marks.ts';

export type Lang = 'de' | 'en';
export type RoleKey = SurveyKey | Status | ProducerKind;

/** One role of design/labels.json. The sign names there describe the marks of the design book specimen and are not
 * used by the page. */
export interface LabelEntry {
  word: Record<Lang, string>;
  definition: Partial<Record<Lang, string>>;
  tip: Partial<Record<Lang, string | null>>;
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

/** A role as the page uses it: its word and the one-line definition for a tooltip. */
export interface Role {
  word: string;
  tip: string | null;
}

export interface Words {
  lang: Lang;
  locale: string;
  otherLang: Lang;
  otherLanguage: string;
  role: Record<RoleKey, Role>;
  /** The fixed word beside the sparkle. */
  ai: string;
  num: (n: number) => string;
  date: (iso: string, short: boolean) => string;
  quote: (text: string) => string;
  invented: string;
  caseSwitch: string;
  lead: (open: string, total: string, unreviewed: string, doubted: string) => string;
  leadEmpty: string;
  barLabel: string;
  listLabel: string;
  pencil: string;
  ink: string;
  unreviewed: string;
  unsettled: string;
  by: string;
  of: string;
  taken: string;
  extentNotCounted: string;
  extentShort: string;
  extent: string;
  million: string;
  ourSurvey: string;
  sourceSays: string;
  absent: string;
  searchFor: (q: string) => string;
  ourSearch: string;
  queryMissing: string;
  withheld: string;
  whole: string;
  restHolders: (n: string) => string;
  openCount: (n: string) => string;
  matching: (n: string, total: string) => string;
  colSource: string;
  colHolder: string;
  allHolders: string;
  colProducer: string;
  colDecided: string;
  producedBy: string;
  nkHeading: string;
  nkSource: string;
  nkEmpty: string;
  partiesHeading: string;
  parties: string;
  breakTip: string;
  axisTip: string;
  holders: { several: string; none: string };
  heldAt: string;
  sourceLink: string;
  deepest: (level: string) => string;
  records: (n: string) => string;
  approximate: string;
  queried: string;
  inferred: string;
  undated: string;
  restricted: string;
  footerBuilt: (date: string) => string;
  release: Record<'local' | 'public', string>;
  notListed: string;
  loadError: (message: string) => string;
  contractError: string;
}

const LOCALE: Record<Lang, string> = { de: 'de-AT', en: 'en-GB' };

/** Standalone labels are set in sentence case; words inside a sentence keep the case of the model. */
export const cap = (text: string): string => (text ? text.charAt(0).toUpperCase() + text.slice(1) : text);

function roles(labels: ModelLabels, lang: Lang): Record<RoleKey, Role> {
  const out = {} as Record<RoleKey, Role>;
  for (const [key, path] of Object.entries(ROLE_PATH) as [RoleKey, string][]) {
    const entry = labels.roles[path] ?? labels.pageRoles[path];
    if (!entry) throw new Error(`design/labels.json has no role ${path}`);
    out[key] = { word: entry.word[lang], tip: entry.tip[lang] ?? null };
  }
  return out;
}

export function wordsFor(lang: Lang, labels: ModelLabels): Words {
  const role = roles(labels, lang);
  const locale = LOCALE[lang];
  const numbers = new Intl.NumberFormat(locale);
  const de = lang === 'de';
  const L = (a: string, b: string) => (de ? a : b);
  const unreviewed = L('ungeprüft', 'unreviewed');
  return {
    lang,
    locale,
    otherLang: de ? 'en' : 'de',
    otherLanguage: L('English', 'Deutsch'),
    role,
    ai: L('KI', 'AI'),
    // Numbers group thousands with a narrow no-break space in both languages, so that they read alike in a list.
    num: (n) => numbers.format(n).replace(/[., ](?=\d{3}\b)/g, ' '),
    date: (iso, short) =>
      new Intl.DateTimeFormat(
        locale,
        short
          ? { day: 'numeric', month: 'numeric', year: 'numeric', timeZone: 'UTC' }
          : { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' },
      )
        .format(new Date(iso))
        .replace(/ /g, ' '),
    quote: (text) => (de ? `„${text}“` : `“${text}”`),
    invented: L('erfundene Daten', 'invented data'),
    caseSwitch: L('Fall', 'Case'),
    // Open mixes two things, parts nobody has judged and parts a person doubts; the sentence names both.
    lead: (open, total, n, doubted) => {
      const parts = [
        n !== '0' ? `${n} ${unreviewed}` : '',
        doubted !== '0' ? `${doubted} ${L('bezweifelt', 'doubted')}` : '',
      ].filter(Boolean);
      const head = L(`${open} von ${total} Quellenteilen offen`, `${open} of ${total} source parts open`);
      return parts.length ? `${head}: ${parts.join(', ')}` : head;
    },
    leadEmpty: L(
      'Die Erhebung hat noch keine Quelle erfasst. Sobald der Fall Quellen enthält, stehen sie hier.',
      'The survey has not recorded a source yet. Once the case holds sources, they stand here.',
    ),
    barLabel: L('Arbeitsleiste, Legende und Filter', 'Work bar, legend and filter'),
    listLabel: L('Arbeitsliste', 'Work list'),
    pencil: L('Bleistift: ungeprüfter Vorschlag', 'Pencil: unreviewed proposal'),
    ink: L('Tinte: von einer Person beurteilt', 'Ink: judged by a person'),
    unreviewed,
    unsettled: L('klärt sich noch', 'unresolved'),
    by: L('von', 'by'),
    of: L('von', 'of'),
    taken: L('übernommen', 'taken'),
    extentNotCounted: L('Umfang nicht gezählt', 'extent not counted'),
    extentShort: L('Umfang ungezählt', 'extent uncounted'),
    extent: L('Umfang der Quelle', 'extent of the source'),
    million: L('1 Mio.', '1 M'),
    ourSurvey: L('unsere Erhebung', 'our survey'),
    sourceSays: L('laut Quelle', 'per the source'),
    absent: L('fehlt', 'absent'),
    searchFor: (q) => L(`unsere Suche nach ${q}:`, `our search for ${q}:`),
    ourSearch: L('unsere Suche:', 'our search:'),
    queryMissing: L('Suchwort fehlt in den Daten', 'search term missing from the data'),
    withheld: L('zurückgehalten', 'withheld'),
    whole: L('ganze Quelle', 'whole source'),
    restHolders: (n) => L(`${n} weitere Verwahrer`, `${n} more holders`),
    openCount: (n) => L(`${n} offen`, `${n} open`),
    matching: (n, total) =>
      L(`${n} von ${total} Quellenteilen hervorgehoben`, `${n} of ${total} source parts highlighted`),
    colSource: L('Quelle und Teil', 'Source and part'),
    colHolder: L('Verwahrer', 'Holder'),
    allHolders: L('alle Verwahrer', 'all holders'),
    colProducer: L('erzeugt von', 'produced by'),
    colDecided: L('Urteil', 'Judgement'),
    producedBy: L('erzeugt von', 'produced by'),
    nkHeading: L('Nichtwissen je Quelle', 'Not-knowing per source'),
    nkSource: L('Quelle', 'Source'),
    nkEmpty: L('Zu keiner Quelle ist ein Nichtwissen vermerkt.', 'No source carries a kind of not-knowing.'),
    partiesHeading: L('Beteiligte', 'Parties'),
    parties: L(
      'Die Daten nennen noch nicht, welche Personen, Körperschaften und Orte in den Quellen vorkommen.',
      'The data do not yet name the persons, corporate bodies and places that occur in the sources.',
    ),
    breakTip: L('Den Umfang der Quelle hat niemand gezählt.', 'Nobody counted the extent of the source.'),
    axisTip: L(
      'Punkt: übernommene Einträge, Wand: Umfang der Quelle, auf einer Achse in Zehnerstufen',
      'Dot: entries taken, wall: extent of the source, on one axis in steps of ten',
    ),
    holders: { several: L('mehrere Verwahrer', 'several holders'), none: L('ohne Verwahrer', 'no holder') },
    heldAt: L('bei', 'at'),
    sourceLink: L('Quelle öffnen', 'Open the source'),
    deepest: (level) => L(`erfasst bis zur Ebene ${level}`, `described down to the level ${level}`),
    records: (n) => L(`Nachweise der Quelle, ${n}`, `Records of the source, ${n}`),
    approximate: L('ungefähr', 'approximate'),
    // The short label the model gives the precision uncertain, questioned by the source.
    queried: L('fraglich', 'queried'),
    inferred: L('erschlossen', 'inferred'),
    undated: L('undatiert', 'undated'),
    restricted: L('gesperrt, nur die Kennung ist freigegeben', 'restricted, only the key is released'),
    footerBuilt: (date) => L(`Datenstand ${date}`, `Data as of ${date}`),
    release: { local: L('nicht veröffentlicht', 'not published'), public: L('veröffentlicht', 'published') },
    notListed: L(
      'Gezeigt sind nur Quellen, die die Erhebung gelistet hat.',
      'Only sources the survey has listed are shown.',
    ),
    loadError: (m) => L(`Der Fall ließ sich nicht laden (${m}).`, `The case could not be loaded (${m}).`),
    contractError: L(
      'Dieser Fall folgt einem anderen Datenvertrag und wird nicht gezeigt.',
      'This case follows another data contract and is not shown.',
    ),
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
