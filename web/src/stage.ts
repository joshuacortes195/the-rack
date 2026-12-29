import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { beside, OWN, PAINT, STUFF, WRITTEN, partsOf, type Build, type Hook, type Mark, type Paint, type View } from './catalog.ts';
import { DONE, moment, Wall } from './wall.ts';
import { Dust } from './dust.ts';
import { Film } from './film.ts';
import { ended, frame, step } from './loading.ts';
import { openRoom } from './room.ts';
import { made, markPicture, noMarks, type Extra } from './surface.ts';

// one item in front of the gun wall, in the light of that same room, and a camera that glides between spots

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const files = new Map<string, Promise<THREE.Group>>();
// each model loads once. a failed one is forgotten so it can be tried again
function load(name: string): Promise<THREE.Group> {
  let found = files.get(name);
  if (!found) {
    step(name, 0);
    found = loader.loadAsync(`./models/${name}.glb`, (e) => step(name, e.loaded, e.total)).then(({ scene }) => {
      ended(name);
      scene.updateMatrixWorld(true);
      const parts: THREE.Mesh[] = [];
      scene.traverse((o) => { if (o instanceof THREE.Mesh) parts.push(o); });
      // packed files keep each part inside a holder of its own. taken out, nothing else moves or stretches it
      const flat = new THREE.Group();
      for (const o of parts) {
        o.matrixWorld.decompose(o.position, o.quaternion, o.scale);
        flat.add(o);
        const m = o.material as THREE.MeshStandardMaterial;
        // the part's name rides on its material
        o.name = m.name || o.name;
        o.castShadow = o.receiveShadow = true;
        // the wood brings its own pictures, everything else gets painted here
        if (m.map) { for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8; continue; }
        const look = noMarks();
        o.userData.look = look;
        // only parts with a carved texture use the last color channel
        const tint = o.geometry.getAttribute('color') as THREE.BufferAttribute | undefined;
        let bumpy = false;
        if (tint?.itemSize === 4) for (let i = 0; i < tint.count && !bumpy; i++) bumpy = tint.getW(i) < 0.99;
        o.material = made(STUFF[o.name] ?? 'matte', look, bumpy);
        // the glass of a red dot is something you look through
        if (o.name === 'window') { Object.assign(o.material, { transparent: true, opacity: 0.32, depthWrite: false }); o.castShadow = false; }
        metres(o);
      }
      return flat;
    });
    found.catch(() => files.delete(name));
    files.set(name, found);
  }
  return found;
}

// spots come packed small. this puts them back in real metres, so grain comes out the right size
function metres(o: THREE.Mesh) {
  const old = o.geometry.attributes.position, spots = new Float32Array(old.count * 3), v = new THREE.Vector3();
  for (let i = 0; i < old.count; i++) v.fromBufferAttribute(old, i).applyMatrix4(o.matrixWorld).toArray(spots, i * 3);
  o.geometry.setAttribute('position', new THREE.BufferAttribute(spots, 3));
  o.geometry.computeBoundingBox(); o.geometry.computeBoundingSphere();
  // nothing in these files is turned, so moving the spots is all it takes
  o.position.set(0, 0, 0); o.scale.set(1, 1, 1);
}

// the spots that stick out the most in every direction. enough to know where the outline of a piece ends from any side
const WAYS = Array.from({ length: 240 }, (_, i) => { const y = 1 - (2 * i + 1) / 240, a = i * 2.399963, q = Math.sqrt(1 - y * y); return new THREE.Vector3(Math.cos(a) * q, y, Math.sin(a) * q); });
function corners(pieces: readonly THREE.Object3D[]): THREE.Vector3[] {
  const best = WAYS.map(() => -Infinity), out = WAYS.map(() => new THREE.Vector3());
  for (const piece of pieces) piece.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    const p = o.geometry.attributes.position as THREE.BufferAttribute, v = new THREE.Vector3();
    // the wooden ones are still packed small
    o.updateMatrix();
    // every few corners is plenty, the parts are made of tiny triangles
    for (let i = 0; i < p.count; i += 16) {
      const { x: a, y: b, z: c } = v.fromBufferAttribute(p, i).applyMatrix4(o.matrix).add(piece.position);
      for (let k = 0; k < WAYS.length; k++) { const w = WAYS[k], far = a * w.x + b * w.y + c * w.z; if (far > best[k]) { best[k] = far; out[k].set(a, b, c); } }
    }
  });
  return out;
}

