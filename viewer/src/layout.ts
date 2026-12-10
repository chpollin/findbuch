// The floor plan of the landscape, without any 3D library, so that the tests can check it. Every holder is a plate on
// the floor, every source a plot of columns on its plate, every row of a source one column of its plot.
//
// Two floor plans, chosen by the data (knowledge/interface-plan.md, V1). When at least one holder has a place, plates
// of placed holders stand at their position, north to the back, pushed apart until none overlaps, and the plates of
// holders without a place, of sources with several holders and of sources without one stand in a block to the right
// of the map. Otherwise all plates are packed in rows. Plate size, order and distance carry no quantity; only the marks do.
import type { Holder, Source } from './contract.ts';
import { CAP_LAYERS, type Column, marksOf, PER_LAYER } from './marks.ts';

const SIDE = Math.sqrt(PER_LAYER);
export const NOMINAL = 3;
const COLUMN_GAP = 0.7;
const PLOT_GAP = 1.8;
const PLATE_PAD = 1.6;
const PLATE_GAP = 3;
const STRIP_GAP = 6;

export interface ColumnPlace {
  col: Column;
  pitch: number;
  x: number;
  z: number;
  w: number;
  d: number;
  height: number;
}

export interface Plot {
  src: Source;
  index: number;
  cols: ColumnPlace[];
  x: number;
  z: number;
  w: number;
  d: number;
  top: number;
}

export interface Plate {
  holder: Holder;
  plots: Plot[];
  x: number;
  z: number;
  w: number;
  d: number;
  placed: boolean;
}

interface Box {
  x: number;
  z: number;
  w: number;
  d: number;
}

/** Items in rows of a target width, left to right and front to back; sets x and z and returns the block size. */
function shelf(items: Box[], target: number, gap: number): { w: number; d: number } {
  let x = 0;
  let z = 0;
  let row = 0;
  let width = 0;
  for (const it of items) {
    if (x > 0 && x + it.w > target) {
      z += row + gap;
      x = 0;
      row = 0;
    }
    it.x = x;
    it.z = z;
    x += it.w + gap;
    row = Math.max(row, it.d);
    width = Math.max(width, x - gap);
  }
  return { w: width, d: z + row };
}

/** Rows as close to a square as the items allow. */
function square(items: Box[], gap: number, aspect = 1): { w: number; d: number } {
  if (!items.length) return { w: 0, d: 0 };
  const widest = Math.max(...items.map((it) => it.w));
  const all = items.reduce((a, it) => a + it.w + gap, -gap);
  let best = { score: Infinity, target: all };
  for (let i = 0; i <= 40; i += 1) {
    const target = widest * (all / widest) ** (i / 40);
    const size = shelf(items, target, gap);
    const score = Math.max(size.w / aspect, size.d);
    if (score < best.score - 1e-9) best = { score, target };
  }
  return shelf(items, best.target, gap);
}

export function columnPlace(col: Column): ColumnPlace {
  const pitch = Math.cbrt(col.step);
  const marks = marksOf(col).length;
  const layers = Math.ceil(marks / PER_LAYER) + (col.cap ? CAP_LAYERS : 0);
  const height = col.frame ? NOMINAL : col.slot ? 0.1 : Math.max(layers, 0.2) * pitch;
  // A wireframe and a slot keep a minimum footprint, so that a source nobody checked is never smaller than one mark.
  const side = Math.max(SIDE * pitch, col.frame || col.slot ? SIDE : 0);
  return { col, pitch, x: 0, z: 0, w: side, d: side, height };
}

function plotOf(src: Source, index: number, cols: Column[]): Plot {
  const places = cols.map(columnPlace);
  const size = square(places, COLUMN_GAP);
  const top = Math.max(NOMINAL, ...places.map((c) => c.height));
  return { src, index, cols: places, x: 0, z: 0, w: Math.max(size.w, SIDE), d: Math.max(size.d, SIDE), top };
}

