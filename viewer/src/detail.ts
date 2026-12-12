// The detail of one source part, opened directly below its row. It shows only what the row cannot: the kinds and all
// holders of the source with its address, who produced the part by name and version, who asserts it, how deep the
// survey describes, and the records of the source with their status, level and dating (yardstick rule 9).

import type { PageContext } from './context.ts';
import type { RecordItem } from './contract.ts';
import { el, icon, producerWord, statusCell } from './dom.ts';
import { cap } from './labels.ts';
import type { Part } from './marks.ts';

function datingWords(record: RecordItem, ctx: PageContext): string {
  const { w } = ctx;
  const dating = record.datings.find((d) => d.proof.status !== 'rejected');
  if (!dating) return w.undated;
  const span =
    dating.earliest === dating.latest ? (dating.earliest ?? '') : `${dating.earliest ?? '…'}–${dating.latest ?? '…'}`;
  // Words instead of the signs ≈ and [ ], which no legend explains.
  const marks = [
    dating.precision === 'approximate' ? w.approximate : dating.precision === 'uncertain' ? w.queried : '',
    dating.inferredBySource ? w.inferred : '',
  ];
  return [span, ...marks].filter(Boolean).join(', ');
}

export function partDetail(p: Part, ctx: PageContext): HTMLElement {
  const { w, data } = ctx;
  const lang = data.case.language;
  const src = p.source;

  // Kind first, then the holders, so that a kind never reads as one more holder.
  const holders = (src.holders.length ? src.holders : [src.holder]).map(ctx.holderLabel).join(', ');
  const kinds = src.kinds.join(', ');
  const longList = src.holders.length > 4;
  const holderText = longList ? w.num(src.holders.length) + (w.lang === 'de' ? ' Verwahrern' : ' holders') : holders;
  const where = el(
    'p',
    { class: 'where' },
    el('span', {
      lang,
      text: kinds
        ? ctx.holders.get(src.holder)?.kind === 'none'
          ? cap(kinds)
          : `${cap(kinds)} ${w.heldAt} ${holderText}`
        : longList
          ? ctx.holderLabel(src.holder)
          : holders,
    }),
  );
  if (src.address) where.append(' ', el('a', { href: src.address, text: w.sourceLink }));

  // Who produced the part, by name and version, and who asserts it; the producer kind stands in the row already.
  const proof = p.row.proof;
  const producer = proof.producer ? ctx.producers.get(proof.producer) : undefined;
  const made = el('p', { class: 'made' });
  const version = producer?.version?.startsWith('sha256:') ? null : producer?.version;
  const kind = proof.producerKind;
  const name = kind && producer?.label !== producerWord(kind, w) ? producer?.label : null;
  if (kind && (name || version)) {
    made.append(
      `${w.producedBy} `,
      icon(kind),
      el('span', {
        translate: 'no',
        text: [name ?? producerWord(kind, w), version].filter(Boolean).join(' '),
      }),
    );
  }
  const asserted = proof.asserter === 'source' ? w.sourceSays : proof.asserter === 'survey' ? w.ourSurvey : null;
  const level = p.row.deepestLevel ? data.levels.find((l) => l.key === p.row.deepestLevel)?.label : null;
  const notes = [asserted, level ? w.deepest(level) : null].filter(Boolean).join(', ');
  if (notes) made.append(made.childNodes.length ? `, ${notes}` : notes);

  const box = el('div', { class: 'detail' }, where, made.childNodes.length ? made : null);
  if (producer?.version?.startsWith('sha256:')) {
    box.append(
      el(
        'details',
        {},
        el('summary', { text: w.lang === 'de' ? 'Prüfsumme des Regelprogramms' : 'Producer checksum' }),
        el('code', { text: producer.version }),
      ),
    );
  }
  if (longList) {
    box.append(
      el(
        'details',
        {},
        el('summary', { text: w.lang === 'de' ? 'Alle Verwahrer der Quelle' : 'All holders of this source' }),
        el('p', { text: holders }),
      ),
    );
  }
  const records = ctx.recordsOf.get(src.key) ?? [];
  if (records.length) {
    const list = el('ul', { class: 'records' });
    for (const record of records) {
      const level = data.levels.find((l) => l.key === record.level)?.label;
      const status = record.proof.status;
      list.append(
        el(
          'li',
          { 'data-key': record.key },
          // The status of a record is its cell with the word for assistive technology and in a tooltip.
          el(
            'span',
            {
              class: 'record-status',
              role: 'img',
              tabindex: '0',
              'aria-label': cap(w.role[status].word),
              'data-tip': cap(w.role[status].word),
            },
            statusCell(status),
          ),
          el('span', {
            class: 'label',
            lang,
            text: record.identifier ? `${record.identifier}, ${record.label}` : record.label,
          }),
          el('span', { class: 'when', text: [level, datingWords(record, ctx)].filter(Boolean).join(', ') }),
        ),
      );
    }
    const heading = w.records(w.num(records.length));
    if (records.length > 10) {
      const scope = w.lang === 'de' ? 'Nachweise der gesamten Quelle' : 'Records of the entire source';
      box.append(
        el('details', {}, el('summary', { class: 'records-head', text: `${scope} (${w.num(records.length)})` }), list),
      );
    } else {
      box.append(el('p', { class: 'records-head', text: heading }), list);
    }
  }
  return box;
}
