// the way in: a dark photo studio. one light passes along whatever is on the stand, then the rest come up and the controls with them.
// it's the real page the whole time, only with its lights off

const SEEN = 'rack-lit';
// how long it may sit dark waiting for the model, when the room starts to brighten, how long that takes, and when it's over no matter what
const WAIT = 1300, SWEEP = 800, RISE = 900, LIMIT = 3600;
const SKIP_ON = ['pointerdown', 'wheel', 'keydown'] as const;

type Shelf = Pick<Storage, 'getItem' | 'setItem'>;
// what the 3d view does for it: go dark, start the pass of light, or have everything on at once
export type Lamps = { sleep(): void; wakeUp(): void; full(): void };

// only on the first visit of a session, on the plain address, to someone who's looking and didn't ask for less motion.
// a browser that can't remember it was shown never shows it
export function wantsDark(o: { hash: string; still: boolean; hidden: boolean; shelf: () => Shelf }): boolean {
  if (o.still || o.hidden || o.hash.length > 1) return false;
  try {
    if (o.shelf().getItem(SEEN) !== null) return false;
    o.shelf().setItem(SEEN, '1');
    return o.shelf().getItem(SEEN) !== null;
  } catch { return false; }
}

export class Lights {
  private readonly page = document.documentElement;
  private readonly timers: ReturnType<typeof setTimeout>[] = [];
  private lamps: Lamps | null = null;
  private going = false; private over = false;

  constructor() {
    this.page.classList.add('dark');
    for (const e of SKIP_ON) addEventListener(e, this.end, { capture: true, passive: true });
    this.timers.push(setTimeout(this.start, WAIT), setTimeout(this.end, LIMIT));
  }

  // the 3d view starts out dark too
  use(lamps: Lamps) { if (!this.over) { this.lamps = lamps; lamps.sleep(); } }
  // the model is on the stand
  ready() { this.start(); }

  private readonly start = () => {
    if (this.going || this.over) return;
    this.going = true;
    this.lamps?.wakeUp();
    this.timers.push(setTimeout(() => this.page.classList.add('rising'), SWEEP), setTimeout(this.end, SWEEP + RISE + 100));
  };

  // everything on. also what any tap or key does, so nobody has to wait
  private readonly end = () => {
    if (this.over) return;
    this.over = true;
    for (const t of this.timers) clearTimeout(t);
    for (const e of SKIP_ON) removeEventListener(e, this.end, { capture: true });
    this.lamps?.full();
    this.lamps = null;
    this.page.classList.remove('dark', 'rising');
  };
}
