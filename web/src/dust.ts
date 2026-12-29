import * as THREE from 'three';

// the dust in the air around the piece

const DUST = 260;

export class Dust {
  readonly points: THREE.Points<THREE.BufferGeometry, THREE.ShaderMaterial>;

  constructor() {
    const spots = new Float32Array(DUST * 3), seeds = new Float32Array(DUST);
    for (let i = 0; i < DUST; i++) { spots.set([Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5], i * 3); seeds[i] = Math.random(); }
    const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(spots, 3)).setAttribute('seed', new THREE.BufferAttribute(seeds, 1));
    this.points = new THREE.Points(g, new THREE.ShaderMaterial({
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
    this.points.frustumCulled = false;
  }

  // spread out around whatever is on show
  around(box: THREE.Box3) {
    const s = box.getSize(new THREE.Vector3());
    box.getCenter(this.points.position); this.points.material.uniforms.wide.value = Math.max(s.x, s.y);
  }

  dispose() { this.points.geometry.dispose(); this.points.material.dispose(); }
}
