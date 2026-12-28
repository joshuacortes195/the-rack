import { DONE, THROUGH } from './range.ts';

// the way in: you're down the lane behind a paper target. a group of shots lands in the middle of it, and the camera flies through
// the last hole to the piece at the booths. it's the real page the whole time, only with its controls put away

const SEEN = 'rack-range';
// how long the target may hang there waiting for the model, and when it's over no matter what
const WAIT = 3200, LIMIT = WAIT + DONE * 1000 + 600;
const SKIP_ON = ['pointerdown', 'wheel', 'keydown'] as const;

type Shelf = Pick<Storage, 'getItem' | 'setItem'>;
// what the 3d view does for it: hang the target up, start shooting, or be done with it
export type Lane = { hang(): void; fire(): void; over(): void };

// only on the first visit of a session, on the plain address, to someone who's looking and didn't ask for less motion.
// a browser that can't remember it was shown never shows it
export function wantsWayIn(o: { hash: string; still: boolean; hidden: boolean; shelf: () => Shelf }): boolean {
  if (o.still || o.hidden || o.hash.length > 1) return false;
  try {
    if (o.shelf().getItem(SEEN) !== null) return false;
    o.shelf().setItem(SEEN, '1');
    return o.shelf().getItem(SEEN) !== null;
  } catch { return false; }
}

export class WayIn {
  private readonly page = document.documentElement;
  private readonly timers: ReturnType<typeof setTimeout>[] = [];
  private lane: Lane | null = null;
  private going = false; private over = false;

  constructor() {
    this.page.classList.add('coming');
    for (const e of SKIP_ON) addEventListener(e, this.end, { capture: true, passive: true });
    this.timers.push(setTimeout(this.start, WAIT), setTimeout(this.end, LIMIT));
  }

  use(lane: Lane) { if (!this.over) { this.lane = lane; lane.hang(); } }
  // the model is in place
  ready() { this.start(); }

  private readonly start = () => {
    if (this.going || this.over) return;
    this.going = true;
    this.lane?.fire();
    // the controls come in as you come out of the hole
    this.timers.push(setTimeout(() => this.page.classList.add('arriving'), THROUGH * 1000), setTimeout(this.end, DONE * 1000 + 300));
  };

  // done. also what any tap or key does, so nobody has to wait
  private readonly end = () => {
    if (this.over) return;
    this.over = true;
    for (const t of this.timers) clearTimeout(t);
    for (const e of SKIP_ON) removeEventListener(e, this.end, { capture: true });
    this.lane?.over();
    this.lane = null;
    this.page.classList.remove('coming', 'arriving');
  };
}
