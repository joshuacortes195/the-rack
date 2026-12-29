import * as THREE from 'three';
import { ended, step } from './loading.ts';

// the place: a gun wall, with a free spot in the middle for whatever you're building. it's one picture on a flat wall,
// the same one from the first lamp to the last click. models/blender/wall.py makes it

// the picture in metres: how much wall is on it, and how high its middle hangs over the floor
const WIDE = 7.2, TALL = 3.0;
// how far from the wall the camera rests, and where the free spot is compared to the middle of the picture
const REST = 4.7, SPOT = 0.02;
// the way in, in seconds: the lamp over the free spot comes on, then the ones beside it, the camera backs up,
// and the piece comes off its hooks
const LAMPS = [0.35, 1.15, 1.6], BACK = [0.5, 2.3] as const, OFF = [1.9, 3.3] as const;
// when the controls come in, and when it's over
export const ARRIVE = 2.5, DONE = 3.5;
// how far from the wall it starts
const NEAR = 1.7;

const ease = (a: number, b: number, t: number) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * k * (k * (k * 6 - 15) + 10); };
// a lamp that flickers twice before it stays on
const lampOn = (t: number) => (t <= 0 ? 0 : t < 0.05 ? 0.7 : t < 0.12 ? 0.08 : t < 0.17 ? 0.85 : t < 0.24 ? 0.25 : 1 - 0.75 * Math.exp(-(t - 0.24) * 9));

// where the piece is on the way in: how far from the camera, how much of its turn is done, and how lit it is. away is where it ends up
export type Moment = { away: number; turned: number; lit: number };
export function moment(t: number, away: number): Moment {
  const out = ease(BACK[0], BACK[1], t);
  return { away: NEAR + (away - NEAR) * out, turned: ease(OFF[0], OFF[1], t), lit: 0.015 + 0.985 * lampOn(t - LAMPS[0]) };
}

export class Wall {
  readonly camera = new THREE.PerspectiveCamera(22, 1, 0.05, 30);
  private readonly scene = new THREE.Scene();
  private readonly face: THREE.ShaderMaterial;
  private photo: THREE.Texture | null = null;
  // changes when the wall needs drawing again
  look = '';

