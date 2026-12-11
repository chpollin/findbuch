// The table: lookup beside the landscape, and the whole view for a screen reader or a browser without WebGL 2. Every
// source and row with its numbers, grouped by holder, with the signs of the scene beside their words. A filter mutes
// rows and removes none, as in the scene, so that the table keeps its order and length under every filter. The origin
// most rows share stands once in the column head, and a row names its origin only where it differs (yardstick rule 7).
import type { Holder, ProducerKind, Row, Source } from './contract.ts';
import { el, holderName, producerFace, rowName, signed, sourceName, statusLine, surveyIcons } from './dom.ts';
import { cap, type Lang, type Words } from './labels.ts';
import type { Column } from './marks.ts';

export interface TableContext {
  holders: Holder[];
  countUnit: string;
  sources: Source[];
  columns: Map<string, Column[]>;
  matches: (src: Source, col: Column | null) => boolean;
  selected: string | null;
  words: Words;
  dataLang: Lang;
  onSource: (key: string) => void;
  onHolder: (key: string) => void;
  onReset: () => void;
}

export const TABLE_COLUMNS = 7;

/** The producer kind most rows share; the head of the origin column names it. */
export function dominantProducer(columns: Iterable<Column>): ProducerKind | null {
  const tally = new Map<ProducerKind, number>();
  for (const c of columns) if (c.producer) tally.set(c.producer, (tally.get(c.producer) ?? 0) + 1);
  return [...tally].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
}

export function tableHead(row: HTMLTableRowElement, w: Words, dominant: ProducerKind | null): void {
  const th = (text: string, cls = '') => el('th', { scope: 'col', class: cls, text });
  const origin = el('th', { scope: 'col', class: 'origin' }, w.originCol);
  if (dominant) origin.append(' ', producerFace(dominant, w), w.otherwiseMarked);
  row.replaceChildren(
    th(w.sourceCol),
    th(w.unitCol),
    th(w.takenCol, 'num'),
    th(w.inSourceCol, 'num'),
    th(w.stateCol),
    th(w.statusCol),
    origin,
  );
}

function numberCell(value: number | null, w: Words): HTMLTableCellElement {
  const td = el('td', { class: 'num' });
  if (value !== null) td.append(el('span', { class: 'n', text: w.num(value) }));
  return td;
}

function rowCells(col: Column, ctx: TableContext, dominant: ProducerKind | null): HTMLTableCellElement[] {
  const row: Row = col.row;
  const w = ctx.words;
  if (row.restricted)
    return [el('td'), el('td'), el('td'), el('td', { class: 'state', text: w.restricted }), el('td'), el('td')];
  const last = [...col.survey].at(-1);
  const state = el('td', { class: 'state' });
  // A state cell takes the definition of a role only where its word is that role's word, as for the gap states; a
  // summary of a reach such as partly taken is no role of the model and has no tooltip.
  const word = w.rowState[row.state];
  state.append(last ? signed(surveyIcons(col), last, w, cap(word), word === w.role[last].word) : word);
  if (row.query) state.append(el('span', { class: 'hint', text: w.query(row.query) }));
  const status = el('td', { class: 'status' }, statusLine(row.proof, w, true));
  const kind = row.proof.producerKind;
  const origin = el('td', { class: 'origin' }, kind && kind !== dominant ? producerFace(kind, w, true) : null);
  if (row.kind === 'gap') return [el('td'), el('td'), el('td'), state, status, origin];
  // The count unit of the case stands once in the header; a row names its unit only where it differs.
  return [
    el('td', { class: 'unit', text: row.unit && row.unit.key !== ctx.countUnit ? row.unit.label : '' }),
    numberCell(row.taken, w),
    numberCell(row.inSource, w),
    state,
    status,
    origin,
  ];
}

export function renderTable(table: HTMLTableElement, ctx: TableContext): void {
  const w = ctx.words;
  const dominant = dominantProducer([...ctx.columns.values()].flat());
  tableHead(table.querySelector('thead tr') as HTMLTableRowElement, w, dominant);
  for (const body of table.querySelectorAll('tbody')) body.remove();
  const anyMatch = ctx.sources.some((s) => ctx.matches(s, null));
  if (!anyMatch && ctx.sources.length) {
    const reset = el('button', { type: 'button', class: 'reset', text: w.reset });
    reset.addEventListener('click', ctx.onReset);
    table.append(
      el(
        'tbody',
        {},
        el('tr', { class: 'empty-row' }, el('td', { colspan: String(TABLE_COLUMNS) }, `${w.noMatch} `, reset)),
      ),
    );
  }
  for (const holder of ctx.holders) {
    const members = ctx.sources.filter((s) => s.holder === holder.key);
    if (!members.length) continue;
    const label = holderName(holder, w);
    const link = el('a', { href: `#holder=${encodeURIComponent(holder.key)}`, text: label });
    if (holder.kind === 'node') link.lang = ctx.dataLang;
    link.addEventListener('click', (event) => {
      event.preventDefault();
      ctx.onHolder(holder.key);
    });
    // The rows below show how many sources a holder has; the group names only a holder without a place.
    const body = el(
      'tbody',
      { 'aria-label': label },
      el(
        'tr',
        { class: 'group', 'data-holder': holder.key },
        el(
          'th',
          { scope: 'rowgroup', colspan: String(TABLE_COLUMNS) },
          el(
            'span',
            {},
            link,
            holder.notKnowing.length ? el('span', { class: 'group-count', text: w.unplaced }) : null,
          ),
        ),
      ),
    );
    for (const src of members) {
      const cols = ctx.columns.get(src.key) ?? [];
      const whole = cols.find((c) => c.row.whole) ?? null;
      const head = el('th', { scope: 'row' });
      const name = el('a', {
        href: `#source=${encodeURIComponent(src.key)}`,
        text: sourceName(src),
        lang: ctx.dataLang,
      });
      name.addEventListener('click', (event) => {
        event.preventDefault();
        ctx.onSource(src.key);
      });
      head.append(name);
      if (src.restricted) head.append(el('span', { class: 'hint', text: w.restricted }));
      const tr = el('tr', { class: 'source', 'data-source': src.key, 'data-row': whole ? 'whole' : 'source' }, head);
      if (whole) tr.dataset.key = whole.key;
      if (src.key === ctx.selected) tr.classList.add('selected');
      // A source without a row of its own as a whole stays bright while one of its parts matches.
      const bright = whole
        ? ctx.matches(src, whole)
        : cols.length
          ? cols.some((c) => ctx.matches(src, c))
          : ctx.matches(src, null);
      if (!bright) tr.classList.add('muted');
      if (whole) tr.append(...rowCells(whole, ctx, dominant));
      else {
        const word = el('td', { class: 'state' }, el('span', { text: cap(w.statement[src.statement]) }));
        tr.append(el('td'), el('td'), el('td'), word, el('td'), el('td'));
      }
      body.append(tr);
      for (const col of cols) {
        if (col === whole) continue;
        const part = el(
          'tr',
          { class: 'part', 'data-source': src.key, 'data-row': 'part', 'data-key': col.key },
          el('th', { scope: 'row', text: rowName(col.row, w) }),
          ...rowCells(col, ctx, dominant),
        );
        if (!ctx.matches(src, col)) part.classList.add('muted');
        body.append(part);
      }
    }
    table.append(body);
  }
}