// a sling is made for one pair of hooks. this moves its two ends to where the parts on the rifle really hold it, and the strap follows
const HOOKS = [new THREE.Vector3(0.0486, -0.0624, -0.009), new THREE.Vector3(0.4924, 0.017, -0.016)];
function hang(sling: THREE.Group, hooks: readonly Hook[]) {
  // the one closest to each end is the one it uses
  const near = HOOKS.map((h) => hooks.reduce<Hook | undefined>((a, b) => (!a || Math.abs(b.at[0] - h.x) < Math.abs(a.at[0] - h.x) ? b : a), undefined));
  const [back, front] = near.map((h, i) => (h ? new THREE.Vector3(...h.at).sub(HOOKS[i]) : new THREE.Vector3()));
  for (const o of sling.children as THREE.Mesh[]) {
    const p = o.geometry.attributes.position as THREE.BufferAttribute;
    const flat = (o.userData.flat ??= p.array.slice()) as Float32Array;
    for (let i = 0; i < p.count; i++) {
      const x = flat[i * 3], a = 1 - THREE.MathUtils.smoothstep(x, 0.068, 0.22), b = THREE.MathUtils.smoothstep(x, 0.31, 0.473);
      p.setXYZ(i, x + back.x * a + front.x * b, flat[i * 3 + 1] + back.y * a + front.y * b, flat[i * 3 + 2] + back.z * a + front.z * b);
    }
    p.needsUpdate = true;
    o.geometry.computeBoundingBox(); o.geometry.computeBoundingSphere();
    if (o.name === 'swivel') o.visible = !near[0]?.slot;
  }
}

// how strong the lamp over the piece is
const LAMP = 4.2;
// how steep the camera looks down. it never changes
const LOOK = 0.16;
// how many pictures go into a view that holds still
const STACK = 16;

// see turns a spot on the piece into a spot on the screen, facing is above 0 while it points right
export type Follower = (see: (at: readonly [number, number, number]) => readonly [number, number], facing: number, half: number) => void;

export class Stage {
  private readonly renderer: THREE.WebGLRenderer;
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.PerspectiveCamera(22, 1, 0.01, 30);
  private readonly holder = new THREE.Group();
  private readonly room: Promise<THREE.Texture>;
  private readonly words = new Map<string, THREE.Texture>();
  private wanted = ''; private made = 0;
  // where the camera is and where it's gliding to
  private readonly at = new THREE.Vector3();
  private readonly wantAt = new THREE.Vector3();
  private span = 1.4; private wantSpan = 1.2;
  private yaw = -0.3; private wantYaw = -0.3;
  private pitch = 0.16; private wantPitch = 0.16;
  private widest = 1.2;
  // how much a view may spill past the top and bottom. 1 is not at all
  private spill = 1.6; private wantSpill = 1.6;
  private covered: [number, number, number] = [0, 0, 0]; private aside = 0;
  // the outline of what's on show, the view being shown, and if it still picks its own size. snap goes there without a glide
  private edge: THREE.Vector3[] = []; private seen: View | null = null; private whole: View = { id: 'whole', name: '', at: [0, 0, 0], span: 1.4, yaw: -0.3, pitch: 0.16 }; private sized = true; private snap = false; private piece = '';
  // the wall behind it, and the way in: seconds since the first lamp, or null when there isn't one
  private readonly wall = new Wall(); private way: number | null = null; private firing = false;
  // leaves the room out, for taking pictures of just the piece
  private readonly alone = new URLSearchParams(location.search).has('alone');
  private last = 0; private frame = 0;
  // the lamp that casts the shadows, the dust in the air, and the film everything ends up on
  private readonly lamp = new THREE.DirectionalLight('#fff1dd', LAMP);
  private readonly dust = new Dust(); private readonly film: Film;
  private readonly box = new THREE.Box3();
  // the one spot it turns around, how far out you can zoom, and how far it reaches up and down on the screen
  private readonly pivot = new THREE.Vector3(); private full = 1.4; private reach = 0;
  // whoever draws labels on top hears where every spot is on the screen
  private follower: Follower | null = null;
  // what the camera saw last frame, for motion blur
  private readonly was = new THREE.Matrix4(); private readonly wasBack = new THREE.Matrix4(); private fresh = true;
  // how sharp to draw. it comes down by itself on a slow machine and goes back up when there's room
  private view = '';
  // how many pictures of a view that holds still are in, and what it looked like
  private held = 0; private pose = '';
  private rested = 0;
  private quality = 1; private readonly steady = new URLSearchParams(location.search).has('steady'); private pace = 16; private settled = 0; private lit = '';
  private readonly still = matchMedia('(prefers-reduced-motion: reduce)');
  private readonly tidy: (() => void)[] = [];

