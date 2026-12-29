import * as THREE from 'three';

// what the piece sits over: a round, polished stand that mirrors it and catches its shadow, and the dust in the air around it

const DUST = 260;

export class Stand {
  readonly group = new THREE.Group();
  readonly dust: THREE.Points;
  private readonly mirror = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 2 });
  private readonly eye = new THREE.PerspectiveCamera();
  private readonly to = { value: new THREE.Matrix4() }; private readonly seen = { value: this.mirror.texture }; private readonly dot = { value: new THREE.Vector2() };
  private readonly top: THREE.Mesh<THREE.CircleGeometry, THREE.MeshStandardMaterial>;

  constructor() {
    const face = new THREE.MeshStandardMaterial({ color: '#1b1c1e', roughness: 0.22, metalness: 0.3 });
    face.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { to: this.to, seen: this.seen, dot_: this.dot });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 to; varying vec4 vM; varying vec2 vD;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvM = to * modelMatrix * vec4(position, 1.0); vD = position.xy;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        uniform sampler2D seen; uniform vec2 dot_; varying vec4 vM; varying vec2 vD;
        float hs(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float gr(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs(i), hs(i + vec2(1, 0)), f.x), mix(hs(i + vec2(0, 1)), hs(i + vec2(1, 1)), f.x), f.y); }`)
        // wiped with a cloth, so the shine is a bit uneven
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * (0.8 + 0.4 * gr(vD * 7.0) + 0.15 * gr(vD * 60.0));')
        .replace('#include <opaque_fragment>', `
          vec2 m = vM.xy / vM.w; vec4 sum = vec4(0.0); float turn = hs(gl_FragCoord.xy) * 6.283;
          // one bad dot in the mirror would turn into a whole disc, so every sample is kept in range
          for (int i = 0; i < 12; i++) { float a = float(i) * 2.399963 + turn, r = sqrt((float(i) + 0.5) / 12.0) * (0.8 + 7.0 * roughnessFactor); vec4 s = texture2D(seen, m + vec2(cos(a), sin(a)) * r * dot_); sum += clamp(s, vec4(0.0), vec4(vec3(3.0), 1.0)); }
          sum /= 12.0;
          float edge = pow(1.0 - saturate(dot(normal, normalize(vViewPosition))), 5.0);
          // the piece covers up the room where its mirror image is
          outgoingLight = mix(outgoingLight, sum.rgb / max(sum.a, 0.001) * (0.34 + 0.6 * edge) + outgoingLight * 0.3, sum.a);
          #include <opaque_fragment>`);
    };
    this.top = new THREE.Mesh(new THREE.CircleGeometry(1, 128), face);
    this.top.rotation.x = -Math.PI / 2; this.top.receiveShadow = true;
    // a rounded edge that catches the lamps, and the column it stands on
    const line = [[1, 0], [1.006, -0.002], [1.01, -0.007], [1.01, -0.03], [1.004, -0.036], [0.5, -0.05], [0.13, -0.09], [0.11, -0.2], [0.11, -4]].map(([x, y]) => new THREE.Vector2(x, y));
    const rim = new THREE.Mesh(new THREE.LatheGeometry(line, 128), new THREE.MeshStandardMaterial({ color: '#3b3c3f', roughness: 0.3, metalness: 0.9, side: THREE.DoubleSide }));
    this.group.add(this.top, rim);

    const spots = new Float32Array(DUST * 3), seeds = new Float32Array(DUST);
    for (let i = 0; i < DUST; i++) { spots.set([Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5], i * 3); seeds[i] = Math.random(); }
    const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(spots, 3)).setAttribute('seed', new THREE.BufferAttribute(seeds, 1));
    this.dust = new THREE.Points(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { clock: { value: 0 }, wide: { value: 1 }, tall: { value: 900 } },
      // it drifts slowly, and lights up where it crosses a beam
      vertexShader: `attribute float seed; uniform float clock, wide, tall; varying float a;
        void main() {
          vec3 p = position + vec3(sin(clock * 0.11 + seed * 40.0) * 0.05 + clock * 0.004, -clock * 0.006 * (0.4 + seed), cos(clock * 0.09 + seed * 70.0) * 0.05);
          p = (fract(p + 0.5) - 0.5) * wide * 1.6;
          vec4 v = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * v;
          float off = abs(-v.z - length(cameraPosition)) / wide, size = (0.0007 + 0.0009 * seed + 0.0035 * off * off) * wide;
          gl_PointSize = clamp(size * projectionMatrix[1][1] * tall / -v.z, 1.0, 26.0);
          float beam = 0.25 + pow(0.5 + 0.5 * sin((p.x + p.y * 0.35) / wide * 9.0), 4.0);
          a = beam * (0.35 + 0.65 * sin(clock * (0.3 + seed) + seed * 50.0) * 0.5 + 0.3) * 0.5 / (1.0 + 60.0 * off * off);
        }`,
      fragmentShader: 'varying float a; void main() { float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(vec3(1.0, 0.86, 0.68) * a * 1.6 * smoothstep(1.0, 0.35, d), 1.0); }',
    }));
    this.dust.frustumCulled = false;
  }

  // sized for whatever is on it, just under its lowest spot
  under(box: THREE.Box3) {
    const c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3()), r = Math.max(s.x, s.z, s.y * 0.35) * 1.5;
    this.group.position.set(c.x, box.min.y - Math.max(0.012, s.y * 0.03), c.z);
    this.group.scale.setScalar(r);
    const u = (this.dust.material as THREE.ShaderMaterial).uniforms;
    this.dust.position.copy(c); u.wide.value = Math.max(s.x, s.y);
  }

  // nothing moved, so the last mirror picture is still right
  private same = '';
  stale() { this.same = ''; }

  // draws the piece the way the polished top sees it
  reflect(r: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.PerspectiveCamera, w: number, h: number, hide: THREE.Object3D[], less = 2) {
    const y = this.group.position.y;
    this.group.visible = camera.position.y > y + 0.002;
    if (!this.group.visible) return;
    const now = [w, h, less, ...camera.matrixWorld.elements, ...camera.projectionMatrix.elements].map((n) => n.toFixed(4)).join();
    if (now === this.same) return;
    this.same = now;
    this.mirror.setSize(Math.ceil(w / less), Math.ceil(h / less)); this.dot.value.set(2 / w, 2 / h);
    const { eye } = this, flip = new THREE.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * y, 0, 0, 1, 0, 0, 0, 0, 1), to = new THREE.Vector3(0, 0, -1).transformDirection(camera.matrixWorld);
    eye.position.copy(camera.position).applyMatrix4(flip);
    eye.up.set(0, -1, 0);
    eye.lookAt(eye.position.x + to.x, eye.position.y - to.y, eye.position.z + to.z);
    eye.updateMatrixWorld();
    eye.projectionMatrix.copy(camera.projectionMatrix); eye.projectionMatrixInverse.copy(camera.projectionMatrixInverse);
    this.to.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(eye.projectionMatrix).multiply(eye.matrixWorldInverse);
    const seen = hide.map((o) => o.visible);
    for (const o of hide) o.visible = false;
    this.group.visible = false;
    r.setRenderTarget(this.mirror); r.setClearColor(0, 0); r.clear(); r.render(scene, eye);
    hide.forEach((o, i) => { o.visible = seen[i]; });
    this.group.visible = true;
  }

  dispose() { this.mirror.dispose(); this.dust.geometry.dispose(); (this.dust.material as THREE.Material).dispose(); this.group.traverse((o) => { if (o instanceof THREE.Mesh) { o.geometry.dispose(); (o.material as THREE.Material).dispose(); } }); }
}
