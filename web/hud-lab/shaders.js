// shaders.js — HUD Lab WGSL. The body is UNLIT, as in the Obra (no directional light): the volume comes from the piece
// colors, the fine joints and the occlusion baked per vertex. Same formula as the Unreal material (see the LEEME).
// The charge lives in the ring around the right cradle: A a ribbon in a channel, B a ribbon at the foot of 5 stone
// segments (they rise a little when charged), C engraved lines drawn with light.
// The two souls use ALMA's shader (alma-lab: waves6 body + matte ramp, its own light direction, no scene lights).
import { MATTE_WGSL } from '../alma-lab/matte.js';

export const UNIFORMS = [
  ['viewProj', 'm4'],
  ['cam', 'v4'],      // eye (cm), time
  ['bend', 'v4'],     // R (cm, 0 = flat), B: charged segment height (cm), B: uncharged segment height (cm), -
  ['col', 'a4:11'],   // cara, marco, membrana, canto, espalda, lamina (a), junta, shade tint, aro, segmento, piso
  ['vol', 'v4'],      // aoStr, aoPow, hemiStr, faceStr
  ['key', 'v4'],      // keyStr
  ['jnt', 'v4'],      // joint half width (cm), joint strength, charge glow, EEG test line on/off
  ['chg', 'v4'],      // charge of stages 0..3
  ['chg2', 'v4'],     // charge of stage 4, light saturation, rest line strength, -
  ['eegCol', 'v4'],
  ['seg', 'v4'],      // B: color of the charged segments, foot ribbon strength, sink (cm), inside of a piece (0 dark .. 1 its color)
  ['sph', 'a4:2'],    // the two souls: center (cm, bent), radius (cm; 0 = hidden)
  ['aCol', 'a4:14'],  // Alma colors per soul: light, mid, shadow, term, rim, amb top, amb bottom
  ['aShape', 'v4'],   // amp, freq, detail, warp
  ['aTime', 'v4'],    // shape time, -, -, -
  ['aLight', 'v4'],   // dir (xyz), wrap
  ['aRamp', 'v4'],    // midPos, termPos, termWidth, termStr
  ['aSurf', 'v4'],    // cavity, rimPow, rimStr, ambAmt
  ['aMat', 'v4'],     // rough, normalSoft, shadowLift, grain
  ['aMat2', 'v4'],    // grainScale, velvet, sheen, -
  ['gq', 'a4:20'],    // ASSEMBLY, per group (halves, cups, rings, segments): rotation (quaternion)
  ['go', 'a4:20'],    // ... offset (cm), scale
  ['gp', 'a4:20'],    // ... pivot (cm)
  ['asmv', 'v4'],     // charge shown 0..1, soul scale 0..1, -, -
  ['lam', 'v4'],      // the sheet grows like the panel's window: disc radius, pill half length, corners 0..1, shown 0..1 (cm)
  ['bgTop', 'v4'], ['bgBot', 'v4'],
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
fn hash12(p: vec2f) -> f32 { var p3 = fract(vec3f(p.x, p.y, p.x) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
fn bendP(p: vec3f) -> vec3f {
  let R = u.bend.x;
  if (R < 1.0) { return p; }
  let th = p.x / R; let d = R - p.z;
  return vec3f(d * sin(th), p.y, R - d * cos(th));
}
const PASTEL = array<vec3f, 5>(vec3f(0.716, 0.807, 0.939), vec3f(0.905, 0.701, 0.701), vec3f(0.761, 0.701, 0.905), vec3f(0.930, 0.791, 0.672), vec3f(0.672, 0.880, 0.776));
const LIGHT = array<vec3f, 5>(vec3f(0.078, 0.258, 1.0), vec3f(1.0, 0.102, 0.102), vec3f(0.287, 0.095, 1.0), vec3f(1.0, 0.323, 0.047), vec3f(0.028, 0.693, 0.262));
fn charge(k: u32) -> f32 { if (k < 4u) { return u.chg[k] * u.asmv.x; } return u.chg2.x * u.asmv.x; }
fn qrot(q: vec4f, v: vec3f) -> vec3f { let t = 2.0 * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
fn pillDist(d: vec2f, rr: f32, hx: f32) -> f32 {
  let t1 = rr / max(abs(d.y), 1e-4);
  if (abs(t1 * d.x) <= hx) { return t1; }
  let e = vec2f(sign(d.x) * hx, 0.0); let de = dot(d, e);
  return de + sqrt(max(de * de - dot(e, e) + rr * rr, 0.0));
}

struct VOut {
  @builtin(position) pos: vec4f,
  @location(0) lp: vec3f,
  @location(1) n0: vec3f,
  @location(2) ao: f32,
  @location(3) @interpolate(flat) piece: u32,
  @location(4) jd: f32,
  @location(5) gu: f32,
  @location(6) lk: f32,
  @location(7) lm: f32,
};
@vertex fn vs_body(@location(0) p: vec3f, @location(1) n: vec3f, @location(2) a: vec4f, @location(3) b: vec2f, @location(4) grp: f32) -> VOut {
  var o: VOut;
  var q = p;
  let piece = u32(a.y + 0.5);
  // B: an uncharged segment sits back, a charged one comes forward (in Unreal: a WPO by stage, or one bone per segment)
  if (piece == 8u && a.w >= 0.0) {
    let k = min(u32(floor(a.w)), 4u);
    q.z += mix(u.bend.z, u.bend.y, smoothstep(0.0, 1.0, charge(k))) - u.seg.z;
  }
  if (piece == 9u) { q.z -= u.seg.z * b.y; }        // the floor under the segments sinks with them (its rims stay)
  // the sheet is born like the panel's window: a drop, a disc, a pill whose ends roll out, then the corners
  if (piece == 5u) {
    let v = q.xy; let L = length(v);
    if (L > 1e-4) {
      let d = v / L;
      let F = mix(pillDist(d, u.lam.x, u.lam.y), 1e4, u.lam.z);
      q = vec3f(d * min(L, F), q.z - (1.0 - u.lam.w) * 0.3);
    }
  }
  // the assembly: every group is rigid and arrives with its own scale, travel and turn (the family's way)
  let g = u32(grp + 0.5);
  let gq = u.gq[g]; let go = u.go[g]; let gpv = u.gp[g].xyz;
  q = gpv + qrot(gq, (q - gpv) * go.w) + go.xyz;
  var nn = qrot(gq, n);
  o.pos = u.viewProj * vec4f(bendP(q) * 0.01, 1.0);
  o.lp = p; o.n0 = nn; o.ao = a.x; o.piece = piece; o.jd = a.z; o.gu = a.w; o.lk = b.x; o.lm = b.y;
  return o;
}
fn shade(ao: f32, n: vec3f) -> vec3f {
  let o = mix(1.0, pow(clamp(ao, 0.0, 1.0), u.vol.y), u.vol.x);
  let hemi = mix(1.0 - u.vol.z, 1.0, 0.5 + 0.5 * n.y);
  let face = mix(1.0 - u.vol.w, 1.0, clamp(n.z, 0.0, 1.0));
  let key = mix(1.0 - u.key.x, 1.0, clamp(0.5 + 0.5 * dot(n, normalize(vec3f(-0.45, 0.6, 0.65))), 0.0, 1.0));
  return mix(u.col[7].rgb, vec3f(1.0), o * hemi * face * key);
}
@fragment fn fs_body(i: VOut, @builtin(front_facing) ff: bool) -> @location(0) vec4f {
  let n = normalize(i.n0);
  let aa = max(fwidth(i.jd), 0.002);               // (derivatives before any branch)
  let aaL = max(fwidth(i.lm), 0.0015);
  let slot = select(i.piece, i.piece + 1u, i.piece >= 6u);       // pieces 7 aro, 8 segmento, 9 piso → colors 8, 9, 10
  var base = u.col[min(slot, 10u)].rgb;
  // B: a charged segment takes the color of its stage on ALL its faces (tail → head), still shaded like a piece
  var segLit = 0.0;
  if (i.piece == 8u && i.gu >= 0.0) {
    let k = min(u32(floor(i.gu)), 4u);
    segLit = smoothstep(fract(i.gu) - 0.012, fract(i.gu) + 0.012, charge(k));
    base = mix(base, mix(PASTEL[k], LIGHT[k], u.chg2.y) * u.jnt.z, segLit * u.seg.x);
  }
  var c = base * shade(i.ao, n);
  if (i.piece == 4u) {                               // the back: calm (occlusion + top lighter only), it is seen edge-on
    let o = mix(1.0, pow(clamp(i.ao, 0.0, 1.0), u.vol.y), u.vol.x);
    c = base * mix(u.col[7].rgb, vec3f(1.0), o * mix(1.0 - u.vol.z * 0.6, 1.0, 0.5 + 0.5 * n.y));
  }
  let line = 1.0 - smoothstep(u.jnt.x - aa, u.jnt.x + aa, i.jd);
  c = mix(c, u.col[6].rgb, line * u.jnt.y);
  // the charge
  if (i.gu >= 0.0 && i.lk > 0.5) {
    let k = min(u32(floor(i.gu)), 4u);
    let adv = fract(i.gu);
    let lit = smoothstep(adv - 0.012, adv + 0.012, charge(k));
    let on = mix(PASTEL[k], LIGHT[k], u.chg2.y) * u.jnt.z;
    let rest = mix(c, u.col[6].rgb, u.chg2.z);
    var m = 0.0;
    if (i.lk < 1.5) { m = clamp(i.lm, 0.0, 1.0); }                       // A, B: a ribbon (mask)
    else { m = 1.0 - smoothstep(-aaL, aaL, i.lm); }                    // C: the line (distance to its edge)
    if (i.piece == 8u) { m *= u.seg.y; }                 // B: the foot ribbon is an accent
    c = mix(c, mix(rest, on, lit), m);
  }
  // the inside of a piece (seen only while it arrives): its own color, a little darker — never a black hole
  if (!ff) { c = mix(vec3f(0.030, 0.034, 0.048), base * mix(u.col[7].rgb, vec3f(1.0), 0.72), u.seg.w); }
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy + u.cam.w) - 0.5) / 255.0, 1.0);
}
@fragment fn fs_sheet(i: VOut) -> @location(0) vec4f {
  var c = u.col[5].rgb; var a = u.col[5].a;
  if (u.jnt.w > 0.5) {
    let x = i.lp.x; let t = u.cam.w;
    let y = 0.95 * sin(x * 1.25 + t * 0.9) + 0.45 * sin(x * 3.3 - t * 1.7) + 0.22 * sin(x * 8.1 + t * 2.3);
    let d = abs(i.lp.y - y);
    let aa = max(fwidth(i.lp.y), 0.002);
    let ln = (1.0 - smoothstep(0.045 - aa, 0.045 + aa, d)) * (1.0 - smoothstep(4.6, 5.2, abs(x)));
    c = mix(c, u.eegCol.rgb, ln); a = mix(a, 1.0, ln);
  }
  return vec4f(lin2srgb(c) * a, a);
}

// ---- the souls, with ALMA's shader (alma-lab shaders.js: waves6 body, matte ramp) ----
fn waves6(p: vec3f, f: f32, t: f32, s: f32) -> f32 {
  var w = sin(dot(p, vec3f( 0.802, 0.444, 0.400)) * f        + t        + s * 1.3);
  w    += sin(dot(p, vec3f(-0.320, 0.866, 0.384)) * f * 1.37 - t * 0.83 + s * 2.1);
  w    += sin(dot(p, vec3f( 0.269,-0.358, 0.894)) * f * 0.73 + t * 1.19 + s * 0.7);
  w    += sin(dot(p, vec3f(-0.707,-0.164, 0.688)) * f * 1.61 - t * 0.61 + s * 3.3);
  w    += sin(dot(p, vec3f( 0.577, 0.577,-0.577)) * f * 2.11 + t * 1.43 + s * 1.9);
  w    += sin(dot(p, vec3f(-0.110,-0.770,-0.628)) * f * 0.89 - t * 0.97 + s * 2.7);
  return w * 0.3333;
}
fn shapeAt(p: vec3f, seed: f32) -> f32 {
  let t = u.aTime.x;
  let q = p + u.aShape.w * sin(p.yzx * 2.1 + vec3f(t * 0.7, t * 0.53, t * 0.61));
  let base = waves6(q, u.aShape.y, t, seed) + u.aShape.z * waves6(q * 2.3 + vec3f(1.7), u.aShape.y, t * 1.6, seed + 5.0);
  return base * u.aShape.x;
}
struct AOut { @builtin(position) pos: vec4f, @location(0) wpos: vec3f, @location(1) nrm: vec3f, @location(2) op: vec3f, @location(3) d: f32, @location(4) @interpolate(flat) k: u32 };
@vertex fn vs_alma(@location(0) inPos: vec3f, @builtin(instance_index) ii: u32) -> AOut {
  let p = normalize(inPos);
  let seed = f32(ii) * 3.7;
  var t1 = cross(p, vec3f(0.0, 1.0, 0.0));
  if (dot(t1, t1) < 1e-4) { t1 = cross(p, vec3f(1.0, 0.0, 0.0)); }
  t1 = normalize(t1);
  let t2 = cross(p, t1);
  let e = 0.012;
  let d = shapeAt(p, seed);
  let pb = normalize(p + t1 * e); let pc = normalize(p + t2 * e);
  let a = p * (1.0 + d); let b = pb * (1.0 + shapeAt(pb, seed)); let c = pc * (1.0 + shapeAt(pc, seed));
  var n = normalize(cross(b - a, c - a));
  if (dot(n, a) < 0.0) { n = -n; }
  let s = u.sph[ii];
  let w = (s.xyz + a * s.w * u.asmv.y) * 0.01;
  var o: AOut;
  o.pos = u.viewProj * vec4f(w, 1.0); o.wpos = w; o.nrm = n; o.op = p; o.d = d; o.k = ii;
  return o;
}
@fragment fn fs_alma(i: AOut) -> @location(0) vec4f {
  let b = i.k * 7u;
  let cLight = u.aCol[b].rgb; let cMid = u.aCol[b + 1u].rgb; let cShadow = u.aCol[b + 2u].rgb;
  let cTerm = u.aCol[b + 3u].rgb; let cRim = u.aCol[b + 4u].rgb; let cAmbTop = u.aCol[b + 5u].rgb; let cAmbBot = u.aCol[b + 6u].rgb;
  let gp = i.op * u.aMat2.x;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let N = normalize(mix(normalize(i.nrm), i.op, u.aMat.y));
  let V = normalize(u.cam.xyz * 0.01 - i.wpos);
  let L = normalize(u.aLight.xyz);
  let dif = matteDiffuse(N, L, V, u.aMat.x, u.aLight.w);
  let cSh = mix(cShadow, cMid, u.aMat.z);
  var c = mix(cSh, cMid, smoothstep(0.0, u.aRamp.x, dif));
  c = mix(c, cLight, smoothstep(u.aRamp.x, 1.0, dif));
  let tx = (dif - u.aRamp.y) / max(u.aRamp.z, 0.01);
  c = mix(c, cTerm, exp(-tx * tx) * u.aRamp.w);
  let dn = i.d / max(u.aShape.x * 1.6 + 0.02, 0.02);
  c = mix(c, cSh, clamp(-dn, 0.0, 1.0) * u.aSurf.x * 0.55);
  c = mix(c, cLight, clamp(dn, 0.0, 1.0) * u.aSurf.x * 0.2);
  c = mix(c, mix(cAmbBot, cAmbTop, N.y * 0.5 + 0.5), u.aSurf.w);
  let H = normalize(L + V);
  c = mix(c, cLight, pow(max(dot(N, H), 0.0), 6.0) * u.aMat2.z);
  c *= 1.0 + u.aMat.w * grain3(gp) * gfade;
  let r = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), u.aSurf.y) * u.aSurf.z;
  let velvet = mix(vec3f(luma(c)), c, 0.6) * 1.12;
  c = mix(c, mix(cRim, velvet, u.aMat2.y), clamp(r, 0.0, 1.0));
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy + u.cam.w) - 0.5) / 255.0, 1.0);
}
struct BOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_bg(@builtin(vertex_index) vi: u32) -> BOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: BOut; o.pos = vec4f(c[vi], 0.0, 1.0); o.ndc = c[vi]; return o;
}
@fragment fn fs_bg(i: BOut) -> @location(0) vec4f {
  let t = clamp(i.ndc.y * 0.5 + 0.5, 0.0, 1.0);
  return vec4f(lin2srgb(mix(u.bgBot.rgb, u.bgTop.rgb, t)), 1.0);
}
`;
}
