// The rules of the work page as pure functions without DOM, so that the tests can name what the page computes
// (knowledge/design.md, Work page). The page counts and sorts what the projection states and computes no status,
// relation or holder.
//
// The unit of the page is the source part, one row of a source as the projection lists it, a reach or a gap. Every
// part has one cell in the work bar and one row in the work list.
import type { Decision, ProducerKind, Projection, Row, Source, Status } from './contract.ts';

export type SurveyKey = 'taken' | 'inSource' | 'notCounted' | 'notChecked' | 'noResult' | 'absenceStated';
export const SURVEY_KEYS: SurveyKey[] = ['taken', 'inSource', 'notCounted', 'notChecked', 'noResult', 'absenceStated'];
/** Order of the bar and the list. The first two are open: a proposal awaits a decision, and a doubted part was
 * questioned without settling the question. */
export const STATUS_KEYS: Status[] = ['doubted', 'proposal', 'confirmed', 'confirmedByRule', 'rejected'];
export const PRODUCER_KEYS: ProducerKind[] = ['llmAgent', 'ruleProgram', 'person'];
export const OPEN: ReadonlySet<Status> = new Set<Status>(['doubted', 'proposal']);
/** The kinds of not-knowing of the matrix, grouped by who speaks: the survey for the first three, the source for the
 * last. */
export const NK_SURVEY: SurveyKey[] = ['notCounted', 'notChecked', 'noResult'];
export const NK_SOURCE: SurveyKey[] = ['absenceStated'];
export const NK_KINDS: SurveyKey[] = [...NK_SURVEY, ...NK_SOURCE];

/** From this many parts the bar becomes one small bar per holder, since a single bar would run to several lines at
 * 1280 px and give the eye no entry point. Only there does the holder take position. */
export const MULTIPLES_FROM = 100;

/** The survey states of one row: entries taken, entries only in the source, a count nobody made, and the three gaps. */
export function surveyOf(row: Row): Set<SurveyKey> {
  const keys = new Set<SurveyKey>();
  if (row.kind === 'reach') {
    const taken = row.taken ?? 0;
    if (taken > 0) keys.add('taken');
    if (row.inSource === null) keys.add('notCounted');
    else if (row.inSource > taken) keys.add('inSource');
  } else if (row.state === 'notChecked' || row.state === 'noResult' || row.state === 'absenceStated') {
    keys.add(row.state);
  }
  return keys;
}

/** The kind of not-knowing a part shows in the matrix, or null. */
export function nkOf(row: Row): SurveyKey | null {
  const kind = row.notKnowing;
  return kind && (NK_KINDS as string[]).includes(kind) ? (kind as SurveyKey) : null;
}

export interface Part {
  /** Unique key of the part: the row key, which the projection keeps unique in the graph. */
  k: string;
  source: Source;
  row: Row;
  index: number;
  status: Status;
  holder: string;
  producer: ProducerKind | null;
  decided: Decision | null;
  survey: Set<SurveyKey>;
}

export const sourceTitle = (src: Source): string => src.title ?? src.key;

/** Every part of the projection, sorted by status in the order of the bar, then by source title, then as listed. */
export function partsOf(data: Projection): Part[] {
  const parts: Part[] = data.sources.flatMap((source) =>
    source.rows.map((row, index) => ({
      k: row.key,
      source,
      row,
      index,
      status: row.proof.status,
      holder: source.holder,
      producer: row.proof.producerKind,
      decided: row.proof.decision,
      survey: surveyOf(row),
    })),
  );
  const collator = new Intl.Collator('de');
  return parts.sort(
    (a, b) =>
      STATUS_KEYS.indexOf(a.status) - STATUS_KEYS.indexOf(b.status) ||
      collator.compare(sourceTitle(a.source), sourceTitle(b.source)) ||
      a.index - b.index,
  );
}

export interface Breakdown {
  total: number;
  open: number;
  unreviewed: number;
  doubted: number;
  byStatus: Map<Status, number>;
}

/** Open is always broken down into unreviewed proposals and doubted parts, so that doubted never reads as decided. */
export function breakdown(parts: Part[]): Breakdown {
  const byStatus = new Map<Status, number>();
  for (const p of parts) byStatus.set(p.status, (byStatus.get(p.status) ?? 0) + 1);
  const unreviewed = byStatus.get('proposal') ?? 0;
  const doubted = byStatus.get('doubted') ?? 0;
  return { total: parts.length, open: unreviewed + doubted, unreviewed, doubted, byStatus };
}

/** The holders with their parts, sorted by open parts, most first, then by name. */
export function byHolder(parts: Part[], label: (key: string) => string): [string, Part[]][] {
  const groups = new Map<string, Part[]>();
  for (const p of parts) groups.set(p.holder, [...(groups.get(p.holder) ?? []), p]);
  const open = (list: Part[]) => list.filter((p) => OPEN.has(p.status)).length;
  const collator = new Intl.Collator('de');
  return [...groups].sort((a, b) => open(b[1]) - open(a[1]) || collator.compare(label(a[0]), label(b[0])));
}

/** Position on the shared completeness axis in percent of its width: decade steps from 1 to one million. Zero, which
 * a logarithm cannot place, has its own labelled place at the left end, apart from 1. Beyond a million the dot stays
 * at the end of the axis and the number beside it says the rest. */
export const AXIS_DECADES = 6;
const AXIS_ONE = 10;
const AXIS_END = 94;
export const AXIS_ZERO = 1.5;
export function axisX(n: number): number {
  if (n <= 0) return AXIS_ZERO;
  return AXIS_ONE + ((AXIS_END - AXIS_ONE) * Math.min(Math.log10(n), AXIS_DECADES)) / AXIS_DECADES;
}

export interface Filter {
  status: Status | null;
  holder: string | null;
  producer: ProducerKind | null;
  state: SurveyKey | null;
  source: string | null;
}

/** Filters dim and never remove. Every filter set narrows the parts that stand in full. */
export function matches(p: Part, f: Filter): boolean {
  return (
    (f.status === null || p.status === f.status) &&
    (f.holder === null || p.holder === f.holder) &&
    (f.producer === null || p.producer === f.producer) &&
    (f.state === null || p.survey.has(f.state)) &&
    (f.source === null || p.source.key === f.source)
  );
}

export const filterActive = (f: Filter): boolean => Boolean(f.status || f.holder || f.producer || f.state || f.source);
