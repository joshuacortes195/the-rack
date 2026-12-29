import { describe, expect, it } from 'vitest';
import { wantsWayIn } from '../src/wayin.ts';

const shelf = () => { const kept = new Map<string, string>(); return () => ({ getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => void kept.set(k, v) }); };
const plain = { hash: '', plain: '#item=first', still: false, hidden: false };

describe('the way in through the target', () => {
  it('shows once per session', () => {
    const s = shelf();
    // asking doesn't use it up, only playing does
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
    s().setItem('rack-range', '1');
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(false);
  });
  it('still shows when the address holds the build the page starts with', () => {
    expect(wantsWayIn({ ...plain, hash: '#item=first', shelf: shelf() })).toBe(true);
  });
  it('stays away from shared links, less motion and hidden tabs, and those visits don\'t use it up', () => {
    const s = shelf();
    expect(wantsWayIn({ ...plain, hash: '#item=python', shelf: s })).toBe(false);
    expect(wantsWayIn({ ...plain, still: true, shelf: s })).toBe(false);
    expect(wantsWayIn({ ...plain, hidden: true, shelf: s })).toBe(false);
    expect(wantsWayIn({ ...plain, shelf: s })).toBe(true);
  });
  it('never shows when the browser can\'t remember it', () => {
    expect(wantsWayIn({ ...plain, shelf: () => { throw new Error('blocked'); } })).toBe(false);
    expect(wantsWayIn({ ...plain, shelf: () => ({ getItem: () => null, setItem: () => {} }) })).toBe(false);
  });
});