  constructor(private readonly canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.autoClear = false;
    this.renderer.toneMapping = THREE.NoToneMapping;
    this.film = new Film(this.renderer);
    this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFShadowMap; this.renderer.shadowMap.autoUpdate = false;
    // list pictures are taken in plain studio light, everything else in the light of the gun wall
    this.room = (this.alone ? openRoom(this.renderer) : this.wall.load().then(() => this.wall.light(this.renderer))).then((t) => { this.scene.environment = t; return t; });
    this.room.catch(() => {});
    const { lamp } = this;
    lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.radius = 3; lamp.shadow.normalBias = 0.0006; lamp.shadow.bias = -0.0004;
    this.scene.add(this.holder, lamp, lamp.target);
    if (!this.alone) this.scene.add(this.dust.points);
    this.listen();
    this.frame = requestAnimationFrame(this.tick);
  }

  // puts a build on show. says false when a model couldn't load
  async show(build: Build): Promise<boolean> {
    const { item, finish, extras } = partsOf(build);
    const key = this.wanted = JSON.stringify([build.item, build.finish, build.extra]);
    // core is the piece without its add ons
    const core = item.files.length + extras.filter((e) => item.slots.some((s) => s.needs && s.parts.includes(e))).flatMap((e) => beside(e, extras).files).length;
    const order = [...extras].sort((a, b) => Number(item.slots.some((s) => s.needs && s.parts.includes(b))) - Number(item.slots.some((s) => s.needs && s.parts.includes(a))));
    const list = [...item.files.map((file) => ({ file, at: undefined as readonly [number, number, number] | undefined })), ...order.flatMap((e) => beside(e, extras).files)];
    try {
      const [models] = await Promise.all([Promise.all(list.map((f) => load(f.file))), this.room]);
      if (this.wanted !== key) return true;
      this.holder.clear();
      const hooks = [...extras, item].flatMap((e) => e.hook ?? []), slings = extras.filter((e) => e.hangs).flatMap((e) => e.files.map((f) => f.file));
      const box = new THREE.Box3(), bare = new THREE.Box3();
      models.forEach((m, i) => {
        m.position.set(...(list[i].at ?? [0, 0, 0]));
        if (slings.includes(list[i].file)) hang(m, hooks);
        m.traverse((o) => { if (o instanceof THREE.Mesh && !(o.material as THREE.MeshStandardMaterial).map) { paint(o, OWN[list[i].file]?.[o.name] ?? finish.paint[o.name] ?? PAINT[o.name]); const own = i < item.files.length; this.stamp(o, own ? item.id : list[i].file, own ? item.marks ?? [] : WRITTEN[list[i].file] ?? []); } });
        // measured before it goes in, the holder may be turned
        box.expandByObject(m);
        if (i < core) bare.expandByObject(m);
        this.holder.add(m);
      });
      const size = box.getSize(new THREE.Vector3());
      this.widest = Math.max(size.x, size.y) * 1.25;
      this.edge = corners(models);
      if (this.piece !== item.id) { this.piece = item.id; this.snap = true; }
      this.made++;
      // adding a part never moves it. bows are the exception, a long stabilizer changes where their middle is
      (item.views[0].tall ? box : bare).getCenter(this.pivot);
      this.box.copy(box); this.dust.around(box); this.lit = '';
      return true;
    } catch { return false; }
  }

