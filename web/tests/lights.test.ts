import { describe, expect, it } from 'vitest';
import { wantsDark } from '../src/lights.ts';

const shelf = () => { const kept = new Map<string, string>(); return () => ({ getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => void kept.set(k, v) }); };
const plain = { hash: '', still: false, hidden: false };

describe('the dark studio', () => {
  it('shows once per session', () => {
    const s = shelf();
    expect(wantsDark({ ...plain, shelf: s })).toBe(true);
    expect(wantsDark({ ...plain, shelf: s })).toBe(false);
  });
  it('stays away from shared links, less motion and hidden tabs, and those visits don\'t use it up', () => {
    const s = shelf();
    expect(wantsDark({ ...plain, hash: '#item=python', shelf: s })).toBe(false);
    expect(wantsDark({ ...plain, still: true, shelf: s })).toBe(false);
    expect(wantsDark({ ...plain, hidden: true, shelf: s })).toBe(false);
    expect(wantsDark({ ...plain, shelf: s })).toBe(true);
  });
  it('never shows when the browser can\'t remember it', () => {
    expect(wantsDark({ ...plain, shelf: () => { throw new Error('blocked'); } })).toBe(false);
    expect(wantsDark({ ...plain, shelf: () => ({ getItem: () => null, setItem: () => {} }) })).toBe(false);
  });
});
