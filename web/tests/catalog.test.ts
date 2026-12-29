import { existsSync, readFileSync, statSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { beside, clash, type Extra, ITEMS, type Item, kindsOf, PAINT, partsOf, readBuild, SIDES, startBuild, writeBuild } from '../src/catalog.ts';

// the names of the parts inside a .glb
const partsIn = (file: string) => {
  const raw = readFileSync(`public/models/${file}.glb`), doc = JSON.parse(raw.subarray(20, 20 + raw.readUInt32LE(12)).toString());
  return { names: doc.materials.map((m: { name: string }) => m.name) as string[], own: doc.images !== undefined, text: raw.toString('latin1') };
};
const extrasOf = (i: Item) => i.slots.flatMap((s) => s.parts);
// every file a part can show, next to whatever else is on
const filesOf = (e: Extra) => [...e.files, ...(e.with?.files ?? [])].map((f) => f.file);
const files = [...new Set(ITEMS.flatMap((i) => [...i.files, ...extrasOf(i).flatMap(filesOf)]))];

describe('the rack', () => {
  it('has a page behind every number', () => {
    for (const i of ITEMS) for (const from of [i.from, ...extrasOf(i).map((e) => e.from)]) expect(from).toMatch(/^https:\/\//);
  });
  it('shows a size that exists, and never repeats an id', () => {
    expect(new Set(ITEMS.map((i) => i.id)).size).toBe(ITEMS.length);
    for (const i of ITEMS) {
      expect(i.sizes.map((s) => s.id)).toContain(i.shows);
      for (const list of [i.sizes, i.finishes, i.views, i.slots, extrasOf(i)]) expect(new Set(list.map((x) => x.id)).size).toBe(list.length);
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
    for (const i of ITEMS) { const names = [...i.files, ...extrasOf(i).flatMap(filesOf)].flatMap((f) => partsIn(f).names); for (const f of i.finishes) for (const n of Object.keys(f.paint)) expect(names).toContain(n); }
  });
});

describe('the list to pick from', () => {
  it('has everything once, with a picture', () => {
    const listed = SIDES.map((d) => d.id).flatMap((side) => kindsOf(side).flatMap(([, items]) => items.map((i) => i.id)));
    expect(listed.sort()).toEqual(ITEMS.map((i) => i.id).sort());
    // a blank one is under 1 kb
    for (const id of listed) expect(statSync(`public/pictures/${id}.webp`).size, id).toBeGreaterThan(2000);
  });
});

describe('a link to a build', () => {
  it('comes back the same', () => {
    for (const i of ITEMS) for (const s of i.sizes) for (const f of i.finishes) for (const extra of ['none', startBuild(i).extra, ...extrasOf(i).map((e) => e.id)]) {
      const b = readBuild(`#item=${i.id}&size=${s.id}&finish=${f.id}&extra=${extra}`);
      expect(readBuild(writeBuild(b))).toEqual(b);
    }
  });
  it('never leaves a spot empty that has to have something, and puts one part on each', () => {
    for (const i of ITEMS) for (const text of ['none', 'nope', extrasOf(i).map((e) => e.id).join('.') || 'none']) {
      const { extras } = partsOf(readBuild(`#item=${i.id}&extra=${text}`));
      for (const s of i.slots) { const on = extras.filter((e) => s.parts.includes(e)).length; expect(on).toBeLessThanOrEqual(1); if (s.needs) expect(on).toBe(1); }
    }
  });
  it('gives a sling a hook on both ends, whatever else is on', () => {
    for (const i of ITEMS) for (const sling of extrasOf(i).filter((e) => e.hangs)) for (const e of extrasOf(i)) {
      const hooks = partsOf(readBuild(`#item=${i.id}&extra=${sling.id}.${e.id}`)).extras.concat(i as unknown as Extra).flatMap((x) => x.hook ?? []);
      // one on the stock and one on the handguard
      expect(hooks.map((h) => h.at[0] > 0.25).sort()).toEqual([false, true]);
    }
  });
  it('never keeps two parts that need the same room, and only names parts that exist', () => {
    for (const i of ITEMS) {
      const all = extrasOf(i), ids = all.map((e) => e.id);
      for (const e of all) for (const id of [...(e.not ?? []), ...(e.with?.ids ?? [])]) expect(ids).toContain(id);
      for (const a of all) for (const b of all) {
        const { extras } = partsOf(readBuild(`#item=${i.id}&extra=${a.id}.${b.id}`));
        expect(extras.some((x) => extras.some((y) => x !== y && clash(x, y)))).toBe(false);
      }
      const start = partsOf(startBuild(i)).extras.map((e) => e.id);
      if (i.start) expect(start.join('.')).toBe(i.start);
    }
  });
  it('puts a magnifier on the mount that lines up with the sight', () => {
    const show = (extra: string) => { const { extras } = partsOf(readBuild(`#item=super-duty&extra=${extra}`)); return extras.flatMap((e) => beside(e, extras).files.map((f) => f.file)); };
    expect(show('exps3.g33')).toContain('g33');
    expect(show('mro.g33')).toContain('g33-sts');
    expect(show('mro.g45')).not.toContain('g45');
    // a scope leaves no room for one, and backup sights fold down under it
    expect(show('eagle.g45')).not.toContain('g45');
    expect(show('eagle.mbus')).toContain('mbus-down');
    expect(show('mbus')).toContain('mbus');
  });
  it('starts with parts that exist', () => {
    for (const i of ITEMS) for (const id of (i.start ?? '').split('.').filter(Boolean)) expect(extrasOf(i).map((e) => e.id)).toContain(id);
  });
  it('falls back when something in it is wrong', () => {
    expect(readBuild('')).toEqual(startBuild(ITEMS[0]));
    expect(readBuild('#item=title&size=99&finish=<script>&extra=nope')).toEqual(startBuild(ITEMS.find((i) => i.id === 'title')!));
    expect(partsOf({ item: 'x', size: 'x', finish: 'x', extra: 'x' }).item).toBe(ITEMS[0]);
  });
});
