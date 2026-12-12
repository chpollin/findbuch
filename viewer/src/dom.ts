// DOM helpers and the signs of the work page, shared by bar, list, matrix and detail. Text always enters the DOM
// through textContent, never as markup, since a projection is data from a build the page does not control.
import type { Holder, ProducerKind, Status } from './contract.ts';
import { cap, type Words } from './labels.ts';

type Child = Node | string | null | undefined | false;

export function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props: Record<string, string | null | undefined> = {},
  ...children: Child[]
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === null || v === undefined) continue;
    if (k === 'href' && !/^https?:\/\//i.test(v)) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else node.setAttribute(k, v);
  }
  for (const c of children) if (c) node.append(c);
  return node;
}

const SVG = 'http://www.w3.org/2000/svg';

export function svg(tag: string, attrs: Record<string, string | number> = {}, ...children: Node[]): SVGElement {
  const node = document.createElementNS(SVG, tag) as SVGElement;
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  node.append(...children);
  return node;
}

/** A sign drawn from the symbols in index.html, hidden from assistive technology since its word stands beside it. */
export function icon(mark: string, cls = 'sign'): SVGElement {
  const box = svg('svg', { class: `${cls} sign-${mark}`, 'aria-hidden': 'true', focusable: 'false' });
  box.append(svg('use', { href: `#m-${mark}` }));
  return box;
}

/** The status cell, one per source part in the bar and beside every row of the list. Filled black is doubted alone. */
export function statusCell(status: Status): HTMLSpanElement {
  return el('span', { class: `cell s-${status}`, 'aria-hidden': 'true' });
}

/** The break line that ends a completeness row whose extent nobody counted, and stands beside the word in the matrix. */
export function breakSign(): SVGElement {
  const fig = svg('svg', { class: 'break-sign', viewBox: '0 0 6 16', 'aria-hidden': 'true', focusable: 'false' });
  fig.append(svg('path', { class: 'break', d: 'M1 2L5 6.5L1 10L5 14' }));
  return fig;
}

/** The word of a producer kind: the fixed word KI or AI beside the sparkle, otherwise the role word. */
export const producerWord = (kind: ProducerKind, w: Words): string =>
  kind === 'llmAgent' ? w.ai : cap(w.role[kind].word);

/** The holder groups for several holders and for no holder take the words of the page; a holder its own label. */
export const holderName = (key: string, holders: Map<string, Holder>, w: Words): string => {
  const holder = holders.get(key);
  if (!holder) return key;
  return holder.kind === 'node' ? holder.label : w.holders[holder.kind];
};
