import { useEffect, useRef } from 'react';
import type { Extra, Item, Slot } from './catalog.ts';
import type { Stage } from './stage.ts';

// the labels around the piece, like a loadout screen. each one is a spot you can change, with a line to where it goes

// how big a label is, and the space around it, in pixels
type Fit = { h: number; most: number; least: number; gap: number };
const ROOMY: Fit = { h: 52, most: 168, least: 112, gap: 10 }, TIGHT: Fit = { h: 44, most: 128, least: 100, gap: 6 };
// the part of the screen nothing else covers
export type Area = { left: number; right: number; top: number; bottom: number };
export const fitFor = (a: Area): Fit => (a.right - a.left < 720 || a.bottom - a.top < 460 ? TIGHT : ROOMY);
// how many lines of labels a row needs. one that's too full splits in two, zigzag, so every line still gets through
const linesOf = (count: number, wide: number, f: Fit) => (count * (f.least + f.gap) > wide + f.gap ? 2 : 1);

// how much room the labels take on every side, so the piece can stay between them
export function roomFor(item: Item, a: Area): { x: number; top: number; bottom: number } {
  const f = fitFor(a), wide = a.right - a.left;
  if (!item.slots.length) return { x: 0, top: 0, bottom: 0 };
  if (item.views[0].tall) return { x: f === TIGHT ? 0 : f.most * 0.6, top: 0, bottom: 0 };
  const row = (top: boolean) => { const n = item.slots.filter((s) => !!s.top === top).length; return n ? linesOf(n, wide, f) * (f.h + f.gap) : 0; };
  return { x: 0, top: row(true), bottom: row(false) };
}

export type Spot = { slot: Slot; x: number; y: number; w: number; down: boolean; side: number };
// where every label goes. dir is 1 when the piece points right, and half is how far it reaches up and down from its middle
export function place(item: Item, a: Area, dir: number, half: number): Spot[] {
  const f = fitFor(a), wide = a.right - a.left, middle = (a.top + a.bottom) / 2;
  const out: Spot[] = [];
  for (const top of [true, false]) {
    const list = item.slots.filter((s) => !!s.top === top);
    if (!list.length) continue;
    if (item.views[0].tall) {
      // tall things get a column on each side, in the order the spots are from top to bottom
      const w = Math.min(f.most, wide * 0.27), left = top === dir > 0, step = f.h + f.gap;
      list.sort((p, q) => q.spot[1] - p.spot[1]);
      const ys = spread(list.map((s) => middle - s.spot[1] * (a.bottom - a.top) * 0.75), step, a.top + f.h / 2, a.bottom - f.h / 2);
      list.forEach((slot, i) => out.push({ slot, x: left ? a.left : a.right - w, y: ys[i] - f.h / 2, w, down: true, side: left ? 1 : -1 }));
      continue;
    }
    // everything else gets a row above and one below, in the order the spots are from left to right
    list.sort((p, q) => (p.spot[0] - q.spot[0]) * dir);
    const lines = linesOf(list.length, wide, f), n = list.length;
    const w = Math.min(f.most, lines === 1 ? (wide + f.gap) / n - f.gap : (2 * (wide + f.gap)) / (n + 1) - f.gap), step = (w + f.gap) / lines;
    const at = item.views[0].at[0], long = item.views[0].span;
    const xs = spread(list.map((s) => (a.left + a.right) / 2 + ((s.spot[0] - at) * dir * wide * 0.95) / long), step, a.left + w / 2, a.right - w / 2);
    // close to the piece when there's room, or at the edge when there isn't
    const far = half + 70;
    const first = top ? Math.max(a.top, middle - far - lines * (f.h + f.gap)) : Math.min(a.bottom - lines * (f.h + f.gap) + f.gap, middle + far);
    list.forEach((slot, i) => {
      // the first one of a zigzag sits on the outside
      const line = lines === 1 ? 0 : i % 2, at_ = top ? line : lines - 1 - line;
      out.push({ slot, x: xs[i] - w / 2, y: first + at_ * (f.h + f.gap), w, down: top, side: 0 });
    });
  }
  return out;
}
// moves a sorted row of middles apart until none of them touch, and keeps them all between two edges
function spread(want: number[], step: number, from: number, to: number): number[] {
  const x = [...want];
  for (let i = 0; i < x.length; i++) x[i] = Math.max(x[i], i ? x[i - 1] + step : from);
  for (let i = x.length - 1; i >= 0; i--) x[i] = Math.min(x[i], i < x.length - 1 ? x[i + 1] - step : to);
  return x;
}