  // puts the letters on the metal
  private stamp(o: THREE.Mesh, id: string, marks: readonly Mark[]) {
    const look = o.userData.look as Extra;
    if (!marks.length || !look) return;
    if (!this.words.has(id)) this.words.set(id, markPicture(marks));
    look.words.value = this.words.get(id)!;
    marks.forEach((m, i) => {
      look.spots.value[i].set(m.x, m.y, m.w, m.h);
      look.rows.value[i].set(i, m.on && !m.on.includes(o.name) ? 0 : m.side);
      look.inks.value[i].setFromColor(new THREE.Color(m.ink ?? '#0a0a0a'));
    });
  }

  // the way in: the piece hangs on the wall in the dark, then the lamps come on and it comes off its hooks
  hang() { this.way = 0; this.firing = false; }
  // draws one picture of every part of the page behind the loading screen, so the graphics card has it all ready.
  // the first time something is drawn is always slow, and this way nobody sees it
  async warm(film: boolean): Promise<void> {
    const spots = film ? [0.8, 2, 2.6, 3.2, 0] : [];
    step('warm', 0, 6e5);
    const start = performance.now();
    for (const [i, t] of spots.entries()) { this.way = t; await frame(); await frame(); step('warm', (4e5 * (i + 1)) / spots.length, 6e5); }
    // then it waits for a few smooth frames in a row, but not forever
    for (let good = 0, was = performance.now(); good < 5 && performance.now() - start < 6000;) { await frame(); const now = performance.now(); good = now - was < 60 ? good + 1 : 0; was = now; }
    this.fresh = true;
    ended('warm');
  }
  go() { this.firing = true; }
  over() { this.way = null; }

  // glides to a spot. jump goes there right away
  look(v: View, jump = false, whole = this.whole) {
    this.whole = whole;
    this.wantAt.set(...v.at);
    this.seen = v; this.sized = true;
    if (jump) this.snap = true;
    this.wantSpan = v.span;
    this.wantSpill = v.tall ? 1 : 1.6;
    // the short way round
    const turn = v.yaw - this.wantYaw;
    this.wantYaw += Math.atan2(Math.sin(turn), Math.cos(turn));
    this.wantPitch = v.pitch;
    if (jump || this.still.matches) { this.at.copy(this.wantAt); this.span = this.wantSpan * (jump && !this.still.matches ? 1.2 : 1); this.yaw = this.wantYaw; this.pitch = this.wantPitch; this.spill = this.wantSpill; }
  }
  turn(dx: number, dy: number) {
    this.wantYaw -= dx * 0.007;
    this.wantPitch = Math.min(1.45, Math.max(-1.2, this.wantPitch + dy * 0.006));
  }
  zoom(k: number) { this.sized = false; this.wantSpan = Math.min(this.full, Math.max(0.07, this.wantSpan * k)); }
  follow(f: Follower | null) { this.follower = f; }
  // how much of the right side, the bottom and the top the controls cover, as shares of the screen
  // aside is how much of the free width labels take on both sides together
  setCovered(right: number, bottom: number, top: number, aside = 0) { this.covered = [right, bottom, top]; this.aside = aside; }

