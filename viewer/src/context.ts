// What every part of the work page reads: the projection, the words of the interface and the parts in their order.
import type { Holder, Producer, Projection, RecordItem } from './contract.ts';
import { holderName } from './dom.ts';
import type { Words } from './labels.ts';
import { MULTIPLES_FROM, type Part, partsOf, sourceTitle } from './marks.ts';

export interface PageContext {
  data: Projection;
  w: Words;
  parts: Part[];
  byK: Map<string, Part>;
  holders: Map<string, Holder>;
  producers: Map<string, Producer>;
  recordsOf: Map<string, RecordItem[]>;
  /** One small bar per holder instead of one bar. */
  multiples: boolean;
  /** The stacked rows of a narrow screen, which write dates in numbers. */
  narrow: boolean;
  holderLabel: (key: string) => string;
  partTitle: (p: Part) => string;
  partLabel: (p: Part) => string;
}

export function contextOf(data: Projection, w: Words, narrow: boolean): PageContext {
  const parts = partsOf(data);
  const holders = new Map(data.holders.map((h) => [h.key, h]));
  const recordsOf = new Map<string, RecordItem[]>();
  for (const r of data.records) recordsOf.set(r.source, [...(recordsOf.get(r.source) ?? []), r]);
  const title = (p: Part) => (p.source.title === null ? w.withheld : sourceTitle(p.source));
  const partLabel = (p: Part) => {
    if (p.row.whole || !p.row.part) return w.whole;
    return p.row.restricted ? w.withheld : p.row.part.label;
  };
  return {
    data,
    w,
    parts,
    byK: new Map(parts.map((p) => [p.k, p])),
    holders,
    producers: new Map(data.producers.map((p) => [p.key, p])),
    recordsOf,
    multiples: parts.length >= MULTIPLES_FROM,
    narrow,
    holderLabel: (key) => holderName(key, holders, w),
    // A whole source is named by its title alone; a part follows the title after a colon.
    partTitle: (p) => (p.row.whole || !p.row.part ? title(p) : `${title(p)}: ${partLabel(p)}`),
    partLabel,
  };
}
