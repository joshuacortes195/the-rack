import { existsSync, readFileSync, statSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ITEMS, kindsOf, PAINT, partsOf, readBuild, startBuild, writeBuild } from '../src/catalog.ts';

// the names of the parts inside a .glb
const partsIn = (file: string) => {
  const raw = readFileSync(`public/models/${file}.glb`), doc = JSON.parse(raw.subarray(20, 20 + raw.readUInt32LE(12)).toString());
  return { names: doc.materials.map((m: { name: string }) => m.name) as string[], own: doc.images !== undefined, text: raw.toString('latin1') };
};
const files = ITEMS.flatMap((i) => [...i.files, ...i.extras.flatMap((e) => e.files.map((f) => f.file))]);

describe('the rack', () => {
  it('has a page behind every number', () => {
    for (const i of ITEMS) for (const from of [i.from, ...i.extras.map((e) => e.from)]) expect(from).toMatch(/^https:\/\//);
  });
  it('shows a size that exists, and never repeats an id', () => {
    expect(new Set(ITEMS.map((i) => i.id)).size).toBe(ITEMS.length);
    for (const i of ITEMS) {
      expect(i.sizes.map((s) => s.id)).toContain(i.shows);
      for (const list of [i.sizes, i.finishes, i.views, i.extras]) expect(new Set(list.map((x) => x.id)).size).toBe(list.length);
      // every size lists the same things, so the numbers don't jump around
      for (const s of i.sizes) expect(s.specs.map(([n]) => n)).toEqual(i.sizes[0].specs.map(([n]) => n));
    }
  });
  it.each(files)('%s has its file, a color for every part, and nothing private inside', (file) => {
    expect(existsSync(`public/models/${file}.glb`)).toBe(true);
    const { names, own, text } = partsIn(file);
    if (!own) for (const n of names) expect(PAINT[n], n).toBeDefined();
    expect(text).not.toMatch(/\/Users\//);
  });
  it('paints only parts the model has', () => {
    for (const i of ITEMS) { const names = i.files.flatMap((f) => partsIn(f).names); for (const f of i.finishes) for (const n of Object.keys(f.paint)) expect(names).toContain(n); }
  });
});

describe('the list to pick from', () => {
  it('has everything once, with a picture', () => {
    const listed = (['guns', 'bows'] as const).flatMap((side) => kindsOf(side).flatMap(([, items]) => items.map((i) => i.id)));
    expect(listed.sort()).toEqual(ITEMS.map((i) => i.id).sort());
    // a blank one is under 1 kb
    for (const id of listed) expect(statSync(`public/pictures/${id}.webp`).size, id).toBeGreaterThan(2000);
  });
});

describe('a link to a build', () => {
  it('comes back the same', () => {
    for (const i of ITEMS) for (const s of i.sizes) for (const f of i.finishes) for (const extra of ['', ...i.extras.map((e) => e.id)]) {
      const b = { item: i.id, size: s.id, finish: f.id, extra };
      expect(readBuild(writeBuild(b))).toEqual(b);
    }
  });
  it('falls back when something in it is wrong', () => {
    expect(readBuild('')).toEqual(startBuild(ITEMS[0]));
    expect(readBuild('#item=title&size=99&finish=<script>&extra=nope')).toEqual(startBuild(ITEMS.find((i) => i.id === 'title')!));
    expect(partsOf({ item: 'x', size: 'x', finish: 'x', extra: 'x' }).item).toBe(ITEMS[0]);
  });
});
