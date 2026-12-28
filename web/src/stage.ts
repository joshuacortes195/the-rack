import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { PAINT, STUFF, partsOf, type Build, type Mark, type Paint, type View } from './catalog.ts';
import { CLOSE, DONE, Range, THROUGH } from './range.ts';
import { openRoom } from './room.ts';
import { made, markPicture, noMarks, type Extra } from './surface.ts';

// the range: light from a real photo studio, one item in front of the booths, and a camera that glides between spots

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const files = new Map<string, Promise<THREE.Group>>();
// each model loads once. a failed one is forgotten so it can be tried again
function load(name: string): Promise<THREE.Group> {
  let found = files.get(name);
  if (!found) {
    found = loader.loadAsync(`./models/${name}.glb`).then(({ scene }) => {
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
        // the wood brings its own pictures, everything else gets painted here
        if (m.map) { for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8; continue; }
        const look = noMarks();
        o.userData.look = look;
        o.material = made(STUFF[o.name] ?? 'matte', look);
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

export class Stage {
  private readonly renderer: THREE.WebGLRenderer;
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.PerspectiveCamera(22, 1, 0.01, 30);
  private readonly holder = new THREE.Group();
  private readonly room: Promise<THREE.Texture>;
  private readonly words = new Map<string, THREE.Texture>();
  private wanted = '';
  // where the camera is and where it's gliding to
  private readonly at = new THREE.Vector3();
  private readonly wantAt = new THREE.Vector3();
  private span = 1.4; private wantSpan = 1.2;
  private yaw = -0.3; private wantYaw = -0.3;
  private pitch = 0.16; private wantPitch = 0.16;
  private widest = 1.2;
  // how much a view may spill past the top and bottom. 1 is not at all
  private spill = 1.6; private wantSpill = 1.6;
  private covered: [number, number, number] = [0, 0, 0];
  // the room around it, and the way in: seconds since the first shot, or null when there isn't one
  private readonly range = new Range(); private way: number | null = null; private firing = false;
  // leaves the room out, for taking pictures of just the piece
  alone = false;
  private last = 0; private frame = 0;
  private readonly still = matchMedia('(prefers-reduced-motion: reduce)');
  private readonly tidy: (() => void)[] = [];

  constructor(private readonly canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.autoClear = false;
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.room = Promise.all([openRoom(this.renderer), this.range.load()]).then(([t]) => { this.scene.environment = t; return t; });
    this.room.catch(() => {});
    this.renderer.toneMappingExposure = 1.2;
    this.scene.add(this.holder);
    this.listen();
    this.frame = requestAnimationFrame(this.tick);
  }

  // puts a build on the stand. says false when a model couldn't load
  async show(build: Build): Promise<boolean> {
    const { item, finish, extras } = partsOf(build);
    const key = this.wanted = JSON.stringify([build.item, build.finish, build.extra]);
    const list = [...item.files.map((file) => ({ file, at: undefined as readonly [number, number, number] | undefined })), ...extras.flatMap((e) => e.files)];
    try {
      const [models] = await Promise.all([Promise.all(list.map((f) => load(f.file))), this.room]);
      if (this.wanted !== key) return true;
      this.holder.clear();
      const box = new THREE.Box3();
      models.forEach((m, i) => {
        m.position.set(...(list[i].at ?? [0, 0, 0]));
        m.traverse((o) => { if (o instanceof THREE.Mesh && !(o.material as THREE.MeshStandardMaterial).map) { paint(o, finish.paint[o.name] ?? PAINT[o.name]); if (i < item.files.length) this.stamp(o, item.id, item.marks ?? []); } });
        this.holder.add(m);
        box.expandByObject(m);
      });
      const size = box.getSize(new THREE.Vector3());
      this.widest = Math.max(size.x, size.y) * 1.25;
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

  // the way in through the target: it hangs there, then the shots, then it's gone
  hang() { this.way = 0; this.firing = false; }
  fire() { this.firing = true; }
  over() { this.way = null; }

  // glides to a spot. jump goes there right away
  look(v: View, jump = false) {
    this.wantAt.set(...v.at);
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
  zoom(k: number) { this.wantSpan = Math.min(this.widest * 1.3, Math.max(0.07, this.wantSpan * k)); }
  // how much of the right side, the bottom and the top the controls cover, as shares of the screen
  setCovered(right: number, bottom: number, top: number) { this.covered = [right, bottom, top]; }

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

  private readonly tick = (now: number) => {
    this.frame = requestAnimationFrame(this.tick);
    const dt = Math.min(0.1, (now - this.last) / 1000);
    this.last = now;
    const { canvas, camera, renderer } = this, w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    const dots = Math.min(devicePixelRatio, 2);
    if (canvas.width !== Math.floor(w * dots) || canvas.height !== Math.floor(h * dots)) { renderer.setPixelRatio(dots); renderer.setSize(w, h, false); }
    const k = this.still.matches ? 1 : 1 - Math.exp(-dt / 0.14);
    this.at.lerp(this.wantAt, k);
    this.span += (this.wantSpan - this.span) * k;
    this.spill += (this.wantSpill - this.spill) * k;
    this.yaw += (this.wantYaw - this.yaw) * k;
    this.pitch += (this.wantPitch - this.pitch) * k;
    const [right, bottom, top] = this.covered, aspect = w / h;
    // stand far enough back that the view fits the part of the screen nothing covers
    const wide = aspect * (1 - right), high = 1 - bottom - top;
    const d = this.span / 2 / Math.tan((camera.fov * Math.PI) / 360) / Math.min(wide, high * this.spill);
    camera.position.set(this.at.x + Math.sin(this.yaw) * Math.cos(this.pitch) * d, this.at.y + Math.sin(this.pitch) * d, this.at.z + Math.cos(this.yaw) * Math.cos(this.pitch) * d);
    camera.lookAt(this.at);
    camera.aspect = aspect;
    camera.near = Math.max(0.01, d * 0.05);
    camera.far = d * 4 + 3;
    camera.setViewOffset(1000 * aspect, 1000, right * 500 * aspect, (bottom - top) * 500, 1000 * aspect, 1000);
    // the lights stay put around the camera, like turning the thing in your hands
    this.scene.environmentRotation.y = this.yaw;
    if (this.way !== null && this.firing) {
      this.way += dt;
      // the piece comes closer as you come down the lane toward it
      if (this.way < THROUGH) this.span = this.wantSpan * 1.35;
      if (this.way > DONE) this.way = null;
    }
    this.range.place(this.way, Math.sin(this.yaw), Math.sin(this.pitch) - 0.16, Math.max(0, 1 - this.span / this.widest), aspect, [right * 500 * aspect, (bottom - top) * 500], h * dots);
    renderer.clear();
    if (!this.alone) this.range.behind(renderer);
    renderer.clearDepth();
    // the piece waits until the paper fills the view, or it would hang there beside the target
    if (this.way === null || this.way > CLOSE) renderer.render(this.scene, camera);
    this.range.before(renderer, this.way);
  };

  dispose() {
    cancelAnimationFrame(this.frame);
    for (const f of this.tidy) f();
    void this.room.then((t) => t.dispose(), () => {});
    for (const t of this.words.values()) t.dispose();
    this.range.dispose();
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
