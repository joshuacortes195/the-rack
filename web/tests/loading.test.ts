import { describe, expect, it } from 'vitest';
import { done } from '../src/loading.ts';

describe('the loading bar', () => {
  it('starts empty and ends full', () => {
    expect(done([])).toBe(0);
    expect(done([[0, 0], [0, 0]])).toBe(0);
    expect(done([[Infinity, 0], [Infinity, 4e6]])).toBe(1);
  });
  it('goes by size, so a big file counts for more than a small one', () => {
    expect(done([[3e6, 3e6], [0, 1e6]])).toBeCloseTo(0.75);
    // packed files can send more than they said
    expect(done([[9e6, 3e6], [0, 3e6]])).toBeCloseTo(0.5);
  });
});
