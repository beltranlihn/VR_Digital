// shaders.js — Proto Lab WGSL. Same body as Alma (matte, opaque, normals rebuilt from the deformation) plus
// what makes each daughter herself (petals, height, seed) and her states (hover, charge, level).
// Unreal mapping: shapeAt → World Position Offset, fs_body → Unlit Opaque with a LightDir parameter,
// particles → a static mesh of quads with everything in the vertex shader (like BP_AlmaAura_SC).

import { MATTE_WGSL } from '../alma-lab/matte.js';

export const UNIFORMS = [
  ['mat', 'v4'],      // matte: roughness (Oren-Nayar), normal softness, shadow lift, grain
  ['mat2', 'v4'],     // grain scale, velvet rim
  ['viewProj', 'm4'], ['model', 'm4'],
  ['cam', 'v4'],      // xyz camera, w time
  ['camR', 'v4'], ['camU', 'v4'],
  ['head', 'v4'],     // xyz viewer head, w shape clock (integrated: speed × hover × charge)
  ['obj', 'v4'],      // xyz center, w radius × animation scale
  ['obj2', 'v4'],     // x base radius, y presence 0..1, z is Alma (1/0)
  ['vdir', 'v4'], ['vup', 'v4'],
  ['stretch', 'v4'],  // object-space dir, amount
  ['lag', 'v4'],      // object-space dir, amount
  ['anim', 'v4'],     // x -, y excite, z -, w lift (whiteness)
  ['anim2', 'v4'],    // x -, y mote override (1 gather 2 scatter), z progress, w alpha
  ['shape', 'v4'],    // amp, freq, -, detail
  ['shape2', 'v4'],   // warp, seed
  ['form', 'v4'],     // petals, petal depth, twist, tall/squat
  ['form2', 'v4'],    // x petal angle (integrated)
  ['ch', 'v4'],       // charge fill 0..1, heartbeat depth, heartbeat phase, tremble
  ['ch2', 'v4'],      // charge deformation boost, charge color, level 0..1, hover weight
  ['audio', 'v4'],    // Alma: env, -, -, highs
  ['rip', 'a4:8'],    // 8 ripples: age, strength, origin offset
  ['va', 'v4'],       // ripple amp, speed, width, fade
  ['va2', 'v4'],      // Alma: lean toward you, shiver, shiver freq, body swell
  ['lightDir', 'v4'], ['ramp', 'v4'],
  ['surf', 'v4'],     // cavity, rimPow, rimStr, ambAmt
  ['surf2', 'v4'],    // sheen, dither, hover saturation, hover rim
  ['cLight', 'v4'], ['cMid', 'v4'], ['cShadow', 'v4'], ['cTerm', 'v4'], ['cRim', 'v4'],
  ['cAmbTop', 'v4'], ['cAmbBot', 'v4'], ['cCharge', 'v4'],
  ['misc', 'v4'],     // x Alma inner light, y Alma rim grows, z saturation (level + hover), w others step back
  ['mote', 'v4'],     // size, alpha, -, spread
  ['pt', 'v4'],       // mode (1 breath, 4 flow, 5 inflow), look, clock, inflow strength
  ['cMote', 'v4'], ['cMote2', 'v4'],
  ['bg', 'v4'],       // glow amount, glow size, aspect
  ['cBgTop', 'v4'], ['cBgBot', 'v4'], ['cBgGlow', 'v4'],
  ['focus', 'v4'],    // ndc xy of the glow, radius
];

export function uniformLayout() {
  const off = {}; let o = 0; let wgsl = 'struct U {\n';
  for (const [n, t] of UNIFORMS) {
    off[n] = o;
    if (t === 'm4') { wgsl += `  ${n}: mat4x4f,\n`; o += 16; }
    else if (t === 'v4') { wgsl += `  ${n}: vec4f,\n`; o += 4; }
    else { const c = +t.split(':')[1]; wgsl += `  ${n}: array<vec4f, ${c}>,\n`; o += 4 * c; }
  }
  return { off, floats: o, wgsl: wgsl + '};\n' };
}

