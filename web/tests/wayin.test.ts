import { describe, expect, it } from 'vitest';
import { moment } from '../src/wall.ts';
import { wantsWayIn } from '../src/wayin.ts';

const shelf = () => { const kept = new Map<string, string>(); return () => ({ getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => void kept.set(k, v) }); };
const plain = { still: false };

describe('the way in off the wall', () => {
  it('shows once per session', () => {
    const s = shelf();
    // asking doesn't use it up, only playing does
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
    s().setItem('rack-wall', '1');
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(false);
  });
  it('stays away when someone asked for less motion, and that visit doesn\'t use it up', () => {
    const s = shelf();
    expect(wantsWayIn({ still: true, shelf: s })).toBe(false);
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
  });
  it('never shows when the browser can\'t remember it', () => {
    expect(wantsWayIn({ ...plain, shelf: () => { throw new Error('blocked'); } })).toBe(false);
    expect(wantsWayIn({ ...plain, shelf: () => ({ getItem: () => null, setItem: () => {} }) })).toBe(false);
  });
});

describe('the piece on the way in', () => {
  it('starts dark, close and flat on the wall, and ends right where the page keeps it', () => {
    const a = moment(0, 4), z = moment(3.5, 4);
    expect(a.away).toBeLessThan(2); expect(a.turned).toBe(0); expect(a.lit).toBeLessThan(0.05);
    expect(z.away).toBeCloseTo(4); expect(z.turned).toBe(1); expect(z.lit).toBeGreaterThan(0.99);
  });
});
