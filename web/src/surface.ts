import * as THREE from 'three';
import type { Mark } from './catalog.ts';

// what things are made of. each part gets the small marks its real finish has, drawn from where a spot is on it, in metres

export type Stuff = 'brushed' | 'blued' | 'matte' | 'sprayed' | 'anodized' | 'limb' | 'string' | 'rubber' | 'leather' | 'wood' | 'webbing' | 'forged' | 'flecked' | 'weave' | 'plain';
export const MOST_MARKS = 5;

const TOOLS = `
  varying vec3 vP, vN;
  uniform sampler2D words; uniform vec4 spots[${MOST_MARKS}]; uniform vec2 rows[${MOST_MARKS}]; uniform vec3 inks[${MOST_MARKS}];
  float hash(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
  float grain(vec3 p) {
    vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
      mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
  }
  // little pebbles with creases between them
  float pebble(vec3 p) {
    vec3 i = floor(p), f = fract(p); float a = 9.0, b = 9.0;
    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
      vec3 o = vec3(x, y, z), h = i + o, r = o + vec3(hash(h), hash(h + 17.3), hash(h + 41.7)) - f; float d = dot(r, r);
      if (d < a) { b = a; a = d; } else if (d < b) b = d;
    }
    return smoothstep(0.0, 0.35, sqrt(b) - sqrt(a));
  }
  // tilts a direction the way a small height would
  vec3 bumped(vec3 n, float h, float face) {
    vec3 x = dFdx(-vViewPosition), y = dFdy(-vViewPosition), r = cross(y, n), s = cross(n, x);
    float d = dot(x, r) * face;
    return normalize(abs(d) * n - sign(d) * (dFdx(h) * r + dFdy(h) * s));
  }
`;

