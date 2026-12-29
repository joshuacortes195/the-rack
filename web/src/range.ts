import * as THREE from 'three';
import { ended, step } from './loading.ts';

// the place: an indoor range, seen from down the lane toward the booths. it's one photo folded into a real room, so the camera can
// move through it. the same room is there from the first bullet hole to the last click

// the photo in its own pixels: how big, where its middle line and horizon are, and how strong its lens was
const PHOTO = { w: 1530, h: 656, x: 765, y: 385, lens: 1190 };
// the room in metres. booths at zero, the lane runs toward the camera
const EYE = 1.6, FAR = 19.4, SIDE = 7.1, ROOF = 4.16, LONG = 26;
// where the camera rests, where the target hangs and where the way in starts
export const REST = 17.4, TARGET = 18.6, START = 21.7;
// every shot: when, where on the paper in metres, and how big. the last one is the one to fly through
const SHOTS = [[0.25, -0.021, 0.014], [0.52, 0.018, 0.021], [0.72, -0.012, -0.019], [0.95, 0.024, -0.009], [1.14, -0.003, 0.03], [1.36, 0, 0]] as const;
// when the camera starts to move, when only the holes are left to look through, when it's out the other side and when it's over
export const PUSH = 1.62, CLOSE = 2.28, THROUGH = 3.0, DONE = 3.7;

const NOISE = `
  float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float grain(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
  float layers(vec2 p) { return grain(p) * 0.5 + grain(p * 2.1 + 7.3) * 0.27 + grain(p * 4.3 + 1.7) * 0.15 + grain(p * 8.9) * 0.08; }`;

export class Range {
  readonly camera = new THREE.PerspectiveCamera(22, 1, 0.05, 60);
  private readonly room = new THREE.Scene();
  private readonly front = new THREE.Scene();
  private readonly walls: THREE.ShaderMaterial;
  private readonly paper: THREE.ShaderMaterial;
  private readonly target = new THREE.Group();
  private readonly bits: { mesh: THREE.InstancedMesh; way: Float32Array };
  private photo: THREE.Texture | null = null;

