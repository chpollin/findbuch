// DOM helpers and the wording of rows and proof states, shared by legend, table and detail. Text always enters the DOM
// through textContent, never as markup, since a projection is data from a build the page does not control.
import type { Holder, ProducerKind, Proof, Row, Source } from './contract.ts';
import { cap, dateWords, type RoleKey, type Words } from './labels.ts';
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

/** One sign of the mark language, drawn from the symbols in index.html. */
export function icon(mark: string): SVGSVGElement {
  const svg = document.createElementNS(SVG, 'svg');
  svg.setAttribute('class', `mark mark-${mark}`);
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  const use = document.createElementNS(SVG, 'use');
  use.setAttribute('href', `#m-${mark}`);
  svg.append(use);
  return svg;
}

/** The survey marks of a column in the order of the legend. */
export function surveyIcons(col: Column): SVGSVGElement[] {
  return SURVEY_KEYS.filter((k: SurveyKey) => col.survey.has(k)).map((k) => icon(k));
}

/**
 * A sign with its word. Where the model gives a definition short enough for one line, the pair takes it as its
 * tooltip and becomes focusable, so that the tooltip opens on focus too; otherwise the word alone names the sign.
 */
export function signed(signs: Node[], key: RoleKey, w: Words, text = cap(w.role[key].word), withTip = true) {
  const tip = withTip ? w.role[key].tip : null;
  const pair = el('span', { class: tip ? 'signed tipped' : 'signed' }, ...signs, el('span', { text }));
  if (tip) {
    pair.tabIndex = 0;
    pair.dataset.tip = tip;
  }
  return pair;
}

/**
 * The producer kind as sign and word. Content an LLM produced shows the sparkle with the fixed word KI or AI; the
 * role word KI-erzeugt or AI-generated is its accessible name, which contains the visible word.
 */
export function producerFace(kind: ProducerKind, w: Words, withTip = false): HTMLElement {
  if (kind === 'llmAgent') {
    const face = el('span', { class: 'ki', role: 'img', 'aria-label': cap(w.role.llmAgent.word) });
    face.append(icon('llmAgent'), el('span', { class: 'ki-word', 'aria-hidden': 'true', text: w.ai }));
    return face;
  }
  return signed([icon(kind)], kind, w, cap(w.role[kind].word), withTip);
}

export const sourceName = (src: Source): string => src.title ?? src.key;

/** The holder groups for several holders and for no holder take the words of the page, set as a name; a holder its own label. */
export const holderName = (holder: Holder | undefined, w: Words): string =>
  !holder ? '' : holder.kind === 'node' ? holder.label : cap(w.holders[holder.kind]);

/** What a row says in words, without its unit and proof state. */
export function rowWords(row: Row, w: Words): string {
  if (row.restricted) return w.restricted;
  if (row.kind === 'gap') return row.query ? `${w.rowState[row.state]} ${w.query(row.query)}` : w.rowState[row.state];
  const taken = row.taken ?? 0;
  if (row.inSource === null) return w.takenUncounted(taken);
  return w.takenOf(taken, row.inSource);
}

export const rowName = (row: Row, w: Words): string => row.part?.label ?? w.wholeSource;

/** The status of a proof as sign and word, with the latest decision of a person where there is one. */
export function statusLine(proof: Proof, w: Words, withTip = false): HTMLElement {
  const status = proof.status;
  const sign = [icon(status)];
  const verdict = w.role[status].word;
  const text = proof.decision ? w.decided(verdict, dateWords(proof.decision.on, w.lang), proof.decision.by) : verdict;
  return signed(sign, status, w, cap(text), withTip);
}

/** The full proof line of the detail: who produced the row, by kind and name, and its status. */
export function proofLine(proof: Proof, producerLabel: string | null, w: Words): HTMLElement {
  const line = el('span', { class: 'proof' });
  if (proof.producerKind) {
    line.append(producerFace(proof.producerKind, w));
    if (producerLabel) line.append(el('span', { class: 'datum', translate: 'no', text: producerLabel }));
  }
  line.append(statusLine(proof, w));
  return line;
}
