// The projection the viewer reads, as model/viewer.schema.json defines it and knowledge/viewer-contract.md explains it.
// The build validates every projection against the schema before it writes it. The page checks at load only the
// contract version and the structure it relies on, so that a file from another build fails visibly instead of drawing
// a wrong figure. Deliberate shortcut: no full schema validation in the browser, which would bring a validator
// library; upgrade path is a validator compiled from the schema at build time.

export const CONTRACT = 'findbuch-viewer/0.1';

export type Status = 'proposal' | 'confirmed' | 'confirmedByRule' | 'doubted' | 'rejected';
export type ProducerKind = 'llmAgent' | 'ruleProgram' | 'person';
export type RowState =
  | 'complete'
  | 'partlyTaken'
  | 'nothingTaken'
  | 'notCounted'
  | 'notChecked'
  | 'noResult'
  | 'absenceStated';
export type Statement = Exclude<RowState, 'noResult' | 'absenceStated'> | 'partsOnly' | 'noStatement';
export type NotKnowing =
  | 'absenceStated'
  | 'noResult'
  | 'notChecked'
  | 'partlyTaken'
  | 'notCounted'
  | 'nothingTaken'
  | 'undated'
  | 'unplaced'
  | 'notListed'
  | 'noHolderStatement';
export type Precision = 'exact' | 'approximate' | 'uncertain' | 'lowerBound' | 'upperBound';

export interface Term {
  key: string;
  label: string;
}

export interface Decision {
  verdict: 'confirmed' | 'doubted' | 'rejected';
  on: string;
  by: string | null;
}

export interface Proof {
  asserter: 'source' | 'survey' | null;
  producer: string | null;
  producerKind: ProducerKind | null;
  status: Status;
  decision: Decision | null;
}

export interface Producer {
  key: string;
  kind: ProducerKind;
  label: string | null;
  version: string | null;
}

export interface Holder {
  key: string;
  label: string;
  kind: 'node' | 'several' | 'none';
  place: { lat: number; lon: number } | null;
  notKnowing: 'unplaced'[];
  search: string;
  counts: { sources: number; byStatement: Record<string, number>; byStatus: Record<string, number> };
}

export interface Row {
  key: string;
  kind: 'reach' | 'gap';
  whole: boolean;
  part: { by: 'record' | 'text' | 'entity' | 'concept'; label: string } | null;
  unit: Term | null;
  taken: number | null;
  inSource: number | null;
  deepestLevel: string | null;
  state: RowState;
  query: string | null;
  notKnowing: NotKnowing | null;
  restricted: boolean;
  proof: Proof;
}

export interface Source {
  key: string;
  title: string | null;
  kinds: string[];
  address: string | null;
  holder: string;
  holders: string[];
  statement: Statement;
  restricted: boolean;
  search: string;
  rows: Row[];
}

export interface Dating {
  key: string;
  earliest: string | null;
  latest: string | null;
  precision: Precision | null;
  inferredBySource: boolean;
  refersTo: string | null;
  proof: Proof;
}

export interface Quantity {
  key: string;
  value: number;
  unit: Term;
  precision: Precision | null;
  refersTo: string | null;
  proof: Proof;
}

export interface RecordItem {
  key: string;
  source: string;
  label: string;
  identifier: string | null;
  level: string | null;
  within: string | null;
  holders: string[];
  selection: 'selected' | 'considered' | null;
  datings: Dating[];
  quantities: Quantity[];
  notKnowing: 'undated'[];
  proof: Proof;
  search: string;
}

export interface Link {
  key: string;
  kind: 'sameThing' | 'sameText' | 'copy' | 'partOf';
  records: string[];
  whole: string | null;
  original: string | null;
  proof: Proof;
}

export interface Projection {
  contract: string;
  case: { key: string; title: string; language: 'de' | 'en'; invented: boolean; countUnit: Term };
  release: 'local' | 'public';
  built: string;
  snapshot: { frozen: string | null; checksum: string | null };
  modelVersion: string;
  levels: Term[];
  producers: Producer[];
  holders: Holder[];
  sources: Source[];
  records: RecordItem[];
  links: Link[];
}

export interface CaseEntry {
  key: string;
  title: string;
  file: string;
}

const isObject = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const arrayAt = (o: Record<string, unknown>, k: string): unknown[] | null => (Array.isArray(o[k]) ? o[k] : null);

/** The problems that keep the page from relying on a projection, in words; empty when it can be drawn. */
export function contractProblems(data: unknown): string[] {
  if (!isObject(data)) return ['the file holds no JSON object'];
  const problems: string[] = [];
  if (data.contract !== CONTRACT) problems.push(`contract ${String(data.contract)} instead of ${CONTRACT}`);
  if (!isObject(data.case)) problems.push('no case');
  for (const k of ['levels', 'producers', 'holders', 'sources', 'records', 'links']) {
    if (!arrayAt(data, k)) problems.push(`no list ${k}`);
  }
  if (problems.length) return problems;
  const holders = new Set((data.holders as unknown[]).map((h) => (isObject(h) ? h.key : null)));
  const keys = new Set<unknown>();
  for (const src of data.sources as unknown[]) {
    if (!isObject(src) || typeof src.key !== 'string' || !Array.isArray(src.rows)) {
      problems.push('a source without key or rows');
      continue;
    }
    if (keys.has(src.key)) problems.push(`source ${src.key} twice`);
    keys.add(src.key);
    if (!holders.has(src.holder)) problems.push(`source ${src.key} under an unknown holder`);
  }
  return problems;
}