  constructor() {
    const box = new THREE.BoxGeometry(SIDE * 2, ROOF, LONG).translate(0, ROOF / 2, LONG / 2);
    this.walls = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthTest: false, depthWrite: false,
      uniforms: { photo: { value: null }, lit: { value: 1 }, sharp: { value: 1 }, clock: { value: 0 }, eye: { value: new THREE.Vector3() } },
      vertexShader: 'varying vec3 p; void main() { p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }',
      // every spot in the room looks up where the photo's own camera saw it. a ring of samples keeps it softly out of focus
      fragmentShader: `uniform sampler2D photo; uniform float lit, sharp, clock; uniform vec3 eye; varying vec3 p;
        ${NOISE}
        // back from a flat photo to real light: lamps end up many times brighter than the walls
        vec3 real(vec3 c) { c = pow(c, vec3(2.2)); float m = max(c.r, max(c.g, c.b)); return c * (1.0 + 9.0 * pow(m, 5.0)); }
        void main() {
          // past the photo's own camera the room is the same thing mirrored
          float z = sharp > 0.5 ? p.z : ${(LONG / 2).toFixed(1)} - abs(p.z - ${(LONG / 2).toFixed(1)});
          float away = max(${FAR.toFixed(1)} - z, 1.2), k = ${PHOTO.lens.toFixed(1)} / away;
          vec2 u = vec2((${PHOTO.x.toFixed(1)} + p.x * k) / ${PHOTO.w.toFixed(1)}, 1.0 - (${PHOTO.y.toFixed(1)} - (p.y - ${EYE.toFixed(1)}) * k) / ${PHOTO.h.toFixed(1)});
          vec3 c = vec3(0.0); float sum = 0.0;
          for (int i = 0; i < 36; i++) {
            float a = float(i) * 2.399963, r = sqrt((float(i) + 0.5) / 36.0) * 0.0062;
            vec3 s = real(textureLod(photo, u + vec2(cos(a) * r * ${(PHOTO.h / PHOTO.w).toFixed(4)}, sin(a) * r), 1.2).rgb);
            // lamps stay bright when they blur
            float w = 0.25 + min(dot(s, s), 4.0); c += s * w; sum += w;
          }
          c /= sum;
          if (sharp > 0.5) {
            // light hanging in the air: walk through the stretch where the lamps are and add up the haze inside each beam
            vec3 way = p - eye; float far_ = length(way), air = 0.0; way /= far_;
            float to_ = min(-way.z, -0.05), start = clamp((eye.z - 6.6) / -to_, 0.0, far_), step_ = max(0.0, min(far_, (eye.z - 2.4) / -to_) - start) / 18.0;
            float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
            for (int i = 0; i < 18; i++) {
              vec3 q = eye + way * (start + (float(i) + j) * step_);
              // a row of lamps in the roof over the booths, one per lane
              float lane = (floor(q.x / 2.4) + 0.5) * 2.4, down = ${ROOF.toFixed(2)} - q.y, wide = 0.10 + down * 0.27;
              vec2 o = vec2(q.x - lane, q.z - 3.4 - down * 0.32) / wide;
              float fog = 0.55 + 0.9 * grain(vec2(q.x * 0.9 + clock * 0.03, q.y * 0.9 - clock * 0.02 + q.z * 0.4));
              air += exp(-dot(o, o) * 1.7) * fog / (0.35 + down * 0.8) * step_;
            }
            c += vec3(1.0, 0.72, 0.42) * air * 0.11;
          }
          gl_FragColor = vec4(c * lit, 1.0);
        }`.replace('void main', 'float hashed(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }\n        void main'),
    });
    this.room.add(new THREE.Mesh(box, this.walls));

    // the target, seen from behind: its rings show through the paper, and every hole tears toward you
    const shots = SHOTS.map(([, x, y]) => new THREE.Vector3(x, y, 0));
    this.paper = new THREE.ShaderMaterial({
      transparent: true, side: THREE.DoubleSide,
      uniforms: { shots: { value: shots }, clock: { value: 0 }, times: { value: SHOTS.map(([t]) => t) }, flash: { value: 0 }, pixel: { value: 0.001 } },
      vertexShader: 'varying vec2 p; void main() { p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform vec3 shots[${SHOTS.length}]; uniform float times[${SHOTS.length}]; uniform float clock, flash, pixel; varying vec2 p;
        ${NOISE}
        // where the torn edge is around a hole, as a share of its size
        float edge(float a, float seed) {
          float t = a / 6.2831853;
          float big = abs(fract(t * 5.0 + 0.35 * sin(a * 2.0 + seed)) - 0.5) * 2.0;
          vec2 c = vec2(cos(a), sin(a));
          return 0.62 + 0.42 * big * big + 0.30 * (layers(c * 3.1 + seed) - 0.5) + 0.16 * (layers(c * 17.0 + seed * 1.7) - 0.5) + 0.05 * (grain(c * 90.0 + seed) - 0.5);
        }
        float height(vec2 q) {
          float h = 0.0011 * layers(q * 5.0 + 3.0) + 0.00010 * layers(q * 60.0);
          // each hit sends a ripple out through the paper
          for (int i = 0; i < ${SHOTS.length}; i++) {
            float t = clock - times[i]; if (t < 0.0) continue;
            float d = length(q - shots[i].xy), front_ = t * 2.4;
            h += 0.0018 * exp(-t * 7.0) * sin((d - front_) * 70.0) * exp(-pow((d - front_) * 9.0, 2.0));
            h += 0.0022 * exp(-d * 62.0);
          }
          return h;
        }
        void main() {
          float e = max(pixel, 0.00004), h0 = height(p);
          vec2 slope = vec2(height(p + vec2(e, 0.0)) - h0, height(p + vec2(0.0, e)) - h0) / e;
          // rings printed on the other side
          float r = length(p), ink = 0.0;
          ink = max(ink, smoothstep(0.1206, 0.1194, r));
          for (int i = 1; i < 7; i++) { float R = float(i) * 0.04; ink = mix(ink, i < 3 ? 0.0 : 1.0, smoothstep(0.0011, 0.0005, abs(r - R))); }
          float fibre = layers(p * 900.0), cloud = layers(p * 34.0);
          vec3 paper_ = vec3(0.80, 0.765, 0.70) * (0.9 + 0.13 * cloud + 0.06 * (fibre - 0.5));
          paper_ = mix(paper_, paper_ * vec3(0.50, 0.49, 0.50), ink * 0.85);
          // the lamps overhead from the front, and the booths glowing through it
          float side_ = 0.52 + dot(slope, vec2(-0.35, 0.9)) * 0.55;
          float glow = 0.42 * exp(-dot(p, p) * 5.0) + flash * 0.9 * exp(-dot(p, p) * 9.0);
          vec3 c = paper_ * (vec3(0.94, 0.97, 1.0) * side_ + vec3(1.0, 0.74, 0.45) * glow * (1.0 - 0.45 * ink));
          float a = 1.0;
          for (int i = 0; i < ${SHOTS.length}; i++) {
            float t = clock - times[i]; if (t < 0.0) continue;
            vec2 q = p - shots[i].xy; float d = length(q), ang = atan(q.y, q.x), seed = float(i) * 5.17 + 1.3;
            float size = (i == ${SHOTS.length - 1} ? 0.0062 : 0.0046) * (1.0 - 0.35 * exp(-t * 40.0));
            float rim = edge(ang, seed) * size, soft_ = max(pixel * 0.8, 0.000012);
            // flaps: paper that split and curls at you, bright torn fibre along its edge and a shadow at its root
            float flap = smoothstep(size * 1.9, size * 0.8, d), split = abs(fract(ang / 6.2831853 * 5.0 + 0.35 * sin(ang * 2.0 + seed)) - 0.5) * 2.0;
            float lightSide = 0.5 + 0.5 * dot(q / max(d, 1e-6), vec2(-0.4, 0.92));
            c = mix(c, c * (0.55 + 0.75 * lightSide) + vec3(0.05), flap * 0.9);
            c *= 1.0 - 0.55 * flap * smoothstep(0.16, 0.0, split) * smoothstep(rim, rim + size * 0.25, d);
            c = mix(c, vec3(0.93, 0.89, 0.82) * (0.6 + 0.5 * lightSide) * (0.85 + 0.3 * grain(vec2(ang * 40.0, d * 9000.0))), smoothstep(size * 0.24, 0.0, d - rim) * 0.85);
            c *= 1.0 - 0.35 * smoothstep(size * 3.4, size * 1.6, d) * (1.0 - flap);
            a *= smoothstep(-soft_, soft_, d - rim);
          }
          gl_FragColor = vec4(pow(max(c, 0.0), vec3(2.2)) * 1.25, a);
        }`,
    });
    const sheet = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.84), this.paper);
    const steel = new THREE.MeshBasicMaterial({ color: '#17181a' }), light = new THREE.MeshBasicMaterial({ color: '#3a3c3f' });
    // the clamp and the arm it hangs from
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.035, 0.03), steel), top = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.004, 0.031), light), arm = new THREE.Mesh(new THREE.BoxGeometry(0.03, 1.6, 0.03), steel);
    bar.position.set(0, 0.425, 0); top.position.set(0, 0.444, 0); arm.position.set(0, 1.24, 0);
    this.target.add(sheet, bar, top, arm);
    this.target.position.set(0, EYE, TARGET);
    this.front.add(this.target);

    // scraps of paper that fly off each hit
    const each = 16, count = SHOTS.length * each, mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#cfc6b6', side: THREE.DoubleSide }), count), way = new Float32Array(count * 5);
    for (let i = 0; i < count; i++) {
      const s = SHOTS[Math.floor(i / each)], a = Math.random() * 6.28, out = Math.random() * 0.5;
      way.set([s[1], s[2], Math.cos(a) * out, Math.sin(a) * out + 0.15, 0.7 + Math.random() * 2.2], i * 5);
    }
    mesh.frustumCulled = false;
    this.bits = { mesh, way };
    this.front.add(mesh);
  }

  async load(): Promise<void> {
    step('range', 0);
    this.photo = await new THREE.TextureLoader().loadAsync('./range.webp');
    ended('range');
    // past the photo's edge it folds back, close to the camera there's a bit of floor it never saw
    this.photo.wrapS = this.photo.wrapT = THREE.MirroredRepeatWrapping;
    this.photo.generateMipmaps = true;
    this.photo.minFilter = THREE.LinearMipmapLinearFilter;
    this.walls.uniforms.photo.value = this.photo;
  }

  // how far the camera has to go at a moment of the way in. it closes on the hole at a steady rate, so it feels like flying
  private along(t: number): number {
    if (t <= PUSH) return START - 0.10 * t;
    if (t < THROUGH) {
      const k = (t - PUSH) / (THROUGH - PUSH), ease = k * k * (1.6 - 0.6 * k), from = START - 0.10 * PUSH - TARGET;
      return TARGET + from * (0.0062 / from) ** ease;
    }
    const k = Math.min(1, (t - THROUGH) / (DONE - THROUGH));
    return TARGET + (REST - TARGET) * (1 - (1 - k) ** 2.4);
  }

  // t is seconds into the way in, or null once it's over. lean and tip follow the way you turn the piece, a little
  place(t: number | null, lean: number, tip: number, close: number, aspect: number, offset: [number, number], tall: number) {
    const c = this.camera;
    let kick = 0, shake = 0;
    if (t !== null) for (const [at] of SHOTS) if (t > at) { const s = t - at; kick += Math.exp(-s * 16) * 0.9; shake += Math.exp(-s * 9) * Math.sin(s * 60); }
    const ease = t === null ? 1 : Math.min(1, Math.max(0, (t - THROUGH) / (DONE - THROUGH)));
    c.position.set(lean * 1.3 * ease, EYE + tip * 0.55 * ease, t === null ? REST - close * 3 : this.along(t));
    c.rotation.set((0.0016 * shake - tip * 0.028 * ease), lean * 0.075 * ease, 0.0022 * shake * (1 - ease));
    c.aspect = aspect;
    c.near = t !== null && t < THROUGH + 0.05 ? Math.max(0.0008, (c.position.z - TARGET) * 0.2) : 0.05;
    // the frame slides over to make room for the controls only once you're in
    c.setViewOffset(1000 * aspect, 1000, offset[0] * ease, offset[1] * ease, 1000 * aspect, 1000);
    this.walls.uniforms.lit.value = 1 + 0.05 * kick;
    this.walls.uniforms.eye.value.copy(c.position);
    if (t === null) return;
    const u = this.paper.uniforms;
    u.clock.value = t; u.flash.value = Math.min(1, kick);
    u.pixel.value = (Math.abs(c.position.z - TARGET) * 0.389) / Math.max(1, tall);
    // it swings a little on its clamp, and hangs still by the time you get close
    this.target.rotation.x = 0.03 * shake * (t < PUSH ? 1 : 0.3);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), { mesh, way } = this.bits;
    for (let i = 0; i < mesh.count; i++) {
      const [x, y, vx, vy, vz] = way.subarray(i * 5, i * 5 + 5), s = t - SHOTS[Math.floor(i / (mesh.count / SHOTS.length))][0], f = Math.max(0, s), drag = (1 - Math.exp(-f * 5)) / 5;
      e.set(f * 9 + i, f * 13 + i * 2, i);
      m.compose(new THREE.Vector3(x + vx * drag * 2, EYE + y + vy * drag * 2 - 1.6 * f * f, TARGET + 0.004 + vz * drag), q.setFromEuler(e), new THREE.Vector3().setScalar(s < 0 || s > 1.1 ? 0 : 0.0018 + 0.0022 * ((i * 7) % 5) / 5));
      mesh.setMatrixAt(i, m);
    }
    mesh.instanceMatrix.needsUpdate = true;
  }

  // the light of this same room on the piece. photos lose how bright lamps really are, so the ones overhead are hung again by hand
  light(r: THREE.WebGLRenderer): THREE.Texture {
    const all = new THREE.Scene(), u = this.walls.uniforms, lamps: THREE.Mesh[] = [];
    const lamp = (x: number, y: number, z: number, w: number, l: number, color: string, power: number) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, l), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(power), side: THREE.DoubleSide, toneMapped: false }));
      m.position.set(x, y, z); m.lookAt(0, 1.4, 13); lamps.push(m); all.add(m);
    };
    // two long tubes over the lane, a warm wash from the booths on the left and a low cool one from down the lane
    lamp(-1.5, 3.9, 14.2, 0.35, 5, '#eaf1ff', 26); lamp(1.7, 3.9, 12.2, 0.35, 5, '#eaf1ff', 20);
    lamp(-4.6, 2.2, 14.6, 1.1, 2.2, '#ffb469', 9); lamp(5.2, 2.0, 15.4, 0.7, 2.4, '#cfe0ff', 6);
    const room = this.room.children[0]; all.add(room); u.sharp.value = 0; u.lit.value = 1;
    const was = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
    const p = new THREE.PMREMGenerator(r), t = p.fromScene(all, 0, 0.05, 60, { size: 512, position: new THREE.Vector3(0, 1.4, 13) }).texture;
    r.toneMapping = was; p.dispose(); this.room.add(room); u.sharp.value = 1;
    for (const l of lamps) { l.geometry.dispose(); (l.material as THREE.Material).dispose(); }
    return t;
  }

  // the room goes behind the piece, and the target in front of it until you're through
  behind(r: THREE.WebGLRenderer, clock = 0) { this.walls.uniforms.clock.value = clock % 512; r.render(this.room, this.camera); }
  before(r: THREE.WebGLRenderer, t: number | null) { if (t !== null && t < THROUGH + 0.04) { r.clearDepth(); r.render(this.front, this.camera); } }

  dispose() {
    this.photo?.dispose(); this.walls.dispose(); this.paper.dispose(); this.bits.mesh.dispose();
    for (const s of [this.room, this.front]) s.traverse((o) => { if (o instanceof THREE.Mesh) o.geometry.dispose(); });
  }
}
