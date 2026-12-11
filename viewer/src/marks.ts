// The mark language of the landscape and its scaling, shared by the scene, the legend, the table and the detail. Pure
// functions without DOM, so that the tests and the acceptance can name what they compute (knowledge/interface-plan.md,
// Encoding of proof state and not-knowing; knowledge/design.md, Mark language).
//
// Three channels, each for one attribute:
//   survey state  the form of the marks: solid entries taken, hollow entries only in the source, a dotted cap for a
//                 count nobody made, a wireframe for a source or part nobody checked, a slot on the floor with a cross
//                 for a search without result and with a dash for an absence the source states
//   status        the texture of every solid mark and of the plate under every column: solid confirmed, hatched
//                 proposal, light hatched with a question mark doubted; rejected rows are not drawn unless the
//                 reader filters for them, and then as a dashed outline
//   producer      a glyph above the column: outlined circle person, outlined square rule program, violet sparkle LLM
//
// Scaling: one mark stands for `step` entries, the smallest power of ten that keeps a column at CAP marks or fewer. A
// mark of ten entries has ten times the volume of a mark of one, so volume stays proportional to entries, and a
// remainder below the step is one smaller mark of its own volume. An unknown extent never gets a height of its own.
import type { ProducerKind, Row, Source, Status } from './contract.ts';

export const CAP = 100;
export const PER_LAYER = 9;
export const CAP_LAYERS = 3;

export type SurveyKey = 'taken' | 'inSource' | 'notCounted' | 'notChecked' | 'noResult' | 'absenceStated';
export const SURVEY_KEYS: SurveyKey[] = ['taken', 'inSource', 'notCounted', 'notChecked', 'noResult', 'absenceStated'];
export const STATUS_KEYS: Status[] = ['confirmed', 'proposal', 'doubted', 'rejected'];
export const PRODUCER_KEYS: ProducerKind[] = ['person', 'ruleProgram', 'llmAgent'];

/** The texture of a status in the scene. Confirmed by rule never occurs on a reach or gap (FR-11). */
export type Texture = 'solid' | 'hatched' | 'light' | 'outline';
export function textureOf(status: Status): Texture {
  if (status === 'confirmed' || status === 'confirmedByRule') return 'solid';
  if (status === 'doubted') return 'light';
  if (status === 'rejected') return 'outline';
  return 'hatched';
}

export interface Column {
  key: string;
  row: Row;
  solid: number;
  hollow: number;
  cap: boolean;
  frame: boolean;
  slot: 'x' | 'dash' | null;
  step: number;
  survey: Set<SurveyKey>;
  status: Status;
  producer: ProducerKind | null;
}

export function stepFor(entries: number): number {
  let step = 1;
  while (Math.ceil(entries / step) > CAP) step *= 10;
  return step;
}

/** The survey forms of one row. A reach that took nothing from a counted source is all hollow. */
function formsOf(row: Row): Pick<Column, 'solid' | 'hollow' | 'cap' | 'frame' | 'slot'> {
  const forms = { solid: 0, hollow: 0, cap: false, frame: false, slot: null as Column['slot'] };
  if (row.kind === 'reach') {
    const taken = row.taken ?? 0;
    forms.solid = taken;
    if (row.inSource === null) forms.cap = true;
    else forms.hollow = Math.max(row.inSource - taken, 0);
  } else if (row.state === 'noResult') forms.slot = 'x';
  else if (row.state === 'absenceStated') forms.slot = 'dash';
  else forms.frame = true;
  return forms;
}

export function surveyOf(col: Pick<Column, 'solid' | 'hollow' | 'cap' | 'frame' | 'slot'>): Set<SurveyKey> {
  const keys = new Set<SurveyKey>();
  if (col.solid > 0) keys.add('taken');
  if (col.hollow > 0) keys.add('inSource');
  if (col.cap) keys.add('notCounted');
  if (col.frame) keys.add('notChecked');
  if (col.slot === 'x') keys.add('noResult');
  if (col.slot === 'dash') keys.add('absenceStated');
  return keys;
}

/** The columns of one source, one per row in the order of the projection, the whole source first. */
export function columnsOf(src: Source): Column[] {
  return src.rows.map((row) => {
    const forms = formsOf(row);
    return {
      key: row.key,
      row,
      ...forms,
      step: stepFor(forms.solid + forms.hollow),
      survey: surveyOf(forms),
      status: row.proof.status,
      producer: row.proof.producerKind,
    };
  });
}

export interface Mark {
  style: 'solid' | 'hollow';
  weight: number;
}

/** The marks of one column in stacking order: full marks of `step` entries, and a smaller mark for a remainder. */
export function marksOf(col: Column): Mark[] {
  const marks: Mark[] = [];
  for (const style of ['solid', 'hollow'] as const) {
    const n = col[style];
    for (let i = 0; i < Math.floor(n / col.step); i += 1) marks.push({ style, weight: col.step });
    if (n % col.step) marks.push({ style, weight: n % col.step });
  }
  return marks;
}

/** Same folding as fold() in tools/build_projection.py: lower case, umlauts folded, diacritics stripped. */
export const fold = (text: string): string =>
  text
    .toLowerCase()
    .replaceAll('ä', 'ae')
    .replaceAll('ö', 'oe')
    .replaceAll('ü', 'ue')
    .replaceAll('ß', 'ss')
    .normalize('NFD')
    .replace(/\p{M}/gu, '');
