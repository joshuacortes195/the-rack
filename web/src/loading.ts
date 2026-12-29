// the loading screen. it's plain html in index.html, so it's up before any of this code gets here.
// everything that loads or has to be set up says how far along it is, and the bar follows the total

const parts = new Map<string, [number, number]>();
let shown = 0;

// how much is done, from 0 to 1. what hasn't said its size yet counts as a megabyte
export function done(of: Iterable<[number, number]>): number {
  let have = 0, all = 0;
  for (const [now, size] of of) { const full = size || 1e6; have += Math.min(now, full); all += full; }
  return all ? have / all : 0;
}

// a file or a step got a bit further
export function step(name: string, now: number, size = 0) {
  parts.set(name, [now, size || parts.get(name)?.[1] || 0]);
  // it never goes backwards, also when one more file joins in
  shown = Math.max(shown, done(parts.values()));
  document.getElementById('loading')?.style.setProperty('--done', shown.toFixed(3));
}

// and this one is finished
export const ended = (name: string) => step(name, Infinity);

// all set: the page can be used, and the screen fades off it
export function opened() {
  document.getElementById('root')?.removeAttribute('inert');
  const cover = document.getElementById('loading');
  if (!cover || cover.classList.contains('leaving')) return;
  cover.classList.add('leaving');
  setTimeout(() => cover.remove(), 500);
}

// waits for the next frame to be drawn, but not forever in a tab nobody looks at
export const frame = () => new Promise<void>((go) => { requestAnimationFrame(() => go()); });
