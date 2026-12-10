// The table: lookup beside the landscape, and the whole view for a screen reader or a browser without WebGL 2. Every
// source and row with its numbers, grouped by holder, in the marks of the scene. A filter mutes rows and removes none,
// as in the scene, so that the table keeps its order and length under every filter.
import type { Holder, Row, Source } from './contract.ts';
import { el, icon, proofLine, rowName, sourceName, surveyIcons } from './dom.ts';
import type { Words } from './labels.ts';
import type { Column } from './marks.ts';

export interface TableContext {
  holders: Holder[];
  countUnit: string;
  sources: Source[];
  columns: Map<string, Column[]>;
  producerLabel: (key: string | null) => string | null;
  matches: (src: Source, col: Column | null) => boolean;
  selected: string | null;
  words: Words;
  language: 'de' | 'en';
  onSource: (key: string) => void;
  onHolder: (key: string) => void;
  onReset: () => void;
}

function numberCell(value: number | null): HTMLTableCellElement {
  const td = el('td', { class: 'num' });
  if (value !== null) td.append(el('span', { class: 'n', text: String(value) }));
  return td;
}

function rowCells(col: Column, ctx: TableContext): HTMLTableCellElement[] {
  const row: Row = col.row;
  const w = ctx.words;
  if (row.restricted) return [el('td'), el('td'), el('td'), el('td', { class: 'state', text: w.restricted }), el('td')];
  const state = el('td', { class: 'state' }, ...surveyIcons(col), el('span', { text: w.rowState[row.state] }));
  if (row.query) state.append(el('span', { class: 'hint', text: w.query(row.query) }));
  const proof = el(
    'td',
    { class: 'proof-cell' },
    proofLine(row.proof, ctx.producerLabel(row.proof.producer), w, ctx.language, true),
  );
  if (row.kind === 'gap') return [el('td'), el('td'), el('td'), state, proof];
  // The count unit of the case stands once in the header; a row names its unit only where it differs.
  return [
    el('td', { class: 'unit', text: row.unit && row.unit.key !== ctx.countUnit ? row.unit.label : '' }),
    numberCell(row.taken),
    numberCell(row.inSource),
    state,
    proof,
  ];
}

export function renderTable(table: HTMLTableElement, ctx: TableContext): void {
  const w = ctx.words;
  for (const body of table.querySelectorAll('tbody')) body.remove();
  const anyMatch = ctx.sources.some((s) => ctx.matches(s, null));
  if (!anyMatch && ctx.sources.length) {
    const reset = el('button', { type: 'button', class: 'reset', text: w.reset });
    reset.addEventListener('click', ctx.onReset);
    table.append(el('tbody', {}, el('tr', { class: 'empty-row' }, el('td', { colspan: '6' }, `${w.noMatch} `, reset))));
  }
  for (const holder of ctx.holders) {
    const members = ctx.sources.filter((s) => s.holder === holder.key);
    if (!members.length) continue;
    const link = el('a', { href: `#holder=${encodeURIComponent(holder.key)}`, text: holder.label });
    link.addEventListener('click', (event) => {
      event.preventDefault();
      ctx.onHolder(holder.key);
    });
    const note = [w.sources(members.length), holder.notKnowing.length ? w.unplaced : ''].filter(Boolean).join(', ');
    const body = el(
      'tbody',
      { 'aria-label': holder.label },
      el(
        'tr',
        { class: 'group', 'data-holder': holder.key },
        el(
          'th',
          { scope: 'rowgroup', colspan: '6' },
          el('span', {}, link, el('span', { class: 'group-count', text: note })),
        ),
      ),
    );
    for (const src of members) {
      const cols = ctx.columns.get(src.key) ?? [];
      const whole = cols.find((c) => c.row.whole) ?? null;
      const head = el('th', { scope: 'row' });
      const name = el('a', { href: `#source=${encodeURIComponent(src.key)}`, text: sourceName(src) });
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
      if (whole) tr.append(...rowCells(whole, ctx));
      else {
        const word = el('td', { class: 'state' }, el('span', { text: w.statement[src.statement] }));
        tr.append(el('td'), el('td'), el('td'), word, el('td'));
      }
      body.append(tr);
      for (const col of cols) {
        if (col === whole) continue;
        const part = el(
          'tr',
          { class: 'part', 'data-source': src.key, 'data-row': 'part', 'data-key': col.key },
          el('th', { scope: 'row', text: rowName(col.row, w) }),
          ...rowCells(col, ctx),
        );
        if (!ctx.matches(src, col)) part.classList.add('muted');
        body.append(part);
      }
    }
    table.append(body);
  }
}

/** The marks the legend shows next to a status word, for the head of the proof column. */
export const statusIcon = (status: string) => icon(status);
