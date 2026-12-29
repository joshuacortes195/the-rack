import { describe, expect, it } from 'vitest';
import { wantsWayIn } from '../src/wayin.ts';

const shelf = () => { const kept = new Map<string, string>(); return () => ({ getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => void kept.set(k, v) }); };
const plain = { still: false };

describe('the way in through the target', () => {
  it('shows once per session', () => {
    const s = shelf();
    // asking doesn't use it up, only playing does
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
    s().setItem('rack-range', '1');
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