// px is how many metres one dot on the screen covers, so marks too small to see fade out instead of sparkling
const LOOK: Record<Stuff, string> = {
  plain: '',
  // stainless: long fine lines from the belt, and faint clouds where hands have been
  brushed: `
    float near = 1.0 - smoothstep(0.00005, 0.00024, px), cloud = grain(vP * 90.0) * 0.6 + grain(vP * 260.0) * 0.4;
    float line = grain(vec3(vP.x * 130.0, vP.yz * 9000.0)) * 0.6 + grain(vec3(vP.x * 420.0, vP.yz * 21000.0)) * 0.4;
    normal = bumped(normal, 0.0000022 * line * near, faceDirection);
    roughnessFactor = clamp(roughnessFactor * (0.8 + 0.2 * cloud + 0.3 * mix(0.5, line, near)), 0.06, 1.0);
    diffuseColor.rgb *= 0.93 + 0.1 * mix(0.5, line, near);`,
  // blued steel: polished, a thin film of oil, a little brown where the color wore. duller finishes don't get the brown, it reads as rust there
  blued: `
    float cloud = grain(vP * 60.0) * 0.55 + grain(vP * 210.0) * 0.45, line = grain(vec3(vP.x * 9000.0, vP.yz * 700.0));
    float near = 1.0 - smoothstep(0.00005, 0.0002, px);
    normal = bumped(normal, 0.0000007 * line * near, faceDirection);
    float gloss = 1.0 - smoothstep(0.2, 0.3, roughnessFactor);
    roughnessFactor = clamp(roughnessFactor * (0.75 + 0.55 * cloud), 0.05, 1.0);
    diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.18, 1.0, 0.86), gloss * smoothstep(0.55, 0.8, cloud));`,
  // bead blasted or painted black
  matte: `
    float near = 1.0 - smoothstep(0.00005, 0.00022, px), cloud = grain(vP * 120.0) * 0.6 + grain(vP * 420.0) * 0.4;
    normal = bumped(normal, 0.000009 * grain(vP * 5200.0) * near, faceDirection);
    roughnessFactor = clamp(roughnessFactor + (cloud - 0.5) * 0.07, 0.08, 1.0);
    diffuseColor.rgb *= 0.95 + 0.1 * cloud;`,
  // a thin ceramic coat, the same color all over with a fine tooth to it
  sprayed: `
    float near = 1.0 - smoothstep(0.00005, 0.00024, px);
    normal = bumped(normal, 0.000008 * grain(vP * 4600.0) * near, faceDirection);
    diffuseColor.rgb *= 0.98 + 0.04 * grain(vP * 90.0);`,
  anodized: `
    float near = 1.0 - smoothstep(0.00006, 0.0003, px), cloud = grain(vP * 70.0) * 0.6 + grain(vP * 300.0) * 0.4;
    normal = bumped(normal, 0.000012 * grain(vP * 3800.0) * near, faceDirection);
    roughnessFactor = clamp(roughnessFactor + (cloud - 0.5) * 0.04, 0.08, 1.0);
    diffuseColor.rgb *= 0.98 + 0.04 * cloud;`,
  // glass fiber in resin: thin threads the length of the limb
  limb: `
    float near = 1.0 - smoothstep(0.0001, 0.0005, px), thread = grain(vec3(vP.x * 900.0, vP.y * 30.0, vP.z * 3400.0));
    normal = bumped(normal, 0.000004 * thread * near, faceDirection);
    diffuseColor.rgb *= 0.85 + 0.3 * mix(0.5, thread, near);
    roughnessFactor = clamp(roughnessFactor * (0.8 + 0.4 * grain(vP * 150.0)), 0.08, 1.0);`,
  // twisted strands
  string: `
    float turn = atan(vN.z, vN.x) / 6.2831853, strand = abs(fract(vP.y * 260.0 + turn * 3.0) - 0.5) * 2.0;
    float near = 1.0 - smoothstep(0.0003, 0.0011, px);
    normal = bumped(normal, 0.00022 * sqrt(strand) * near, faceDirection);
    diffuseColor.rgb *= mix(0.85, 0.5 + 0.6 * sqrt(strand), near);`,
  // woven nylon: small ribs that cross, seen along the strap
  webbing: `
    float near = 1.0 - smoothstep(0.0002, 0.0009, px), u = (vP.x + vP.y * 0.7) * 900.0, v = (vP.x * 0.7 - vP.y + vP.z) * 900.0;
    float weave = max(abs(sin(u)) * step(0.0, sin(v * 0.5)), abs(sin(v)) * step(sin(v * 0.5), 0.0));
    normal = bumped(normal, 0.00012 * weave * near, faceDirection);
    diffuseColor.rgb *= mix(0.95, 0.72 + 0.5 * weave, near);`,
  // dark flecks sprayed over a stock, all sizes, spread evenly
  flecked: `
    vec3 at_ = vP / 0.0026; float dark_ = 0.0;
    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
      vec3 h = floor(at_) + vec3(x, y, z), r = (h + vec3(hash(h), hash(h + 17.3), hash(h + 41.7)) - at_) * vec3(0.8, 1.0, 1.0);
      float big = 0.06 + 0.2 * hash(h + 5.1); dark_ = max(dark_, 1.0 - smoothstep(big - 0.04, big + 0.04 + px * 300.0, length(r) + 0.05 * grain(vP * 3000.0)));
    }
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.03, 0.022, 0.018), dark_ * 0.9);
    normal = bumped(normal, 0.00001 * grain(vP * 2400.0) * (1.0 - smoothstep(0.0001, 0.0004, px)), faceDirection);`,
  // chopped carbon pressed in resin: flakes lying every which way, each one catches the light by itself
  forged: `
    float best = 9.0; vec3 mine = vec3(0.0), at_ = vP * vec3(170.0, 330.0, 330.0) + 0.9 * grain(vP * 300.0);
    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
      vec3 h = floor(at_) + vec3(x, y, z), r = h + vec3(hash(h), hash(h + 17.3), hash(h + 41.7)) - at_; float d = dot(r, r);
      if (d < best) { best = d; mine = h; }
    }
    float flake = hash(mine + 5.1), thread = grain(vec3(vP.x * 2600.0, (vP.y + vP.z) * 9000.0, flake * 90.0));
    diffuseColor.rgb *= 0.42 + 1.15 * flake * flake + 0.16 * (thread - 0.5) * (1.0 - smoothstep(0.0001, 0.0004, px));
    roughnessFactor = clamp(roughnessFactor + (hash(mine + 9.7) - 0.5) * 0.3, 0.12, 1.0);`,
  // woven carbon under gloss: slanted steps, the two directions shine at different angles
  weave: `
    vec2 q = vec2(vP.x, vP.y + vP.z) / 0.0021; vec2 cell = floor(q), in_ = fract(q) - 0.5;
    float over = step(1.5, mod(cell.x + cell.y, 4.0)), curve_ = 1.0 - pow(abs(mix(in_.x, in_.y, over)) * 2.0, 3.0), near = 1.0 - smoothstep(0.0004, 0.0016, px);
    float lit_ = mix(0.62, 1.5, over) * (0.7 + 0.3 * curve_);
    diffuseColor.rgb *= mix(1.0, lit_, near);
    normal = bumped(normal, 0.00003 * curve_ * near, faceDirection);`,
  rubber: `
    float near = 1.0 - smoothstep(0.0001, 0.0004, px), cloud = grain(vP * 110.0);
    normal = bumped(normal, 0.00004 * pebble(vP / 0.0007) * near, faceDirection);
    roughnessFactor = clamp(roughnessFactor + (cloud - 0.5) * 0.16, 0.2, 1.0);
    diffuseColor.rgb *= 0.88 + 0.24 * cloud;`,
  // straight grain running up the bow, with short dark pores
  wood: `
    vec3 q = vec3(vP.x * 1900.0, vP.y * 34.0, vP.z * 1100.0);
    float streak = grain(q * 0.22) * 0.5 + grain(q) * 0.3 + grain(q * 2.6) * 0.2, pore = smoothstep(0.72, 0.9, grain(vec3(vP.x * 5200.0, vP.y * 260.0, vP.z * 3000.0)));
    diffuseColor.rgb *= (0.55 + 0.95 * streak) * (1.0 - 0.35 * pore * (1.0 - smoothstep(0.0001, 0.0005, px)));
    roughnessFactor = clamp(roughnessFactor + (streak - 0.5) * 0.2, 0.08, 1.0);`,
  leather: `
    float near = 1.0 - smoothstep(0.0002, 0.0008, px), cloud = grain(vP * 80.0);
    normal = bumped(normal, 0.00011 * pebble(vP / 0.0016) * near, faceDirection);
    roughnessFactor = clamp(roughnessFactor + (cloud - 0.5) * 0.25, 0.2, 1.0);
    diffuseColor.rgb *= 0.8 + 0.4 * cloud;`,
};