/** Separates overlapping plates of placed holders by pushing each pair apart along the axis of least overlap. */
function separate(plates: Plate[]): void {
  for (let round = 0; round < 200; round += 1) {
    let moved = false;
    for (let i = 0; i < plates.length; i += 1) {
      for (let j = i + 1; j < plates.length; j += 1) {
        const a = plates[i] as Plate;
        const b = plates[j] as Plate;
        const ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) + PLATE_GAP;
        const oz = Math.min(a.z + a.d, b.z + b.d) - Math.max(a.z, b.z) + PLATE_GAP;
        if (ox <= 0 || oz <= 0) continue;
        moved = true;
        if (ox < oz) {
          const s = (a.x + a.w / 2 < b.x + b.w / 2 ? -ox : ox) / 2;
          a.x += s;
          b.x -= s;
        } else {
          const s = (a.z + a.d / 2 < b.z + b.d / 2 ? -oz : oz) / 2;
          a.z += s;
          b.z -= s;
        }
      }
    }
    if (!moved) return;
  }
}

/**
 * The floor plan for the holders and their sources. `columns` gives the drawn columns of each source; a source whose
 * columns are all hidden still stands as an empty plot, so that its holder keeps its plate.
 */
export function layout(holders: Holder[], sources: Source[], columns: Map<string, Column[]>, aspect: number): Plate[] {
  const plates: Plate[] = holders.map((holder) => ({ holder, plots: [], x: 0, z: 0, w: 0, d: 0, placed: false }));
  const plateOf = new Map(plates.map((p) => [p.holder.key, p]));
  sources.forEach((src, index) => {
    plateOf.get(src.holder)?.plots.push(plotOf(src, index, columns.get(src.key) ?? []));
  });
  for (const plate of plates) {
    plate.plots.sort((a, b) => b.d - a.d || a.index - b.index);
    const size = square(plate.plots, PLOT_GAP);
    plate.w = size.w + 2 * PLATE_PAD;
    plate.d = size.d + 2 * PLATE_PAD;
  }
  const placed = plates.filter((p) => p.holder.place);
  const strip = plates.filter((p) => !p.holder.place);
  if (placed.length) {
    const lat0 = placed.reduce((a, p) => a + (p.holder.place?.lat ?? 0), 0) / placed.length;
    const cos = Math.cos((lat0 * Math.PI) / 180);
    const pts = placed.map((p) => ({ x: (p.holder.place?.lon ?? 0) * cos, z: -(p.holder.place?.lat ?? 0) }));
    // Degrees to floor units: the closest two places stand a plate apart; separate() resolves what overlaps still.
    const size = Math.max(...placed.map((p) => Math.max(p.w, p.d)));
    let nearest = Infinity;
    for (let i = 0; i < pts.length; i += 1) {
      for (let j = i + 1; j < pts.length; j += 1) {
        const a = pts[i] as { x: number; z: number };
        const b = pts[j] as { x: number; z: number };
        nearest = Math.min(nearest, Math.hypot(a.x - b.x, a.z - b.z));
      }
    }
    const scale = Number.isFinite(nearest) && nearest > 0 ? (size + PLATE_GAP) / nearest : 1;
    placed.forEach((p, i) => {
      const pt = pts[i] as { x: number; z: number };
      p.x = pt.x * scale - p.w / 2;
      p.z = pt.z * scale - p.d / 2;
      p.placed = true;
    });
    separate(placed);
    const minX = Math.min(...placed.map((p) => p.x));
    const minZ = Math.min(...placed.map((p) => p.z));
    for (const p of placed) {
      p.x -= minX;
      p.z -= minZ;
    }
    // The strip stands to the right of the map, front edges aligned. The camera looks from the left front, so a tall
    // tower in the strip hides only the empty floor behind it and never a placed holder.
    const width = Math.max(...placed.map((p) => p.x + p.w));
    const front = Math.max(...placed.map((p) => p.z + p.d));
    const block = shelf(strip, Math.max(...strip.map((p) => p.w)), PLATE_GAP);
    for (const p of strip) {
      p.x += width + STRIP_GAP;
      p.z += front - block.d;
    }
  } else {
    const held = plates.filter((p) => p.holder.kind === 'node').sort((a, b) => b.d - a.d);
    const rest = plates.filter((p) => p.holder.kind !== 'node');
    const block = square(held, PLATE_GAP, aspect);
    shelf(rest, Math.max(block.w, ...rest.map((p) => p.w)), PLATE_GAP);
    for (const p of rest) p.z += held.length ? block.d + STRIP_GAP : 0;
  }
  for (const plate of plates) {
    for (const plot of plate.plots) {
      plot.x += plate.x + PLATE_PAD;
      plot.z += plate.z + PLATE_PAD;
    }
  }
  return plates;
}
