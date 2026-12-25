import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { PAINT, partsOf, type Build, type Paint, type View } from './catalog.ts';

// the photo studio: a bright room with soft boxes, one item in the middle, and a camera that glides between spots

const loader = new GLTFLoader();
const files = new Map<string, Promise<THREE.Group>>();
// each model loads once. a failed one is forgotten so it can be tried again
function load(name: string): Promise<THREE.Group> {
  let found = files.get(name);
  if (!found) {
    found = loader.loadAsync(`./models/${name}.glb`).then(({ scene }) => {
      scene.traverse((o) => {
        if (!(o instanceof THREE.Mesh)) return;
        const m = o.material as THREE.MeshStandardMaterial;
        // the wood brings its own pictures, everything else gets painted here
        if (m.map) { for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8; return; }
        // the soft shading in the corners is too dark as it comes
        const c = o.geometry.attributes.color as THREE.BufferAttribute;
        for (let i = 0; i < c.count; i++) { const v = Math.sqrt(c.getX(i)); c.setXYZ(i, v, v, v); }
        o.material = new THREE.MeshPhysicalMaterial({ vertexColors: true });
      });
      return scene;
    });
    found.catch(() => files.delete(name));
    files.set(name, found);
  }
  return found;
}

// draws the lights once and turns them into the picture everything reflects
function bakeRoom(renderer: THREE.WebGLRenderer): THREE.Texture {
  const room = new THREE.Scene();
  room.background = new THREE.Color(0.32, 0.325, 0.33);
  const card = (x: number, y: number, z: number, w: number, h: number, power: number, soft = 1) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({
      side: THREE.DoubleSide, uniforms: { power: { value: power }, soft: { value: soft } },
      vertexShader: 'varying vec2 u; void main() { u = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying vec2 u; uniform float power, soft; void main() { vec2 e = smoothstep(vec2(1.0), vec2(1.0 - 0.35 * soft), abs(u)); gl_FragColor = vec4(vec3(power * e.x * e.y), 1.0); }',
    }));
    m.position.set(x, y, z);
    m.lookAt(0, 0, 0);
    room.add(m);
  };
  // one big box above, a strip on each side, long thin ones that run down a barrel, and black cards for hard edges
  card(0, 9, 2.5, 13, 8, 4, 2); card(-9, 2.5, 3, 5, 12, 4, 2); card(9, 2, 4, 2.4, 11, 4.5, 1.4);
  card(0, 5, 9, 16, 1.6, 7, 0.6); card(0, 7, -7, 16, 2, 6, 0.6); card(-3, 3, -9, 9, 5, 2.5, 2); card(4.5, -1, 9, 3, 6, 1, 2);
  card(-5, 0, 8, 2, 10, 0.05); card(5, 7, 6, 1.5, 6, 0.03); card(0, -8, 0, 14, 14, 0.7, 0.4);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const tex = pmrem.fromScene(room, 0, 0.1, 100, { size: 512 }).texture;
  pmrem.dispose();
  room.traverse((o) => { if (o instanceof THREE.Mesh) { o.geometry.dispose(); (o.material as THREE.Material).dispose(); } });
  return tex;
}

export class Stage {
  private readonly renderer: THREE.WebGLRenderer;
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.PerspectiveCamera(22, 1, 0.01, 30);
  private readonly holder = new THREE.Group();
  private readonly shadow: THREE.Mesh;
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
  private covered: [number, number] = [0, 0];
  private last = 0; private frame = 0;
  private readonly still = matchMedia('(prefers-reduced-motion: reduce)');
  private readonly tidy: (() => void)[] = [];

  constructor(private readonly canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.scene.environment = bakeRoom(this.renderer);
    this.scene.environmentIntensity = 1.25;
    this.shadow = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      vertexShader: 'varying vec2 p; void main() { p = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying vec2 p; void main() { gl_FragColor = vec4(0.02, 0.022, 0.025, 0.34 * exp(-dot(p, p) * 4.5) * smoothstep(1.0, 0.6, length(p))); }',
    }));
    this.scene.add(this.holder, this.shadow);
    this.listen();
    this.frame = requestAnimationFrame(this.tick);
  }

  // puts a build on the stand. says false when a model couldn't load
  async show(build: Build): Promise<boolean> {
    const { item, finish, extra } = partsOf(build);
    const key = this.wanted = JSON.stringify([build.item, build.finish, build.extra]);
    const list = [...item.files.map((file) => ({ file, at: undefined as readonly [number, number, number] | undefined })), ...(extra?.files ?? [])];
    try {
      const models = await Promise.all(list.map((f) => load(f.file)));
      if (this.wanted !== key) return true;
      this.holder.clear();
      const box = new THREE.Box3();
      models.forEach((m, i) => {
        m.position.set(...(list[i].at ?? [0, 0, 0]));
        m.traverse((o) => { if (o instanceof THREE.Mesh && !(o.material as THREE.MeshStandardMaterial).map) paint(o, finish.paint[o.name] ?? PAINT[o.name]); });
        this.holder.add(m);
        box.expandByObject(m);
      });
      const size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
      this.widest = Math.max(size.x, size.y) * 1.25;
      this.shadow.position.set(mid.x, box.min.y - 0.035, 0);
      this.shadow.scale.set(size.x * 0.75, 1, 0.16);
      return true;
    } catch { return false; }
  }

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
  // how much of the right side and the bottom a panel covers, as shares of the screen
  setCovered(right: number, bottom: number) { this.covered = [right, bottom]; }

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
    const [right, bottom] = this.covered, aspect = w / h;
    // stand far enough back that the view fits the part of the screen nothing covers
    const wide = aspect * (1 - right), high = 1 - bottom;
    const d = this.span / 2 / Math.tan((camera.fov * Math.PI) / 360) / Math.min(wide, high * this.spill);
    camera.position.set(this.at.x + Math.sin(this.yaw) * Math.cos(this.pitch) * d, this.at.y + Math.sin(this.pitch) * d, this.at.z + Math.cos(this.yaw) * Math.cos(this.pitch) * d);
    camera.lookAt(this.at);
    camera.aspect = aspect;
    camera.near = Math.max(0.01, d * 0.05);
    camera.far = d * 4 + 3;
    camera.setViewOffset(1000 * aspect, 1000, right * 500 * aspect, bottom * 500, 1000 * aspect, 1000);
    this.shadow.visible = this.pitch > 0.01;
    renderer.render(this.scene, camera);
  };

  dispose() {
    cancelAnimationFrame(this.frame);
    for (const f of this.tidy) f();
    this.scene.environment?.dispose();
    this.renderer.dispose();
  }
}

function paint(o: THREE.Mesh, p: Paint | undefined) {
  const m = o.material as THREE.MeshPhysicalMaterial, [color, rough, metal] = p ?? ['#808080', 0.5, 0];
  m.color.set(color);
  m.roughness = rough;
  m.metalness = metal;
}