  private listen() {
    const { canvas } = this;
    const on = <K extends keyof HTMLElementEventMap>(name: K, fn: (e: HTMLElementEventMap[K]) => void) => {
      canvas.addEventListener(name, fn, { passive: false });
      this.tidy.push(() => canvas.removeEventListener(name, fn));
    };
    const fingers = new Map<number, [number, number]>();
    on('pointerdown', (e) => { canvas.setPointerCapture(e.pointerId); fingers.set(e.pointerId, [e.clientX, e.clientY]); });
    on('pointermove', (e) => {
      const was = fingers.get(e.pointerId);
      if (!was) return;
      if (fingers.size === 1) this.turn(e.clientX - was[0], e.clientY - was[1]);
      else {
        // two fingers: spreading them zooms in
        const other = [...fingers].find(([id]) => id !== e.pointerId)![1];
        const a = Math.hypot(was[0] - other[0], was[1] - other[1]), b = Math.hypot(e.clientX - other[0], e.clientY - other[1]);
        if (a > 0 && b > 0) this.zoom(a / b);
      }
      fingers.set(e.pointerId, [e.clientX, e.clientY]);
    });
    for (const name of ['pointerup', 'pointercancel'] as const) on(name, (e) => fingers.delete(e.pointerId));
    on('wheel', (e) => { e.preventDefault(); this.zoom(Math.exp(e.deltaY * 0.0012)); });
    on('keydown', (e) => {
      const step = { ArrowLeft: [-30, 0], ArrowRight: [30, 0], ArrowUp: [0, -30], ArrowDown: [0, 30] }[e.key];
      if (step) this.turn(step[0], step[1]);
      else if (e.key === '+' || e.key === '=') this.zoom(0.85);
      else if (e.key === '-') this.zoom(1.18);
      else return;
      e.preventDefault();
    });
  }

