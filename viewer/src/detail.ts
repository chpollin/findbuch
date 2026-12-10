// The detail beside the figure: what the selected source or holder states, with the proof state of every row and the
// records of the source. Heading, the holder line and one line per row; the records follow as a list. Every sentence
// stands here and nowhere else on the screen.
import type { Holder, Projection, RecordItem, Source } from './contract.ts';
import { el, icon, proofLine, rowName, rowWords, sourceName, surveyIcons } from './dom.ts';
import type { Words } from './labels.ts';
import type { Column } from './marks.ts';

export interface DetailContext {
  data: Projection;
  words: Words;
  holders: Map<string, Holder>;
  columns: Map<string, Column[]>;
  recordsOf: Map<string, RecordItem[]>;
  producerLabel: (key: string | null) => string | null;
  onClose: () => void;
}

function closeButton(ctx: DetailContext): HTMLButtonElement {
  const close = el('button', { type: 'button', class: 'icon close', 'aria-label': ctx.words.close });
  close.append(el('span', { 'aria-hidden': 'true', text: '×' }));
  close.addEventListener('click', ctx.onClose);
  return close;
}

function datingWords(record: RecordItem, ctx: DetailContext): string {
  const w = ctx.words;
  const dating = record.datings.find((d) => d.proof.status !== 'rejected');
  if (!dating) return w.undated;
  const span =
    dating.earliest === dating.latest ? (dating.earliest ?? '') : `${dating.earliest ?? '…'}–${dating.latest ?? '…'}`;
  const marks = [dating.precision && dating.precision !== 'exact' ? '≈' : '', dating.inferredBySource ? '[ ]' : '']
    .filter(Boolean)
    .join(' ');
  return [span, marks].filter(Boolean).join(' ');
}

/** With `withRows` false the rows stay out, since the table beside the detail already states each of them. */
export function sourceDetail(src: Source, ctx: DetailContext, withRows = true): Node[] {
  const w = ctx.words;
  const lang = ctx.data.case.language;
  const heading = el('h2', {});
  heading.append(src.address ? el('a', { href: src.address, text: sourceName(src) }) : sourceName(src));
  const holderNames = (src.holders.length ? src.holders : [src.holder]).map((k) => ctx.holders.get(k)?.label ?? k);
  const meta = el('p', { class: 'meta', text: [holderNames.join(', '), ...src.kinds].join(', ') });
  const rows = el('ul', { class: 'rows' });
  for (const col of ctx.columns.get(src.key) ?? []) {
    const row = col.row;
    const words =
      row.kind === 'reach' && !row.restricted ? `${rowWords(row, w)}, ${row.unit?.label ?? ''}` : rowWords(row, w);
    rows.append(
      el(
        'li',
        { 'data-key': row.key },
        el('span', { class: 'what' }, ...surveyIcons(col), el('span', { text: rowName(row, w) })),
        el('span', { class: 'words', text: words }),
        col.step > 1 ? el('span', { class: 'step', text: w.stepNote(col.step) }) : null,
        proofLine(row.proof, ctx.producerLabel(row.proof.producer), w, lang),
      ),
    );
  }
  const records = ctx.recordsOf.get(src.key) ?? [];
  const list = el('ul', { class: 'records' });
  for (const record of records) {
    const level = ctx.data.levels.find((l) => l.key === record.level)?.label;
    const status = record.proof.status;
    list.append(
      el(
        'li',
        { 'data-key': record.key },
        icon(status === 'confirmedByRule' ? 'confirmed' : status),
        el('span', {
          class: 'label',
          text: record.identifier ? `${record.identifier}, ${record.label}` : record.label,
        }),
        el('span', { class: 'when', text: [level, datingWords(record, ctx)].filter(Boolean).join(', ') }),
      ),
    );
  }
  return [
    el('div', { class: 'detail-head' }, heading, closeButton(ctx)),
    meta,
    withRows ? rows : null,
    records.length ? el('p', { class: 'list-head', text: `${w.records}, ${w.entries(records.length)}` }) : null,
    records.length ? list : null,
  ].filter((n) => n !== null);
}

export function holderDetail(holder: Holder, ctx: DetailContext): Node[] {
  const w = ctx.words;
  const list = el('ul', { class: 'rows' });
  for (const [statement, n] of Object.entries(holder.counts.byStatement)) {
    list.append(
      el(
        'li',
        {},
        el('span', { class: 'words', text: `${w.statement[statement as Source['statement']]}, ${w.sources(n)}` }),
      ),
    );
  }
  const meta = [w.sources(holder.counts.sources), holder.notKnowing.length ? w.unplaced : '']
    .filter(Boolean)
    .join(', ');
  return [
    el('div', { class: 'detail-head' }, el('h2', { text: holder.label }), closeButton(ctx)),
    el('p', { class: 'meta', text: meta }),
    list,
  ];
}
