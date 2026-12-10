// DOM helpers and the wording of rows and proof states, shared by legend, table and detail. Text always enters the DOM
// through textContent, never as markup, since a projection is data from a build the page does not control.
import type { Proof, Row, Source } from './contract.ts';
import { dateWords, type Words } from './labels.ts';
import type { Column, SurveyKey } from './marks.ts';
import { SURVEY_KEYS } from './marks.ts';

type Child = Node | string | null | undefined | false;

export function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props: Record<string, string> = {},
  ...children: Child[]
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else node.setAttribute(k, v);
  }
  for (const c of children) if (c) node.append(c);
  return node;
}

const SVG = 'http://www.w3.org/2000/svg';

/** One mark of the language, drawn from the symbols in index.html. */
export function icon(mark: string): SVGSVGElement {
  const svg = document.createElementNS(SVG, 'svg');
  svg.setAttribute('class', `mark mark-${mark}`);
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('viewBox', '0 0 20 20');
  const use = document.createElementNS(SVG, 'use');
  use.setAttribute('href', `#m-${mark}`);
  svg.append(use);
  return svg;
}

/** The survey marks of a column in the order of the legend. */
export function surveyIcons(col: Column): SVGSVGElement[] {
  return SURVEY_KEYS.filter((k: SurveyKey) => col.survey.has(k)).map((k) => icon(k));
}

export const sourceName = (src: Source): string => src.title ?? src.key;

/** What a row says in words, without its unit and proof state. */
export function rowWords(row: Row, w: Words): string {
  if (row.restricted) return w.restricted;
  if (row.kind === 'gap') return row.query ? `${w.rowState[row.state]} ${w.query(row.query)}` : w.rowState[row.state];
  const taken = row.taken ?? 0;
  if (row.inSource === null) return `${w.survey.taken} ${w.takenUncounted(taken)}`;
  return `${w.survey.taken} ${w.takenOf(taken, row.inSource)}`;
}

export const rowName = (row: Row, w: Words): string => row.part?.label ?? w.wholeSource;

/**
 * The proof state in one line: glyph and producer, status, and the latest decision of a person where there is one.
 * Compact for the table: the producer only as its glyph with the word for screen readers, its name stays in the detail.
 */
export function proofLine(
  proof: Proof,
  producerLabel: string | null,
  w: Words,
  language: 'de' | 'en',
  compact = false,
): HTMLElement {
  const line = el('span', { class: 'proof' });
  if (proof.producerKind) {
    const word = w.producer[proof.producerKind];
    line.append(
      icon(proof.producerKind),
      compact ? el('span', { class: 'sr-only', text: word }) : el('span', { text: w.producedBy(word, producerLabel) }),
    );
  }
  line.append(icon(proof.status === 'confirmedByRule' ? 'confirmed' : proof.status));
  const verdict = w.status[proof.status];
  if (proof.decision) {
    line.append(el('span', { text: w.decided(verdict, dateWords(proof.decision.on, language), proof.decision.by) }));
  } else line.append(el('span', { text: verdict }));
  return line;
}
