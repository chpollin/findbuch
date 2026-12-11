// The work list: one row per source part, grouped and sorted by status, with the columns source and part, holder,
// producer, judgement and completeness. The review state of every row is pencil or ink: graphite for a part no person
// has judged, ink for what a person judged. A row opens its detail directly below itself.

import type { PageContext } from './context.ts';
import type { Row } from './contract.ts';
import { partDetail } from './detail.ts';
import { breakSign, el, icon, producerWord, statusCell, svg } from './dom.ts';
import { cap } from './labels.ts';
import { AXIS_DECADES, axisX, nkOf, type Part } from './marks.ts';

export const LIST_COLUMNS = 5;

/** Completeness: a dot at the entries taken and a back wall at the extent of the source, both on the shared axis. An
 * unknown extent has no wall and ends in a break line after the dot. */
function completeness(row: Row): SVGElement {
  const fig = svg('svg', { class: 'axis-row', 'aria-hidden': 'true', focusable: 'false' });
  const x = axisX(row.taken ?? 0);
  if (row.inSource !== null) {
    const wx = axisX(row.inSource);
    fig.append(svg('line', { class: 'wall', x1: `${wx}%`, x2: `${wx}%`, y1: 1, y2: 15 }));
  } else {
    const at = svg('svg', { x: `${x}%`, y: 0, width: 12, height: 16, overflow: 'visible' });
    at.append(svg('path', { class: 'break', d: 'M6 2L10 6.5L6 10L10 14' }));
    fig.append(at);
  }
  fig.append(svg('circle', { class: 'dot', cx: `${x}%`, cy: 8, r: 3.5 }));
  return fig;
}

function axisHead(ctx: PageContext): SVGElement {
  const fig = svg('svg', { class: 'axis-head', 'aria-hidden': 'true', focusable: 'false' });
  // Ticks at every decade and labels at 0, 1, 100, 10 000 and one million; a label at every decade would collide. The
  // narrow layout hides the scale.
  const labelled = new Map<number, string>([
    [0, 'l-zero'],
    [1, 'l-one'],
    [100, 'l-hundred'],
    [10000, 'l-tenthousand'],
    [10 ** AXIS_DECADES, 'l-million'],
  ]);
  for (let d = -1; d <= AXIS_DECADES; d += 1) {
    const n = d < 0 ? 0 : 10 ** d;
    const x = `${axisX(n)}%`;
    fig.append(svg('line', { class: 'tick', x1: x, x2: x, y1: 14, y2: 18 }));
    const cls = labelled.get(n);
    if (!cls) continue;
    const t = svg('text', { x, y: 11, class: cls, 'text-anchor': 'middle' });
    t.textContent = n === 10 ** AXIS_DECADES ? ctx.w.million : ctx.w.num(n).replace(/ /g, ' ');
    fig.append(t);
  }
  return fig;
}

/** The visible key of the axis, drawn once in the column head with the marks it explains, and the count unit. */
function axisKey(ctx: PageContext): HTMLElement {
  const dot = svg('svg', { class: 'key-mark', viewBox: '0 0 10 16', 'aria-hidden': 'true', focusable: 'false' });
  dot.append(svg('circle', { class: 'dot', cx: 5, cy: 8, r: 3.5 }));
  const wall = svg('svg', { class: 'key-mark', viewBox: '0 0 10 16', 'aria-hidden': 'true', focusable: 'false' });
  wall.append(svg('line', { class: 'wall', x1: 5, x2: 5, y1: 1, y2: 15 }));
  return el(
    'span',
    { class: 'axis-key' },
    `${ctx.data.case.countUnit.label}: `,
    dot,
    ctx.w.taken,
    ' ',
    wall,
    ctx.w.extent,
    // The break stands in rows whose extent nobody counted; it gets its key here once, beside dot and wall.
    ...(ctx.data.sources.some((s) => s.rows.some((r) => r.kind === 'reach' && r.inSource === null))
      ? [' ', breakSign(), ctx.w.role.notCounted.word]
      : []),
  );
}

function countText(row: Row, ctx: PageContext): HTMLElement {
  const { w } = ctx;
  const unit =
    row.unit && row.unit.key !== ctx.data.case.countUnit.key
      ? el('span', { lang: ctx.data.case.language, text: ` ${row.unit.label}` })
      : null;
  const taken = w.num(row.taken ?? 0);
  if (row.inSource === null) {
    // The narrow stacked rows of a dense case run out of words; there the uncounted extent takes its short form.
    return el(
      'span',
      { class: 'count' },
      el('span', { class: 'count-long' }, `${taken} ${w.taken}`, unit, `, ${w.extentNotCounted}`),
      el('span', { class: 'count-short', text: `${taken}, ${w.extentShort}` }),
    );
  }
  return el('span', { class: 'count' }, `${taken} ${w.of} ${w.num(row.inSource)}`, unit);
}

