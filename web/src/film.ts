import * as THREE from 'three';

// the camera's film: everything is drawn with real light levels first, then this adds glow, motion blur, grading and grain

const FULL = 'varying vec2 u; void main() { u = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const pass = (uniforms: Record<string, THREE.IUniform>, fragmentShader: string, more: Partial<THREE.ShaderMaterialParameters> = {}) =>
  new THREE.ShaderMaterial({ uniforms, vertexShader: FULL, fragmentShader, depthTest: false, depthWrite: false, toneMapped: false, ...more });
const target = (more: THREE.RenderTargetOptions = {}) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false, ...more });

// how the camera moved since the last frame, for the piece and for the room behind it
export type Move = { was: THREE.Matrix4; back: THREE.Matrix4 };
const LEVELS = 5;

export class Film {
  // the full picture in real light levels, and a small one for the soft room behind
  readonly shot = target({ depthBuffer: true, samples: 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) });
  readonly soft = target();
  // the finished pictures of a view that holds still, averaged into one
  private readonly sum = target();
  private readonly blend = pass({ from: { value: null }, share: { value: 1 } }, 'uniform sampler2D from; uniform float share; varying vec2 u; void main() { gl_FragColor = vec4(texture2D(from, u).rgb, share); }', { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  private readonly one = target();
  private readonly glow = Array.from({ length: LEVELS }, () => target());
  private readonly quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
  private readonly eye = new THREE.Camera();
  private readonly stage = new THREE.Scene().add(this.quad);
  private readonly copy = pass({ from: { value: this.soft.texture } }, 'uniform sampler2D from; varying vec2 u; void main() { gl_FragColor = vec4(texture2D(from, u).rgb, 1.0); }');
  private readonly down = pass({ from: { value: null }, dot_: { value: new THREE.Vector2() }, first: { value: 0 } }, `uniform sampler2D from; uniform vec2 dot_; uniform float first; varying vec2 u;
    vec3 at(float x, float y) { vec3 c = texture2D(from, u + vec2(x, y) * dot_).rgb; float m = max(c.r, max(c.g, c.b)); return first > 0.5 ? min(c, vec3(24.0)) * smoothstep(0.9, 2.6, m) : c; }
    void main() { gl_FragColor = vec4(at(0.0, 0.0) * 0.25 + (at(-1.0, -1.0) + at(1.0, -1.0) + at(-1.0, 1.0) + at(1.0, 1.0)) * 0.125 + (at(-2.0, 0.0) + at(2.0, 0.0) + at(0.0, -2.0) + at(0.0, 2.0)) * 0.0625, 1.0); }`);
  private readonly up = pass({ from: { value: null }, dot_: { value: new THREE.Vector2() } }, `uniform sampler2D from; uniform vec2 dot_; varying vec2 u;
    void main() { vec3 c = texture2D(from, u).rgb * 0.25; for (int i = 0; i < 6; i++) { float a = float(i) * 1.0472; c += texture2D(from, u + vec2(cos(a), sin(a)) * dot_ * 1.6).rgb * 0.125; } gl_FragColor = vec4(c * 0.72, 1.0); }`,
  { blending: THREE.AdditiveBlending, transparent: true });
  private readonly last = pass({
    shot: { value: this.shot.texture }, deep: { value: this.shot.depthTexture }, glow: { value: this.glow[0].texture },
    was: { value: new THREE.Matrix4() }, back: { value: new THREE.Matrix4() }, blur: { value: 0 }, clock: { value: 0 }, size: { value: new THREE.Vector2() }, light: { value: 1 },
  }, `uniform sampler2D shot, deep, glow; uniform mat4 was, back; uniform float blur, clock, light; uniform vec2 size; varying vec2 u;
    float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
    // the film curve: dark parts stay dark, lamps roll off instead of clipping
    vec3 curve(vec3 c) {
      c = mat3(0.59719, 0.07600, 0.02840, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777) * c;
      c = (c * (c + 0.0245786) - 0.000090537) / (c * (0.983729 * c + 0.4329510) + 0.238081);
      return clamp(mat3(1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602) * c, 0.0, 1.0);
    }
    void main() {
      vec3 c = max(texture2D(shot, u).rgb, 0.0);
      if (blur > 0.0) {
        // where this spot was a moment ago, and a smear along the way from there
        float z = texture2D(deep, u).r; vec4 p = (z < 1.0 ? was : back) * vec4(u * 2.0 - 1.0, z < 1.0 ? z * 2.0 - 1.0 : 1.0, 1.0);
        vec2 way = p.w > 0.0 ? (u - (p.xy / p.w * 0.5 + 0.5)) * blur : vec2(0.0); float far_ = length(way);
        way *= min(1.0, 0.09 / max(far_, 1e-5));
        if (far_ * size.y > 1.0) { float j = hash(gl_FragCoord.xy + clock); c = vec3(0.0); for (int i = 0; i < 12; i++) c += min(texture2D(shot, u + way * ((float(i) + j) / 12.0 - 0.5)).rgb, vec3(30.0)); c /= 12.0; }
      }
      c = (c + texture2D(glow, u).rgb * 0.16) * light;
      vec2 v = (u - 0.5) * vec2(min(size.x / size.y, 1.6), 1.0); c *= 1.0 - 0.42 * smoothstep(0.25, 1.05, length(v));
      c = curve(c);
      // the grade: cool shadows, warm lights, a touch less color overall
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
      c = mix(vec3(l), c, 0.94);
      c += (1.0 - smoothstep(0.0, 0.4, l)) * vec3(-0.004, 0.0, 0.008) + smoothstep(0.35, 0.95, l) * vec3(0.014, 0.004, -0.014);
      c = pow(max(c, 0.0), vec3(1.0 / 2.2));
      c += (hash(gl_FragCoord.xy + fract(clock) * 911.0) - 0.5) * mix(0.016, 0.008, l);
      gl_FragColor = vec4(c, 1.0);
    }`);

  constructor(private readonly r: THREE.WebGLRenderer) { this.quad.frustumCulled = false; }

  fit(w: number, h: number) {
    if (this.shot.width === w && this.shot.height === h) return;
    this.shot.setSize(w, h);
    this.soft.setSize(Math.ceil(w / 2.5), Math.ceil(h / 2.5));
    this.glow.forEach((g, i) => g.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))));
    this.last.uniforms.size.value.set(w, h);
  }

  private draw(m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) { this.quad.material = m; this.r.setRenderTarget(to); this.r.render(this.stage, this.eye); }

  // lays the soft room down first, everything else is drawn over it
  backdrop() { this.draw(this.copy, this.shot); }

  // blur is how much of a frame the shutter stays open. still counts the frames of a view that isn't moving, -1 when it is
  finish(move: Move, blur: number, clock: number, light: number, still = -1) {
    const { glow, down, up, last } = this;
    glow.forEach((g, i) => {
      const from = i ? glow[i - 1] : this.shot;
      down.uniforms.from.value = from.texture; down.uniforms.first.value = i ? 0 : 1; down.uniforms.dot_.value.set(1 / from.width, 1 / from.height);
      this.draw(down, g);
    });
    for (let i = LEVELS - 1; i > 0; i--) { up.uniforms.from.value = glow[i].texture; up.uniforms.dot_.value.set(1 / glow[i].width, 1 / glow[i].height); this.draw(up, glow[i - 1]); }
    const u = last.uniforms;
    u.was.value.copy(move.was); u.back.value.copy(move.back); u.blur.value = blur; u.clock.value = clock % 64; u.light.value = light;
    if (still < 0) { this.draw(last, null); return; }
    // every new picture counts as much as each one before it
    this.sum.setSize(this.shot.width, this.shot.height); this.one.setSize(this.shot.width, this.shot.height);
    this.draw(last, this.one);
    this.blend.uniforms.from.value = this.one.texture; this.blend.uniforms.share.value = 1 / (still + 1); this.draw(this.blend, this.sum);
    this.copy.uniforms.from.value = this.sum.texture; this.draw(this.copy, null); this.copy.uniforms.from.value = this.soft.texture;
  }

  dispose() {
    for (const t of [this.shot, this.soft, this.sum, this.one, ...this.glow]) t.dispose();
    for (const m of [this.copy, this.blend, this.down, this.up, this.last]) m.dispose();
    this.quad.geometry.dispose();
  }
}