export type Extra = { words: { value: THREE.Texture | null }; spots: { value: THREE.Vector4[] }; rows: { value: THREE.Vector2[] }; inks: { value: THREE.Vector3[] } };
export const noMarks = (): Extra => {
  const each = <T,>(make: () => T) => Array.from({ length: MOST_MARKS }, make);
  return { words: { value: null }, spots: { value: each(() => new THREE.Vector4(0, 0, 0, 0)) }, rows: { value: each(() => new THREE.Vector2()) }, inks: { value: each(() => new THREE.Vector3()) } };
};

// how much light sinks in and comes back out, tinted by what it went through
const DEEP: Partial<Record<Stuff, [number, number, number]>> = { rubber: [0.16, 0.14, 0.13], leather: [0.4, 0.2, 0.12], wood: [0.42, 0.24, 0.12], webbing: [0.22, 0.2, 0.2], limb: [0.2, 0.17, 0.14], string: [0.35, 0.3, 0.24] };

// wood keeps its own pictures and only gets this shading when it has some
// bumpy parts carry the average of their bumps too, for when those are too small to see
export function made(stuff: Stuff, extra: Extra, bumpy = false): THREE.MeshPhysicalMaterial {
  const m = new THREE.MeshPhysicalMaterial({ vertexColors: true });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, extra);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP, vN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position; vN = normal;');
    const swap = (from: string, to: string) => { s.fragmentShader = s.fragmentShader.replace(from, to); };
    swap('#include <clearcoat_pars_fragment>', `#include <clearcoat_pars_fragment>\nuniform mat3 normalMatrix;\n${TOOLS}`);
    // the baked shading blocks light, it isn't a color
    swap('#include <color_fragment>', '');
    swap('#include <clearcoat_normal_fragment_maps>', `float px = max(length(dFdx(vP)), length(dFdy(vP)));
      ${bumpy ? `
      // from further back the carved texture turns into its own average, or it would crawl like static
      float back_ = smoothstep(0.00018, 0.00045, px); vec2 lean = vColor.ba * 2.0 - 1.0;
      vec3 calm = normalize(normalMatrix * vec3(lean, sign(vN.z) * sqrt(max(0.0, 1.0 - dot(lean, lean))))) * faceDirection;
      calm = mix(normal, calm, back_); normal = calm / max(length(calm), 0.05); nonPerturbedNormal = normal;` : ''}
      {${LOOK[stuff]}}
      // letters stamped into the flat of a side. each one says which side it's on
      for (int i = 0; i < ${MOST_MARKS}; i++) {
        vec4 at = spots[i]; float side = rows[i].y;
        if (side == 0.0 || vN.z * side < 0.35) continue;
        vec2 q = (vP.xy - at.xy) / at.zw; if (side < 0.0) q.x = 1.0 - q.x;
        if (q.x <= 0.0 || q.y <= 0.0 || q.x >= 1.0 || q.y >= 1.0) continue;
        float ink = texture2D(words, vec2(q.x, (q.y + rows[i].x) / ${MOST_MARKS}.0)).r;
        diffuseColor.rgb = mix(diffuseColor.rgb, inks[i], ink * 0.86);
        roughnessFactor = mix(roughnessFactor, 0.5, ink);
        normal = bumped(normal, -0.00004 * ink, faceDirection);
      }`);
    swap('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
      float open_ = ${bumpy ? 'mix(vColor.r, vColor.g, back_)' : 'vColor.r'}, facing = saturate(dot(geometryNormal, geometryViewDir));
      irradiance *= open_;${DEEP[stuff] ? `
      // light from the far side and around the corner, softened on its way through
      irradiance += (getIBLIrradiance(-geometryNormal) * 0.5 + getIBLIrradiance(normalize(geometryNormal + geometryViewDir)) * 0.5) * vec3(${DEEP[stuff]!.map((v) => v.toFixed(3)).join(', ')}) * (0.4 + 0.6 * open_);` : ''}
      radiance *= saturate(pow(facing + open_, exp2(-16.0 * material.roughness - 1.0)) - 1.0 + open_);
      #ifdef USE_CLEARCOAT
        clearcoatRadiance *= open_;
      #endif`);
  };
  m.customProgramCacheKey = () => stuff + bumpy;
  return m;
}

