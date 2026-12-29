import { DONE, THROUGH } from './range.ts';

// the way in: you're down the lane behind a paper target. a group of shots lands in the middle of it, and the camera flies through
// the last hole to the piece at the booths. it's the real page the whole time, only with its controls put away

const SEEN = 'rack-range';
// checks that this browser can remember things at all
const TRY = 'rack-range-try';
const SKIP_ON = ['pointerdown', 'keydown'] as const;
// keys that are half of a shortcut, like switching to another app
const HALF = ['Meta', 'Control', 'Alt', 'Shift', 'CapsLock'];

type Shelf = Pick<Storage, 'getItem' | 'setItem'>;
// what the 3d view does for it: hang the target up, start shooting, or be done with it
export type Lane = { hang(): void; fire(): void; over(): void };

// only on the first visit of a session, on the plain address, to someone who's looking and didn't ask for less motion.
// a browser that can't remember it was shown never shows it
// the page writes its own build into the address, so the plain one also counts when it's spelled out
export function wantsWayIn(o: { hash: string; plain: string; still: boolean; hidden: boolean; shelf: () => Shelf }): boolean {
  if (o.still || o.hidden || (o.hash.length > 1 && o.hash !== o.plain)) return false;
  try {
    if (o.shelf().getItem(SEEN) !== null) return false;
    o.shelf().setItem(TRY, '1');
    return o.shelf().getItem(TRY) !== null;
  } catch { return false; }
}

export class WayIn {
  private readonly page = document.documentElement;
  private readonly timers: ReturnType<typeof setTimeout>[] = [];
  private lane: Lane | null = null;
  private going = false; private over = false;

  constructor() {
    this.page.classList.add('coming');
  }

  use(lane: Lane) { if (!this.over) { this.lane = lane; lane.hang(); } }
  // a small scroll on a trackpad happens by accident, so it doesn't end it. it doesn't reach the page either
  private readonly hush = (e: Event) => { e.preventDefault(); e.stopPropagation(); };
  private readonly skip = (e: Event) => { if (!(e instanceof KeyboardEvent && HALF.includes(e.key))) this.end(); };

  get waiting() { return !this.going && !this.over; }
  // everything is loaded and drawn once behind the loading screen, so nothing is left to stop it halfway
  ready() {
    if (!this.waiting) return;
    if (!this.lane) return this.end();
    this.going = true;
    this.lane.fire();
    for (const e of SKIP_ON) addEventListener(e, this.skip, { capture: true, passive: true });
    addEventListener('wheel', this.hush, { capture: true, passive: false });
    // only now it counts as seen, so a refresh while it was loading doesn't use it up
    try { sessionStorage.setItem(SEEN, '1'); } catch { /* then it plays again next time */ }
    // the controls come in as you come out of the hole
    this.timers.push(setTimeout(() => this.page.classList.add('arriving'), THROUGH * 1000), setTimeout(this.end, DONE * 1000 + 300));
  }
  // something didn't load, so there's nothing to fly to
  drop() { this.end(); }

  // done. also what any tap or key does, so nobody has to wait
  private readonly end = () => {
    if (this.over) return;
    this.over = true;
    for (const t of this.timers) clearTimeout(t);
    for (const e of SKIP_ON) removeEventListener(e, this.skip, { capture: true });
    removeEventListener('wheel', this.hush, { capture: true });
    this.lane?.over();
    this.lane = null;
    this.page.classList.remove('coming', 'arriving');
  };
}