/** A kind of not-knowing in words: the survey speaks for its search, the source for its own stated absence. */
export function nkWords(p: Part, ctx: PageContext, inMatrix: boolean): HTMLElement | null {
  const { w } = ctx;
  const kind = nkOf(p.row);
  const label = ctx.partLabel(p);
  if (kind === 'notCounted') return el('span', { class: 'nk nk-notCounted' }, breakSign(), label);
  if (kind === 'notChecked')
    return el('span', { class: 'nk nk-notChecked', text: inMatrix ? label : w.role.notChecked.word });
  if (kind === 'noResult') {
    const word = w.role.noResult.word;
    if (p.row.query)
      return el('span', { class: 'nk nk-noResult', text: `${w.searchFor(w.quote(p.row.query))} ${word}` });
    return el('span', {
      class: 'nk nk-noResult',
      text: inMatrix ? `${label}: ${w.queryMissing}` : `${w.ourSearch} ${word}, ${w.queryMissing}`,
    });
  }
  if (kind === 'absenceStated') {
    // In the matrix the group head says who speaks; in the list the words say it.
    if (inMatrix) return el('span', { class: 'nk nk-absenceStated' }, el('i', { text: label }), ` ${w.absent}`);
    return el('span', { class: 'nk nk-absenceStated' }, `${w.sourceSays}: `, el('i', { text: w.absent }));
  }
  return null;
}

function judgement(p: Part, ctx: PageContext): string | null {
  const d = p.decided;
  if (!d) return null;
  const { w } = ctx;
  return [
    `${w.role[d.verdict].word}${d.by ? ` ${w.by} ${d.by}` : ''}`,
    w.date(d.on, ctx.narrow),
    p.status === 'doubted' ? w.unsettled : '',
  ]
    .filter(Boolean)
    .join(', ');
}

function partRow(p: Part, ctx: PageContext, open: boolean): HTMLTableRowElement {
  const { w } = ctx;
  const title = ctx.partTitle(p);
  const inner = el('div', { class: 'in' });
  // A doubted part carries the inverse black label in place of its cell, the only strong mark of the page.
  if (p.status === 'doubted')
    inner.append(el('span', { class: 'doubted-label', lang: ctx.data.case.language, text: title }));
  else inner.append(statusCell(p.status), el('span', { class: 't', lang: ctx.data.case.language, text: title }));
  // The status word stays for assistive technology, which does not see the cell or the label.
  inner.append(el('span', { class: 'sr-only', text: `, ${w.role[p.status].word}` }));

  const kind = p.producer;
  const producer = el('td', { class: 'c-producer' });
  if (kind) {
    producer.append(icon(kind));
    // The sparkle stands alone in rows an LLM produced; a rule program or a person stands with sign and word.
    producer.append(el('span', { class: kind === 'llmAgent' ? 'sr-only' : 'pword', text: producerWord(kind, w) }));
  }
  // On a narrow screen the producer word of a row that no LLM produced moves into this line, as a clause of its own
  // with its verb, so that it never reads as the name of the person who judged.
  const said = judgement(p, ctx);
  const decided = el('td', { class: `c-decided${said || (kind && kind !== 'llmAgent') ? '' : ' is-empty'}` });
  if (kind && kind !== 'llmAgent')
    decided.append(
      el('span', {
        class: 'pword-narrow',
        'aria-hidden': 'true',
        text: `${w.producedBy} ${producerWord(kind, w)}${said ? ', ' : ''}`,
      }),
    );
  if (said) decided.append(el('span', { class: 'decided-text', text: said }));

  const complete = el('div', { class: 'in' });
  if (p.row.restricted) complete.append(el('span', { text: w.restricted }));
  else if (p.row.kind === 'reach') complete.append(completeness(p.row), countText(p.row, ctx));
  else {
    const words = nkWords(p, ctx, false);
    if (words) complete.append(words);
  }

  const tr = el(
    'tr',
    {
      class: `part ${p.decided ? 'ink' : 'pencil'} st-${p.status}`,
      tabindex: '0',
      'data-k': p.k,
      'data-source': p.source.key,
      'aria-expanded': String(open),
      'aria-controls': open ? `detail-${p.k}` : null,
    },
    el('td', { class: 'c-source' }, inner),
    el('td', { class: 'c-holder', text: ctx.holderLabel(p.holder) }),
    producer,
    decided,
    el('td', { class: 'c-complete' }, complete),
  );
  return tr;
}

export function renderList(ctx: PageContext, table: HTMLTableElement, openPart: string | null) {
  const { w } = ctx;
  table.replaceChildren();
  if (!ctx.parts.length) return;

  const colgroup = el('colgroup');
  for (const c of ['c-source', 'c-holder', 'c-producer', 'c-decided', 'c-complete'])
    colgroup.append(el('col', { class: c }));
  const head = el(
    'tr',
    {},
    el('th', { class: 'c-source', scope: 'col', text: w.colSource }),
    el('th', { class: 'c-holder', scope: 'col', text: w.colHolder }),
    el('th', { class: 'c-producer', scope: 'col', text: w.colProducer }),
    el('th', { class: 'c-decided', scope: 'col', text: w.colDecided }),
    el('th', { class: 'c-complete', scope: 'col', 'data-tip': w.axisTip, tabindex: '0' }, axisKey(ctx), axisHead(ctx)),
  );
  table.append(colgroup, el('thead', {}, head));

  const body = el('tbody');
  let current: string | null = null;
  for (const p of ctx.parts) {
    if (p.status !== current) {
      current = p.status;
      body.append(
        el(
          'tr',
          { class: 'status-row', 'data-status': current },
          el(
            'th',
            { colspan: String(LIST_COLUMNS), scope: 'rowgroup' },
            statusCell(p.status),
            cap(w.role[p.status].word),
          ),
        ),
      );
    }
    const open = p.k === openPart;
    body.append(partRow(p, ctx, open));
    if (open)
      body.append(
        el(
          'tr',
          { class: 'detail-row', 'data-detail': p.k },
          el('td', { colspan: String(LIST_COLUMNS), id: `detail-${p.k}` }, partDetail(p, ctx)),
        ),
      );
  }
  table.append(body);
}
