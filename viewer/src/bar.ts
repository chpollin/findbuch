// The head of the work page: the sentence that names the open parts and breaks them down, and the work bar with one
// cell per source part, which is legend and filter at once. Its second row holds pencil and ink as samples of
// themselves and the producer kinds as filters. With many parts the bar becomes one small bar per holder.
import type { PageContext } from './context.ts';
import { el, icon, statusCell } from './dom.ts';
import { cap } from './labels.ts';
import { breakdown, byHolder, OPEN, type Part, PRODUCER_KEYS, STATUS_KEYS } from './marks.ts';

/** Narrow screens show the holders with the most open parts as one line each and name the rest in one sentence,
 * since forty bars would push the list out of the first screen. */
export const NARROW_HOLDERS = 4;

function barCell(p: Part, ctx: PageContext): HTMLSpanElement {
  // A cell is a target of its own: one tab stop for all cells, the arrow keys move between them.
  const cell = statusCell(p.status);
  cell.removeAttribute('aria-hidden');
  cell.dataset.k = p.k;
  cell.setAttribute('role', 'button');
  cell.tabIndex = -1;
  cell.setAttribute('aria-label', `${ctx.partTitle(p)}, ${ctx.w.role[p.status].word}`);
  return cell;
}

export function renderHead(
  ctx: PageContext,
  lead: HTMLElement,
  bar: HTMLElement,
  samples: HTMLElement,
  holder: string | null,
): void {
  const { w, parts } = ctx;
  const b = breakdown(parts);
  lead.textContent = parts.length
    ? w.lead(w.num(b.open), w.num(b.total), w.num(b.unreviewed), w.num(b.doubted))
    : w.leadEmpty;
  bar.replaceChildren();
  samples.replaceChildren();
  if (!parts.length) return;

  let firstDecided = true;
  for (const status of STATUS_KEYS) {
    const mine = parts.filter((p) => p.status === status);
    if (!mine.length) continue;
    const group = el('div', { class: 'group' });
    if (!OPEN.has(status) && firstDecided) {
      group.classList.add('first-decided');
      firstDecided = false;
    }
    const word = cap(w.role[status].word);
    const key = el('button', {
      type: 'button',
      class: 'key',
      'data-status': status,
      'aria-pressed': 'false',
      'data-tip': w.role[status].tip,
    });
    // Doubted is the only strong mark of the page. Its key is the inverse label of the list, never a lone question
    // mark, which readers took for a help button.
    if (status === 'doubted') key.append(el('span', { class: 'doubted-label', text: word }));
    else key.append(statusCell(status), el('span', { class: 'key-word', text: word }));
    // The sentence above states the open counts and the cells of one bar can be counted, so a key carries a number
    // only for a decided status in the small multiples, where neither holds.
    if (ctx.multiples && !OPEN.has(status)) key.append(el('span', { class: 'key-count', text: w.num(mine.length) }));
    group.append(key);
    if (!ctx.multiples) group.append(el('div', { class: 'cells' }, ...mine.map((p) => barCell(p, ctx))));
    bar.append(group);
  }

  if (parts.some((p) => p.decided) && parts.some((p) => !p.decided)) {
    samples.append(
      el('span', { class: 'sample pencil', text: w.pencil }),
      el('span', { class: 'sample ink', text: w.ink }),
    );
  }
  // Every row carries its producer; the producer kinds of the legend filter the page.
  for (const kind of PRODUCER_KEYS) {
    if (!parts.some((p) => p.producer === kind)) continue;
    samples.append(
      el(
        'button',
        {
          type: 'button',
          class: `producer p-${kind}`,
          'data-producer': kind,
          'aria-pressed': 'false',
          'data-tip': w.role[kind].tip,
        },
        icon(kind),
        el('span', { text: cap(w.role[kind].word) }),
      ),
    );
  }
  // The holder is a column of the list and a filter; the filter stands in this row with the other filters, so that
  // the narrow screen, which hides the column, keeps it without a row of its own.
  const select = el('select', { id: 'holder-filter', class: 'holder-filter', 'aria-label': w.colHolder });
  select.append(el('option', { value: '', text: w.allHolders }));
  const collator = new Intl.Collator('de');
  const keys = [...new Set(parts.map((p) => p.holder))].sort((a, b) =>
    collator.compare(ctx.holderLabel(a), ctx.holderLabel(b)),
  );
  for (const k of keys) select.append(el('option', { value: k, text: ctx.holderLabel(k) }));
  select.value = holder ?? '';
  samples.append(select);
}

/** One bar per holder, sorted by open parts. Only here does the holder get position. */
export function renderMultiples(ctx: PageContext, host: HTMLElement): void {
  host.replaceChildren();
  host.hidden = !ctx.multiples || !ctx.parts.length;
  if (host.hidden) return;
  const { w } = ctx;
  const ordered = byHolder(ctx.parts, ctx.holderLabel);
  ordered.forEach(([holder, mine], i) => {
    const open = mine.filter((p) => OPEN.has(p.status)).length;
    const name = ctx.holderLabel(holder);
    const cells = el('span', { class: 'cells' });
    for (const status of STATUS_KEYS)
      for (const p of mine.filter((x) => x.status === status)) cells.append(barCell(p, ctx));
    host.append(
      el(
        'div',
        { class: `mult${i >= NARROW_HOLDERS ? ' beyond' : ''}`, 'data-holder': holder },
        el('span', { class: 'mult-name', text: name }),
        el('span', { class: 'mult-line', text: `${name}, ${w.openCount(w.num(open))}` }),
        cells,
      ),
    );
  });
  if (ordered.length > NARROW_HOLDERS)
    host.append(el('p', { class: 'mult-rest', text: w.restHolders(w.num(ordered.length - NARROW_HOLDERS)) }));
}