  // turns the piece the way you'd turn it in your hands, and says where its middle ends up. turned is 0 while it hangs flat on the wall
  private hold(turned = 1): THREE.Vector3 {
    const { at, box, holder } = this;
    holder.quaternion.setFromEuler(new THREE.Euler(this.pitch * turned - LOOK, 0, 0)).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -this.yaw * turned));
    const put = (v: THREE.Vector3) => v.sub(at).applyQuaternion(holder.quaternion).add(at);
    holder.position.copy(put(new THREE.Vector3()));
    return put(box.getCenter(new THREE.Vector3()));
  }

  // views of the whole piece turn around one fixed spot, its middle, and stand back until all of it fits.
  // measured from the side it opens on, so turning never changes the size
  private center(wide: number, high: number) {
    const { edge, seen, box, pivot } = this;
    if (!seen || !edge.length) return;
    const size = box.getSize(new THREE.Vector3()), lens = Math.tan((this.camera.fov * Math.PI) / 360);
    const first = this.whole, turn = new THREE.Quaternion().setFromEuler(new THREE.Euler(first.pitch, 0, 0)).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -first.yaw)), v = new THREE.Vector3();
    let span = first.span, x1 = 0, y1 = 0;
    for (let i = 0; i < 6; i++) {
      const d = span / 2 / lens / Math.min(wide, high * (first.tall ? 1 : 1.6));
      x1 = y1 = 0;
      for (const p of edge) {
        v.copy(p).sub(pivot).applyQuaternion(turn);
        const away = Math.max(d - v.z, d * 0.1);
        x1 = Math.max(x1, Math.abs(v.x) / away); y1 = Math.max(y1, Math.abs(v.y) / away);
      }
      span *= Math.max(x1 / (wide * lens * 0.86), y1 / (high * lens * 0.84));
    }
    // all the way out is where it starts
    this.full = span; this.reach = y1 / lens / 2;
    if (seen.span < Math.max(size.x, size.y) * 0.98) return;
    this.wantAt.copy(pivot);
    if (this.sized) this.wantSpan = span;
  }

  // how far the camera still has to go
  private gap() { return Math.abs(this.wantYaw - this.yaw) + Math.abs(this.wantPitch - this.pitch) + Math.abs(this.wantSpan - this.span) / this.widest + this.at.distanceTo(this.wantAt); }

  private readonly tick = (now: number) => {
    this.frame = requestAnimationFrame(this.tick);
    const dt = Math.min(0.1, (now - this.last) / 1000);
    this.last = now;
    const { canvas, camera, renderer } = this, w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    // keep it smooth: a slow machine gets fewer dots, not fewer frames
    const moved = now < this.rested;
    if (moved) this.pace += (Math.min(100, dt * 1000) - this.pace) * 0.06;
    if (!this.steady && moved && now > this.settled && document.hasFocus()) {
      if (this.pace > 27 && this.quality > 0.55) { this.quality = Math.max(0.55, this.quality - 0.15); this.settled = now + 700; }
      else if (this.pace < 17.5 && this.quality < 1) { this.quality += 0.125; this.settled = now + 6000; }
    }
    const dots = Math.min(devicePixelRatio, 2);
    if (canvas.width !== Math.floor(w * dots) || canvas.height !== Math.floor(h * dots)) { renderer.setPixelRatio(dots); renderer.setSize(w, h, false); }
    // at rest it sits exactly where it was going
    const k = this.still.matches || (this.way === null && now >= this.rested && this.gap() < 0.004) ? 1 : 1 - Math.exp(-dt / 0.14);
    const [right, bottom, top] = this.covered, aspect = w / h;
    // stand far enough back that the view fits the part of the screen nothing covers
    const wide = aspect * (1 - right - this.aside), high = 1 - bottom - top;
    this.center(wide, high);
    this.at.lerp(this.wantAt, this.snap ? 1 : k);
    if (this.snap && this.edge.length) this.snap = false;
    this.span += (this.wantSpan - this.span) * k;
    this.spill += (this.wantSpill - this.spill) * k;
    this.yaw += (this.wantYaw - this.yaw) * k;
    this.pitch += (this.wantPitch - this.pitch) * k;
    if (this.way !== null && this.firing) { this.way += dt; if (this.way > DONE) this.way = null; }
    const rest = this.span / 2 / Math.tan((camera.fov * Math.PI) / 360) / Math.min(wide, high * this.spill);
    // on the way in it starts up close on the wall, and backs up from there
    const now_way = this.way === null ? null : moment(this.way, rest), d = now_way?.away ?? rest;
    // the wall and the camera stay where they are. the piece turns by itself, around the spot you're looking at
    const { at, holder } = this, middle = this.hold(now_way?.turned);
    camera.position.set(at.x, at.y + Math.sin(LOOK) * d, at.z + Math.cos(LOOK) * d);
    camera.lookAt(at);
    camera.aspect = aspect;
    camera.near = Math.max(0.01, d * 0.05);
    camera.far = d * 4 + 3;
    camera.setViewOffset(1000 * aspect, 1000, right * 500 * aspect, (bottom - top) * 500, 1000 * aspect, 1000);
    if (this.follower) {
      holder.updateMatrixWorld(); camera.updateMatrixWorld();
      const v = new THREE.Vector3();
      this.follower((p) => { v.set(...p).applyMatrix4(holder.matrixWorld).project(camera); return [((v.x + 1) / 2) * w, ((1 - v.y) / 2) * h]; }, Math.cos(this.yaw), this.reach * h);
    }
    const slide = [right * 500 * aspect, (bottom - top) * 500] as const;
    this.wall.place(this.way, d, Math.max(0, 1 - this.span / this.full), aspect, slide);
    this.scene.environmentIntensity = this.lamp.intensity = now_way?.lit ?? 1; this.lamp.intensity *= LAMP;
    // the lamp hangs over your left shoulder, and its shadows only get drawn again when the piece moved
    const reach = this.box.getSize(new THREE.Vector3()).length() * 0.62 || 1, { lamp } = this;
    const spot = [...holder.quaternion.toArray(), ...holder.position.toArray(), this.made].map((n) => n.toFixed(4)).join();
    if (spot !== this.lit) {
      this.lit = spot;
      const a = -0.7;
      lamp.target.position.copy(middle); lamp.position.set(middle.x + Math.sin(a) * reach * 1.6, middle.y + reach * 2.4, middle.z + Math.cos(a) * reach * 1.6);
      const s = lamp.shadow.camera; s.left = s.bottom = -reach; s.right = s.top = reach; s.near = reach; s.far = reach * 5; s.updateProjectionMatrix();
      renderer.shadowMap.needsUpdate = true;
    }
    if (this.alone) { renderer.setRenderTarget(null); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.2; renderer.clear(); renderer.render(this.scene, camera); return; }
    const { film } = this, clock = this.still.matches ? 0 : now / 1000;
    // only so many dots per frame: fewer while things move, when nobody can tell, and more once they rest
    const busy = this.way !== null || this.gap() > 0.004;
    if (busy) this.rested = now + 250;
    // fewer dots while things move, when nobody can tell. once they rest every dot the screen has gets drawn,
    // and a stack of pictures, each moved by part of a dot, melts into one with clean edges
    const calm = now >= this.rested && this.way === null && !this.steady;
    const small = this.steady ? 1 : Math.min(1, Math.sqrt((calm ? 6e6 : 1.0e6 * this.quality) / (canvas.width * canvas.height)));
    const W = Math.round(canvas.width * small), H = Math.round(canvas.height * small);
    const pose = calm ? [W, H, this.wanted, this.made, ...this.wantAt.toArray(), this.wantYaw, this.wantPitch, this.wantSpan, right, bottom, top].join() : '';
    if (pose !== this.pose) { this.pose = pose; this.held = 0; }
    if (calm && this.held >= STACK) return;
    if (calm) {
      // the last bit of a glide is too small to see, but it would smear the stack
      const i = this.held + 1, spot = (b: number) => { let f = 1, r = 0, k = i; while (k > 0) { f /= b; r += f * (k % b); k = Math.floor(k / b); } return r - 0.5; };
      camera.setViewOffset(1000 * aspect, 1000, right * 500 * aspect + (spot(2) * 1000) / H, (bottom - top) * 500 + (spot(3) * 1000) / H, 1000 * aspect, 1000);
    }
    film.fit(W, H);
    const air = this.dust.points.material.uniforms; air.clock.value = clock; air.tall.value = H / 2;
    // the wall only needs drawing again when something about it changed
    const view = this.wall.look + W + aspect;
    if (view !== this.view) { this.view = view; renderer.setRenderTarget(film.soft); this.wall.behind(renderer); }
    camera.updateMatrixWorld(); camera.updateProjectionMatrix();
    renderer.setRenderTarget(film.shot); renderer.clear(); film.backdrop(); renderer.clearDepth();
    renderer.render(this.scene, camera);
    // where every spot was one frame ago. the wall is one flat distance away, which is all its blur needs
    const now_ = camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse), c = this.wall.camera, back = c.projectionMatrix.clone().multiply(c.matrixWorldInverse);
    if (this.fresh) { this.was.copy(now_); this.wasBack.copy(back); this.fresh = false; }
    const deep = c.position.z, flat = new THREE.Matrix4();
    // a spot on the screen, pushed out to that distance
    const p = c.projectionMatrix.elements, z = (-p[10] * deep + p[14]) / deep;
    flat.set(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, z, 0, 0, 0, 1);
    film.finish({ was: this.was.clone().multiply(now_.clone().invert()), back: this.wasBack.clone().multiply(back.clone().invert()).multiply(flat) }, this.still.matches ? 0 : 0.55 * Math.min(1, 16.7 / Math.max(1, dt * 1000)) , clock, 1.6, calm ? this.held++ : -1);
    this.was.copy(now_); this.wasBack.copy(back);
  };

  dispose() {
    cancelAnimationFrame(this.frame);
    for (const f of this.tidy) f();
    void this.room.then((t) => t.dispose(), () => {});
    for (const t of this.words.values()) t.dispose();
    this.wall.dispose(); this.film.dispose(); this.dust.dispose(); this.lamp.dispose();
    this.renderer.dispose();
  }
}

function paint(o: THREE.Mesh, p: Paint | undefined) {
  const m = o.material as THREE.MeshPhysicalMaterial, [color, rough, metal, coat = 0] = p ?? ['#808080', 0.5, 0];
  m.color.set(color);
  m.roughness = rough;
  m.metalness = metal;
  // resin and lacquer have a second, smoother shine on top
  m.clearcoat = coat;
  m.clearcoatRoughness = 0.06;
}