export function shaderCode(structWgsl) {
  return /* wgsl */`
${structWgsl}
@group(0) @binding(0) var<uniform> u: U;
const PI = 3.14159265;
${MATTE_WGSL}

fn lin2srgb(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}
fn hash12(p: vec2f) -> f32 {
  var p3 = fract(vec3f(p.x, p.y, p.x) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}
fn dither(px: vec2f) -> f32 {
  let t = fract(u.cam.w * 7.13) * 97.0;
  return hash12(px + t) + hash12(px * 1.37 + 17.0 + t) - 1.0;
}
fn hash11(n: f32) -> f32 { return fract(sin(n * 127.1 + 1.7) * 43758.5453); }
fn satur(c: vec3f, s: f32) -> vec3f { return clamp(mix(vec3f(dot(c, vec3f(0.2126, 0.7152, 0.0722))), c, s), vec3f(0.0), vec3f(1.0)); }

// the family "noise": six plane waves on fixed directions with ratios that never line up (same as Alma)
fn waves6(p: vec3f, f: f32, t: f32, s: f32) -> f32 {
  var w = sin(dot(p, vec3f( 0.802, 0.444, 0.400)) * f        + t        + s * 1.3);
  w    += sin(dot(p, vec3f(-0.320, 0.866, 0.384)) * f * 1.37 - t * 0.83 + s * 2.1);
  w    += sin(dot(p, vec3f( 0.269,-0.358, 0.894)) * f * 0.73 + t * 1.19 + s * 0.7);
  w    += sin(dot(p, vec3f(-0.707,-0.164, 0.688)) * f * 1.61 - t * 0.61 + s * 3.3);
  w    += sin(dot(p, vec3f( 0.577, 0.577,-0.577)) * f * 2.11 + t * 1.43 + s * 1.9);
  w    += sin(dot(p, vec3f(-0.110,-0.770,-0.628)) * f * 0.89 - t * 0.97 + s * 2.7);
  return w * 0.3333;
}

fn ripples(p: vec3f, V: vec3f, ur: vec3f, uu: vec3f) -> f32 {
  var s = 0.0;
  for (var i = 0u; i < 8u; i++) {
    let r = u.rip[i];
    if (r.y > 0.0) {
      let o = normalize(V + ur * r.z + uu * r.w);
      let a = acos(clamp(dot(p, o), -1.0, 1.0));
      let front = r.x * u.va.y;
      let x = (a - front) / max(u.va.z, 0.02);
      s += r.y * exp(-x * x) * cos(x * 2.2) * exp(-r.x * u.va.w) * (1.0 - smoothstep(2.3, PI, front));
    }
  }
  return s;
}

fn shapeAt(p: vec3f) -> vec2f {
  let t = u.head.w;
  let V = u.vdir.xyz;
  let cv = dot(p, V);
  let front = pow(max(cv, 0.0), 2.0);
  let env = u.audio.x;
  let q = p + u.shape2.x * sin(p.yzx * 2.1 + vec3f(t * 0.7, t * 0.53, t * 0.61));
  let base = waves6(q, u.shape.y, t, u.shape2.y) + u.shape.w * waves6(q * 2.3 + vec3f(1.7), u.shape.y, t * 1.6, u.shape2.y + 5.0);
  var d = base * u.shape.x * (1.0 + u.anim.y) * (1.0 + u.ch2.x * u.ch.x);
  // her own form: petals around her vertical axis, twisted, fading at the poles
  if (u.form.x > 0.5) {
    let th = atan2(p.z, p.x) + u.form.z * p.y + u.form2.x;
    d += u.form.y * sin(round(u.form.x) * th) * (1.0 - p.y * p.y) * (1.0 + 0.6 * u.ch.x);
  }
  // excitement (appear, hover, select): a fast fine tremor
  d += u.anim.y * 0.025 * waves6(p * 3.1, u.shape.y, t * 3.0, 9.0);
  // charge: a heartbeat that quickens, and a tremble just before
  let beat = pow(0.5 + 0.5 * sin(u.ch.z), 3.0);
  d += u.ch.y * beat * (0.55 + 0.45 * cv) * u.ch.x;
  d += u.ch.w * waves6(p * 4.3, u.shape.y, t * 7.0, 13.0);
  // ripples (select, charge release, Alma's syllables)
  let ur = normalize(cross(u.vup.xyz, V) + vec3f(1e-5, 0.0, 0.0));
  let uu = cross(V, ur);
  let rp = ripples(p, V, ur, uu);
  d += u.va.x * rp;
  // Alma only: she leans toward you, swells and shivers with her voice
  if (u.obj2.z > 0.5) {
    let a = acos(clamp(cv, -1.0, 1.0));
    d += u.va2.x * env * (0.2 + 0.8 * front) + u.va2.w * env;
    d += u.va2.y * u.audio.w * sin(a * u.va2.z - u.cam.w * 9.0) * (1.0 - smoothstep(0.2, 1.3, a));
  }
  return vec2f(d, rp);
}

fn place(p: vec3f, d: f32) -> vec3f {
  var q = p * (1.0 + d);
  let e = max(u.form.w, 0.3);
  q = vec3f(q.x * inverseSqrt(e), q.y * e, q.z * inverseSqrt(e));
  let s = u.stretch.xyz; let k = u.stretch.w;
  let al = dot(q, s);
  q = (q - s * al) * inverseSqrt(max(1.0 + k, 0.1)) + s * al * (1.0 + k);
  let back = max(-dot(p, u.lag.xyz), 0.0);
  q -= u.lag.xyz * back * back * u.lag.w;
  return q;
}

struct VOut {
  @builtin(position) pos: vec4f,
  @location(0) wpos: vec3f,
  @location(1) nrm: vec3f,
  @location(2) op: vec3f,
  @location(3) dv: vec2f,
};
@vertex fn vs_body(@location(0) inPos: vec3f) -> VOut {
  let p = normalize(inPos);
  var t1 = cross(p, vec3f(0.0, 1.0, 0.0));
  if (dot(t1, t1) < 1e-4) { t1 = cross(p, vec3f(1.0, 0.0, 0.0)); }
  t1 = normalize(t1);
  let t2 = cross(p, t1);
  let fa = shapeAt(p);
  let pb = normalize(p + t1 * 0.012);
  let pc = normalize(p + t2 * 0.012);
  let a = place(p, fa.x);
  let b = place(pb, shapeAt(pb).x);
  let c = place(pc, shapeAt(pc).x);
  var n = normalize(cross(b - a, c - a));
  if (dot(n, a) < 0.0) { n = -n; }
  var o: VOut;
  let w = u.obj.xyz + (u.model * vec4f(a * u.obj.w, 0.0)).xyz;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.wpos = w;
  o.nrm = normalize((u.model * vec4f(n, 0.0)).xyz);
  o.op = p;
  o.dv = fa;
  return o;
}

@fragment fn fs_body(i: VOut) -> @location(0) vec4f {
  // grain coordinates first (derivatives must be taken in uniform control flow)
  let gp = i.op * u.mat2.x;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let Nd = normalize(i.nrm);
  let Nsph = normalize((u.model * vec4f(i.op, 0.0)).xyz);
  let N = normalize(mix(Nd, Nsph, u.mat.y));
  let Vv = normalize(u.cam.xyz - i.wpos);
  let L = normalize(u.lightDir.xyz);
  let wrap = u.lightDir.w;
  let dif = matteDiffuse(N, L, Vv, u.mat.x, wrap);
  let env = u.audio.x;
  let front = pow(max(dot(i.op, u.vdir.xyz), 0.0), 2.0);
  let cSh = mix(u.cShadow.rgb, u.cMid.rgb, u.mat.z);
  var c = mix(cSh, u.cMid.rgb, smoothstep(0.0, u.ramp.x, dif));
  c = mix(c, u.cLight.rgb, smoothstep(u.ramp.x, 1.0, dif));
  let tx = (dif - u.ramp.y) / max(u.ramp.z, 0.01);
  c = mix(c, u.cTerm.rgb, exp(-tx * tx) * u.ramp.w);
  let dn = i.dv.x / max(u.shape.x * 1.6 + 0.02, 0.02);
  c = mix(c, cSh, clamp(-dn, 0.0, 1.0) * u.surf.x * 0.55);
  c = mix(c, u.cLight.rgb, clamp(dn, 0.0, 1.0) * u.surf.x * 0.2);
  c = mix(c, mix(u.cAmbBot.rgb, u.cAmbTop.rgb, N.y * 0.5 + 0.5), u.surf.w);
  let H = normalize(L + Vv);
  c = mix(c, u.cLight.rgb, pow(max(dot(N, H), 0.0), 6.0) * u.surf2.x);
  // fine grain fixed on her skin (chalk / unglazed porcelain)
  c *= 1.0 + u.mat.w * grain3(gp) * gfade;
  // hover and level: she intensifies what she already is (her hue gets richer; it never changes)
  c = satur(c, u.misc.z);
  // charge: her charge color breathes in with the heartbeat, more on the side that faces you
  let beat = pow(0.5 + 0.5 * sin(u.ch.z), 3.0);
  c = mix(c, u.cCharge.rgb, clamp(u.ch2.y * u.ch.x * (0.5 + 0.5 * beat) * (0.35 + 0.65 * front), 0.0, 1.0));
  // Alma: the voice lightens her from inside
  if (u.obj2.z > 0.5) {
    c = mix(c, u.cCharge.rgb, clamp(env * u.misc.x * (0.3 + 0.7 * front) + max(i.dv.y, 0.0) * u.misc.x * 0.9, 0.0, 1.0));
  }
  // rim: velvet (soft, paler, a little desaturated) or a plain rim color
  let r = pow(1.0 - clamp(dot(N, Vv), 0.0, 1.0), u.surf.y) * u.surf.z * (1.0 + u.surf2.w * u.ch2.w + u.misc.y * env + 0.9 * u.ch.x);
  let velvet = mix(vec3f(luma(c)), c, 0.6) * 1.12;
  c = mix(c, mix(u.cRim.rgb, velvet, u.mat2.y), clamp(r, 0.0, 1.0));
  c = mix(c, u.cLight.rgb, u.anim.w);
  // the others step back while you point at one: a little darker, never transparent
  c *= 1.0 - u.misc.w;
  return vec4f(lin2srgb(c) + dither(i.pos.xy) * u.surf2.y / 255.0, 1.0);
}

// ---- particles (analytic, no state) ----
struct MOut {
  @builtin(position) pos: vec4f,
  @location(0) uv: vec2f,
  @location(1) a: f32,
  @location(2) k: f32,
  @location(3) wpos: vec3f,
};
fn rotAxis(v: vec3f, ax: vec3f, a: f32) -> vec3f {
  let c = cos(a); let s = sin(a);
  return v * c + cross(ax, v) * s + ax * dot(ax, v) * (1.0 - c);
}
fn particle(fi: f32, ck: f32) -> vec4f {
  let h1 = hash11(fi + 0.13); let h2 = hash11(fi * 1.7 + 3.1); let h3 = hash11(fi * 2.3 + 7.7); let h4 = hash11(fi * 3.1 + 1.9);
  let dir = normalize(vec3f(h1 * 2.0 - 1.0, h2 * 2.0 - 1.0, h3 * 2.0 - 1.0) + vec3f(1e-4, 0.0, 0.0));
  let t = u.cam.w;
  let md = u32(u.pt.x + 0.5);
  var pos = dir;
  var s = 0.0;
  if (md == 4u) {
    // flow (Alma's): threads circling her
    let ax = normalize(vec3f(h3 * 2.0 - 1.0, h4 * 2.0 - 1.0, h1 * 2.0 - 1.0) + vec3f(0.0, 1e-3, 0.0));
    pos = rotAxis(dir, ax, ck * (0.3 + h3)) * (1.08 + u.mote.w * 0.5 * (0.5 + 0.5 * sin(ck * 0.4 * (0.5 + h4) + h1 * 6.28)));
    s = 0.6 + 0.4 * sin(t * (0.5 + h3) + h4 * 20.0);
  } else {
    // breath: motes leave her skin and fade
    let bd = rotAxis(dir, normalize(vec3f(0.3, 1.0, 0.2)), ck * (0.35 + h4));
    let ph = fract(ck * 0.35 * (0.6 + h4) + h1);
    pos = bd * (1.05 + u.mote.w * ph);
    s = sin(ph * PI) * 0.6;
  }
  // charge: particles flow INTO her, faster as she fills
  let inflow = u.pt.w;
  if (inflow > 0.001 && h4 < inflow) {
    let k = fract(ck * 0.9 * (0.5 + h2) + h1);
    pos = dir * (1.03 + (1.0 - k) * (1.2 + u.mote.w * 2.0));
    s = sin(k * PI) * 1.2;
  }
  s *= u.obj2.y;
  let mm = u32(u.anim2.y + 0.5);
  let pr = u.anim2.z;
  if (mm == 1u) {
    let far = 1.0 + 3.0 * (0.35 + h2);
    pos = normalize(pos) * mix(far, 1.0 + 0.05 * h1, smoothstep(0.0, 1.0, clamp(pr * 1.15 - h3 * 0.15, 0.0, 1.0)));
    s = 1.2 * u.anim2.w * smoothstep(0.0, 0.2, pr);
  } else if (mm == 2u) {
    pos = normalize(pos) * (1.0 + pr * 2.6 * (0.35 + h2) + 0.05 * h1);
    s = 1.2 * u.anim2.w * (1.0 - pr);
  }
  return vec4f(pos, s);
}
@vertex fn vs_mote(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> MOut {
  var c = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let q = c[vi];
  let fi = f32(ii);
  let h3 = hash11(fi * 2.3 + 7.7); let h4 = hash11(fi * 3.1 + 1.9);
  let A = particle(fi, u.pt.z);
  let wA = u.obj.xyz + (u.model * vec4f(A.xyz * u.obj2.x, 0.0)).xyz;
  var sz = u.mote.x * (0.6 + 0.8 * h3);
  if (u.anim2.y > 0.5) { sz *= 1.6; }
  var rad = sz;
  var a = u.mote.y * A.w;
  if (u32(u.pt.y + 0.5) == 1u) { rad = sz * clamp(A.w, 0.0, 1.3); a = 1.0; }
  let w = wA + (u.camR.xyz * q.x + u.camU.xyz * q.y) * rad;
  var o: MOut;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.uv = q; o.a = a; o.k = h4; o.wpos = w;
  return o;
}
@fragment fn fs_mote(i: MOut) -> @location(0) vec4f {
  var s = smoothstep(1.0, 0.0, length(i.uv));
  s = s * s;
  return vec4f(lin2srgb(mix(u.cMote.rgb, u.cMote2.rgb, i.k)), clamp(i.a * s, 0.0, 1.0));
}
@fragment fn fs_bead(i: MOut) -> @location(0) vec4f {
  let r2 = dot(i.uv, i.uv);
  let back = normalize(cross(u.camR.xyz, u.camU.xyz));
  let N = normalize(u.camR.xyz * i.uv.x + u.camU.xyz * i.uv.y + back * sqrt(max(1.0 - r2, 0.0)));
  let L = normalize(u.lightDir.xyz);
  let dif = clamp((dot(N, L) + u.lightDir.w) / (1.0 + u.lightDir.w), 0.0, 1.0);
  let col = mix(u.cMote2.rgb, u.cMote.rgb, smoothstep(0.0, 1.0, dif));
  return vec4f(lin2srgb(col), 1.0 - smoothstep(0.86, 1.0, sqrt(r2)));
}

// ---- the void ----
struct BOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_bg(@builtin(vertex_index) vi: u32) -> BOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: BOut;
  o.pos = vec4f(c[vi], 0.0, 1.0);
  o.ndc = c[vi];
  return o;
}
@fragment fn fs_bg(i: BOut) -> @location(0) vec4f {
  var c = mix(u.cBgBot.rgb, u.cBgTop.rgb, smoothstep(0.0, 1.0, i.ndc.y * 0.5 + 0.5));
  let dd = (i.ndc - u.focus.xy) * vec2f(u.bg.z, 1.0);
  let rad = max(u.focus.z * u.bg.y, 0.02);
  c = mix(c, u.cBgGlow.rgb, clamp(exp(-dot(dd, dd) / (rad * rad)) * u.bg.x, 0.0, 1.0));
  return vec4f(lin2srgb(c) + dither(i.pos.xy) / 255.0, 1.0);
}
`;
}