  constructor() {
    this.face = new THREE.ShaderMaterial({
      depthTest: false, depthWrite: false,
      uniforms: { photo: { value: null }, lamps: { value: new THREE.Vector3(1, 1, 1) }, soft: { value: 1 } },
      vertexShader: 'varying vec2 p; void main() { p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform sampler2D photo; uniform vec3 lamps; uniform float soft; varying vec2 p;
        // back from a flat picture to real light: lit edges end up brighter than the boards
        vec3 real(vec3 c) { c = pow(c, vec3(2.2)); float m = max(c.r, max(c.g, c.b)); return c * (1.0 + 2.5 * pow(m, 4.0)); }
        void main() {
          vec2 u = vec2(p.x / ${WIDE.toFixed(1)}, p.y / ${TALL.toFixed(1)}) + 0.5;
          vec3 c = vec3(0.0); float sum = 0.0;
          // a ring of samples puts it out of focus once the piece is off the wall
          for (int i = 0; i < 36; i++) {
            float a = float(i) * 2.399963, r = sqrt((float(i) + 0.5) / 36.0) * 0.024 * soft;
            vec3 s = real(textureLod(photo, u + vec2(cos(a) * r / ${WIDE.toFixed(1)}, sin(a) * r / ${TALL.toFixed(1)}), 1.4 * soft).rgb);
            float w = 0.25 + min(dot(s, s), 4.0); c += s * w; sum += w;
          }
          c /= sum;
          // every bay has its own lamps
          float x = abs(p.x), one = smoothstep(0.62, 0.78, x), two = smoothstep(2.02, 2.18, x);
          float on = mix(mix(lamps.x, lamps.y, one), lamps.z, two);
          // past the picture it just gets dark
          vec2 e = smoothstep(vec2(0.0), vec2(0.02, 0.06), min(u, 1.0 - u));
          gl_FragColor = vec4(c * on * e.x * e.y, 1.0);
        }`,
    });
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), this.face);
    wall.frustumCulled = false;
    this.scene.add(wall);
  }

  async load(): Promise<void> {
    step('wall', 0);
    this.photo = await new THREE.TextureLoader().loadAsync('./wall.webp');
    ended('wall');
    this.photo.wrapS = this.photo.wrapT = THREE.ClampToEdgeWrapping;
    this.photo.generateMipmaps = true;
    this.photo.minFilter = THREE.LinearMipmapLinearFilter;
    this.face.uniforms.photo.value = this.photo;
  }

  // t is seconds into the way in, or null once it's over. away is how far the camera is from the piece, so they match while it hangs there
  place(t: number | null, away: number, close: number, aspect: number, offset: readonly [number, number]) {
    const c = this.camera, u = this.face.uniforms;
    const off = t === null ? 1 : ease(OFF[0], OFF[1], t), far = REST - close * 0.7;
    c.position.set(0, SPOT, (away + 0.05) * (1 - off) + far * off);
    c.aspect = aspect;
    c.setViewOffset(1000 * aspect, 1000, offset[0], offset[1], 1000 * aspect, 1000);
    c.updateMatrixWorld();
    u.soft.value = off;
    if (t === null) u.lamps.value.set(1, 1, 1); else u.lamps.value.set(...(LAMPS.map((a) => 0.012 + 0.988 * lampOn(t - a)) as [number, number, number]));
    this.look = [c.position.z, off, ...u.lamps.value.toArray(), ...offset].map((n) => n.toFixed(4)).join();
  }

  // the light of this room on the piece: the wall glowing behind it, and soft lamps overhead that no picture is bright enough for
  light(r: THREE.WebGLRenderer): THREE.Texture {
    const all = new THREE.Scene(), extra: THREE.Mesh[] = [];
    const lamp = (x: number, y: number, z: number, w: number, l: number, color: string, power: number) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, l), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(power), side: THREE.DoubleSide, toneMapped: false }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); extra.push(m); all.add(m);
    };
    // two long tubes overhead, a warm one low on the left and a cool one on the right
    lamp(-1.5, 2.5, 1.2, 0.35, 5, '#eef3ff', 26); lamp(1.7, 2.5, -0.8, 0.35, 5, '#eef3ff', 20);
    lamp(-4.6, 0.8, 1.6, 1.1, 2.2, '#ffc58c', 8); lamp(5.2, 0.6, 2.4, 0.7, 2.4, '#d6e4ff', 6);
    // a dim room all around, so nothing turns black
    const dim = new THREE.Mesh(new THREE.BoxGeometry(14, 6, 14), new THREE.MeshBasicMaterial({ color: '#4a4038', side: THREE.BackSide }));
    extra.push(dim); all.add(dim);
    const wall = this.scene.children[0], u = this.face.uniforms;
    u.soft.value = 1; u.lamps.value.set(1, 1, 1); wall.position.z = -1.2; all.add(wall);
    (wall as THREE.Mesh).renderOrder = 1; for (const m of extra) if (m !== dim) m.renderOrder = 2;
    const was = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
    const p = new THREE.PMREMGenerator(r), t = p.fromScene(all, 0, 0.05, 60, { size: 512, position: new THREE.Vector3() }).texture;
    r.toneMapping = was; p.dispose(); wall.position.z = 0; this.scene.add(wall);
    for (const m of extra) { m.geometry.dispose(); (m.material as THREE.Material).dispose(); }
    return t;
  }

  behind(r: THREE.WebGLRenderer) { r.render(this.scene, this.camera); }

  dispose() { this.photo?.dispose(); this.face.dispose(); this.scene.traverse((o) => { if (o instanceof THREE.Mesh) o.geometry.dispose(); }); }
}