const ROW = 256;

// the warning label every laser sight has to carry, drawn around the middle of its row
function laser(g: CanvasRenderingContext2D) {
  // the row is much wider than the label, so everything gets stretched to come out right
  g.scale(2048 / 560, 1);
  g.fillStyle = '#fff'; g.strokeStyle = '#fff';
  g.lineWidth = 9; g.strokeRect(4, -124, 552, 232);
  g.lineWidth = 6; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(24, 78); g.lineTo(104, -62); g.lineTo(184, 78); g.closePath(); g.stroke();
  // the burst in the triangle
  for (let k = 0; k < 16; k++) { const a = (k / 16) * Math.PI * 2, far = k % 2 ? 20 : 30; g.lineWidth = 3; g.beginPath(); g.moveTo(104, 34); g.lineTo(104 + Math.cos(a) * far, 34 + Math.sin(a) * far); g.stroke(); }
  g.beginPath(); g.arc(104, 34, 9, 0, 7); g.fill();
  const say = (text: string, x: number, y: number, size: number, wide: number, weight = 600) => { g.font = `${weight} ${size}px "Archivo Variable", sans-serif`; g.textAlign = 'center'; g.fillText(text, x, y, wide); };
  say('CLASS 1 LASER PRODUCT', 306, -84, 36, 330, 800);
  say('This product complies with', 316, -44, 30, 310);
  say('21 CFR, Part 1040.10,', 330, -6, 30, 260);
  say('1040.11 and', 330, 32, 30, 200);
  say('IEC60825-1:2014', 330, 70, 30, 230);
  // the arrow that points at where the light comes out
  g.fillRect(494, -122, 6, 228);
  g.beginPath(); g.moveTo(528, -112); g.lineTo(552, -66); g.lineTo(504, -66); g.closePath(); g.fill();
  g.save(); g.translate(519, 24); g.rotate(-Math.PI / 2); say('LASER', 0, 0, 24, 120, 700); g.restore();
  g.save(); g.translate(540, 24); g.rotate(-Math.PI / 2); say('APERTURE', 0, 0, 24, 130, 700); g.restore();
}

// writes every mark on its own row of one picture
export function markPicture(marks: readonly Mark[]): THREE.Texture {
  const c = document.createElement('canvas');
  c.width = 2048; c.height = ROW * MOST_MARKS;
  const g = c.getContext('2d')!;
  g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = '#fff'; g.textBaseline = 'middle';
  marks.forEach((m, i) => {
    g.font = `${m.font ?? '500 192px "Archivo Variable", sans-serif'}`;
    g.save();
    // rows count up from the bottom, the way the shader reads them
    g.translate(0, c.height - ROW * i - 120);
    if (m.art) { laser(g); g.restore(); return; }
    g.scale(2048 / Math.max(1, g.measureText(m.text).width + 8), 1);
    g.fillText(m.text, 4, 0);
    g.restore();
  });
  const t = new THREE.CanvasTexture(c);
  t.anisotropy = 16;
  return t;
}
