import { ARRIVE, DONE } from './wall.ts';

// the way in: it's dark, a lamp flickers on over the piece on its hooks, the rest of the gun wall lights up as the camera backs away,
// and the piece comes off the wall into place. it's the real page the whole time, only with its controls put away

const SEEN = 'rack-wall';
// checks that this browser can remember things at all
const TRY = 'rack-wall-try';
const SKIP_ON = ['pointerdown', 'keydown'] as const;
// keys that are half of a shortcut, like switching to another app
const HALF = ['Meta', 'Control', 'Alt', 'Shift', 'CapsLock'];

type Shelf = Pick<Storage, 'getItem' | 'setItem'>;
// what the 3d view does for it: hang the piece on the wall, turn the lamps on, or be done with it
export type Scene = { hang(): void; go(): void; over(): void };

// on the first visit in a tab, whatever the address says, unless someone asked for less motion. a tab opened in the background
// waits behind its loading screen until it's looked at. a browser that can't remember it was shown never shows it
export function wantsWayIn(o: { still: boolean; shelf: () => Shelf }): boolean {
  if (o.still) return false;
  try {
    if (o.shelf().getItem(SEEN) !== null) return false;
    o.shelf().setItem(TRY, '1');
    return o.shelf().getItem(TRY) !== null;
  } catch { return false; }
}

export class WayIn {
  private readonly page = document.documentElement;
  private readonly timers: ReturnType<typeof setTimeout>[] = [];
  private scene: Scene | null = null;
  private going = false; private over = false;

  constructor() {
    this.page.classList.add('coming');
  }

  use(scene: Scene) { if (!this.over) { this.scene = scene; scene.hang(); } }
  // a small scroll on a trackpad happens by accident, so it doesn't end it. it doesn't reach the page either
  private readonly hush = (e: Event) => { e.preventDefault(); e.stopPropagation(); };
  private readonly skip = (e: Event) => { if (!(e instanceof KeyboardEvent && HALF.includes(e.key))) this.end(); };

  get waiting() { return !this.going && !this.over; }
  // everything is loaded and drawn once behind the loading screen, so nothing is left to stop it halfway
  ready() {
    if (!this.waiting) return;
    if (!this.scene) return this.end();
    this.going = true;
    this.scene.go();
    for (const e of SKIP_ON) addEventListener(e, this.skip, { capture: true, passive: true });
    addEventListener('wheel', this.hush, { capture: true, passive: false });
    // only now it counts as seen, so a refresh while it was loading doesn't use it up
    try { sessionStorage.setItem(SEEN, '1'); } catch { /* then it plays again next time */ }
    // the controls come in while the piece settles
    this.timers.push(setTimeout(() => this.page.classList.add('arriving'), ARRIVE * 1000), setTimeout(this.end, DONE * 1000 + 300));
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
    this.scene?.over();
    this.scene = null;
    this.page.classList.remove('coming', 'arriving');
  };
}