export function Callouts({ item, extras, open, stage, area, pick }: { item: Item; extras: readonly Extra[]; open: string; stage: Stage | null; area: Area; pick: (s: Slot) => void }) {
  const box = useRef<HTMLDivElement>(null);
  // follows the piece: labels only move when it's turned all the way around, the lines move with it
  useEffect(() => {
    if (!stage || !box.current) return;
    const buttons = new Map([...box.current.querySelectorAll('button')].map((b) => [b.dataset.slot!, b]));
    const lines = new Map([...box.current.querySelectorAll('g')].map((g) => [g.dataset.slot!, g]));
    let dir = 0, was = '', spots: Spot[] = [];
    const f = fitFor(area);
    stage.follow((see, facing, half) => {
      // it has to turn well past the middle before they swap sides, or they'd flicker there
      const next = !dir || Math.abs(facing) > 0.15 ? Math.sign(facing) || 1 : dir, key = `${next} ${Math.round(half)}`;
      if (key !== was) {
        was = key; dir = next;
        spots = place(item, area, dir, half);
        for (const s of spots) { const b = buttons.get(s.slot.id)!; b.style.transform = `translate(${s.x.toFixed(1)}px, ${s.y.toFixed(1)}px)`; b.style.width = `${s.w}px`; b.style.height = `${f.h}px`; b.style.visibility = 'visible'; }
      }
      for (const s of spots) {
        const [x, y] = see(s.slot.spot), g = lines.get(s.slot.id)!;
        const out = x < area.left - 8 || x > area.right + 8 || y < area.top - 60 || y > area.bottom + 60;
        g.style.opacity = out ? '0' : '';
        if (out) continue;
        // straight out of the label first, then over to the spot
        const x0 = s.side ? (s.side > 0 ? s.x + s.w : s.x) : s.x + s.w / 2, y0 = s.side ? s.y + f.h / 2 : s.down ? s.y + f.h : s.y;
        const bend = 14, x1 = x0 + s.side * bend, y1 = s.side ? y0 : y0 + (s.down ? bend : -bend);
        const d = `M${x0.toFixed(1)} ${y0.toFixed(1)}L${x1.toFixed(1)} ${y1.toFixed(1)}L${x.toFixed(1)} ${y.toFixed(1)}`;
        const path = g.firstElementChild!, dot = g.lastElementChild!;
        if (path.getAttribute('d') !== d) { path.setAttribute('d', d); dot.setAttribute('cx', x.toFixed(1)); dot.setAttribute('cy', y.toFixed(1)); }
      }
    });
    return () => stage.follow(null);
  }, [item, stage, area]);

  return (
    <div className={open ? 'callouts focused' : 'callouts'} ref={box} role="group" aria-label="Parts you can change">
      <svg aria-hidden="true">
        {item.slots.map((s) => <g key={`${item.id} ${s.id}`} data-slot={s.id} className={s.id === open ? 'on' : undefined}><path /><circle r="3.5" /></g>)}
      </svg>
      {item.slots.map((s) => {
        const on = s.parts.find((x) => extras.includes(x));
        return (
          <button key={`${item.id} ${s.id}`} type="button" data-slot={s.id} className={on ? 'full' : undefined} aria-expanded={s.id === open} onClick={() => pick(s)}>
            <b>{s.name}</b><span>{on?.name ?? 'Add'}</span>
          </button>
        );
      })}
    </div>
  );
}
