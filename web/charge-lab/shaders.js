// shaders.js — Charge Lab WGSL.
// The body (HUD and loose container) is the hud-lab material untouched (unlit, no lights, the approved formula), with
// a MODEL matrix so each object can be placed in the world. The proto soul uses ALMA's shader (hud-lab / alma-lab)
// plus what this lab designs: a white palette by default, the stage palette that floods in from the stage's own segment
// of the ring, and the reaction to the charge sound (shape, speed, swell and light).
import { MATTE_WGSL } from '../alma-lab/matte.js';

export const UNIFORMS = [
  ['viewProj', 'm4'],
  ['model', 'm4'],    // object → world (m); body positions are cm × 0.01 before it
  ['cam', 'v4'],      // eye (m), time
  ['bend', 'v4'],     // R (cm, 0 = flat), B: charged segment height (cm), B: uncharged height (cm), -
  ['col', 'a4:11'],   // cara, marco, membrana, canto, espalda, lamina (a), junta, shade tint, aro, segmento, piso
  ['vol', 'v4'], ['key', 'v4'], ['jnt', 'v4'], ['chg', 'v4'], ['chg2', 'v4'], ['eegCol', 'v4'], ['seg', 'v4'],
  ['gq', 'a4:20'], ['go', 'a4:20'], ['gp', 'a4:20'], ['asmv', 'v4'], ['lam', 'v4'],
  ['bgTop', 'v4'], ['bgBot', 'v4'],
  // ---- the souls (instance 0 = the proto soul, 1 = the stage soul on the left)
  ['sph', 'a4:2'],    // center (world m), radius (m)
  ['sq', 'a4:2'],     // rotation (quaternion): the soul turns with its container
  ['sShape', 'a4:2'], // amp, freq, detail, warp
  ['sTime', 'a4:2'],  // shape time, swell (scale), glow 0..1, -
  ['sCol', 'a4:2'],   // from (-1 white, 0..4 stage, 5 fixed palette), to (stage), fill 0..1, vivid 0..1
  ['sFlood', 'a4:2'], // direction the colour comes from (soul's own space, xyz), soft edge
  ['wPal', 'a4:7'],   // the white palette: light, mid, shadow, term, rim, amb top, amb bottom
  ['fPal', 'a4:7'],   // the fixed palette of the stage soul (warm)
  ['stP', 'a4:5'], ['stD', 'a4:5'],   // stage colours: soft, deep
  ['stDir', 'a4:5'],  // the five segment directions (soul's own space)
  ['sMix', 'v4'],     // rest strength, all at once (0/1), the five colours (final, 0/1), -
  // ---- the voice reaction of ALMA (alma-lab, proposal A · Membrane, TestAlma), driven by the charge sound
  ['rip', 'a4:8'],    // 8 rings ("syllables"): age, strength (× react), origin offset (2 tangent coords)
  ['va', 'v4'],       // rippleAmp, rippleSpeed, rippleWidth, rippleDecay
  ['va2', 'v4'],      // frontBulge, shiver, shiverFreq, bodySwell
  ['sVoice', 'v4'],   // env (× react), highs (× react), how much the soul reacts (0..1: only while the sound plays), voiceTint
  ['sV2', 'v4'],      // voiceRim, reacts all over (1: the recap), reaction where the colour has not come yet, its light all over (1: the five stages)
  ['sView', 'a4:2'],  // toward the viewer's eyes, in the soul's own space
  ['sUp', 'a4:2'],    // up, in the soul's own space
  // ---- the halo when the container appears / disappears (2 at most: in the HUD and in front)
  ['camR', 'v4'], ['camU', 'v4'],
  ['halo', 'a4:2'],   // centre (world m), container radius (m)
  ['halo2', 'a4:2'],  // ring radius (× R), ring strength, core strength, ring width (× R)
  ['haloC', 'a4:2'],  // colour, -
  ['aLight', 'v4'], ['aRamp', 'v4'], ['aSurf', 'v4'], ['aMat', 'v4'], ['aMat2', 'v4'],
  // ---- the background: a plain gradient in a stage's colour, that grades from one colour to the next
  ['invVP', 'm4'],    // view-projection inverse (rotation only: the background is at infinity)
  ['bgA', 'v4'], ['bgAD', 'v4'],   // from: soft, deep (bgA.w: 0 a stage, 1 the white of the Hall, 2 black)
  ['bgB', 'v4'], ['bgBD', 'v4'],   // to
  ['bgMix', 'v4'],    // from → to 0..1, brightness, time, -
  // ---- the end: the soul and its container burst into particles
  ['pA', 'v4'],       // centre (world m), time since the burst (s)
  ['pB', 'v4'],       // soul radius (m), container radius (m), how long they take to dissolve (s), the particles leave over (s)
  ['pC', 'v4'],       // how far they burst (m), drift afterwards (m/s), swirl, size (m)
  ['pD', 'v4'],       // life (s), share from the container, brightness, the five colours (1)
  ['pAxX', 'v4'], ['pAxY', 'v4'],  // the container's plane (world)
  ['pCol', 'a4:12'],  // the five stage colours: soft (0-4), deep (5-9); the soul's last colour: soft, deep (10, 11)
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

// =============================================================== the body (hud-lab material, unchanged)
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
  if (piece == 8u && a.w >= 0.0) {
    let k = min(u32(floor(a.w)), 4u);
    q.z += mix(u.bend.z, u.bend.y, smoothstep(0.0, 1.0, charge(k))) - u.seg.z;
  }
  if (piece == 9u) { q.z -= u.seg.z * b.y; }
  if (piece == 5u) {
    let v = q.xy; let L = length(v);
    if (L > 1e-4) {
      let d = v / L;
      let F = mix(pillDist(d, u.lam.x, u.lam.y), 1e4, u.lam.z);
      q = vec3f(d * min(L, F), q.z - (1.0 - u.lam.w) * 0.3);
    }
  }
  let g = u32(grp + 0.5);
  let gq = u.gq[g]; let go = u.go[g]; let gpv = u.gp[g].xyz;
  q = gpv + qrot(gq, (q - gpv) * go.w) + go.xyz;
  let nn = qrot(gq, n);
  o.pos = u.viewProj * (u.model * vec4f(bendP(q) * 0.01, 1.0));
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
  let aa = max(fwidth(i.jd), 0.002);
  let aaL = max(fwidth(i.lm), 0.0015);
  let slot = select(i.piece, i.piece + 1u, i.piece >= 6u);
  var base = u.col[min(slot, 10u)].rgb;
  var segLit = 0.0;
  if (i.piece == 8u && i.gu >= 0.0) {
    let k = min(u32(floor(i.gu)), 4u);
    segLit = smoothstep(fract(i.gu) - 0.012, fract(i.gu) + 0.012, charge(k));
    base = mix(base, mix(PASTEL[k], LIGHT[k], u.chg2.y) * u.jnt.z, segLit * u.seg.x);
  }
  var c = base * shade(i.ao, n);
  if (i.piece == 4u) {
    let o = mix(1.0, pow(clamp(i.ao, 0.0, 1.0), u.vol.y), u.vol.x);
    c = base * mix(u.col[7].rgb, vec3f(1.0), o * mix(1.0 - u.vol.z * 0.6, 1.0, 0.5 + 0.5 * n.y));
  }
  let line = 1.0 - smoothstep(u.jnt.x - aa, u.jnt.x + aa, i.jd);
  c = mix(c, u.col[6].rgb, line * u.jnt.y);
  if (i.gu >= 0.0 && i.lk > 0.5) {
    let k = min(u32(floor(i.gu)), 4u);
    let adv = fract(i.gu);
    let lit = smoothstep(adv - 0.012, adv + 0.012, charge(k));
    let on = mix(PASTEL[k], LIGHT[k], u.chg2.y) * u.jnt.z;
    let rest = mix(c, u.col[6].rgb, u.chg2.z);
    var m = 0.0;
    if (i.lk < 1.5) { m = clamp(i.lm, 0.0, 1.0); }
    else { m = 1.0 - smoothstep(-aaL, aaL, i.lm); }
    if (i.piece == 8u) { m *= u.seg.y; }
    c = mix(c, mix(rest, on, lit), m);
  }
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

// =============================================================== the souls (ALMA's shader + the charge)
fn waves6(p: vec3f, f: f32, t: f32, s: f32) -> f32 {
  var w = sin(dot(p, vec3f( 0.802, 0.444, 0.400)) * f        + t        + s * 1.3);
  w    += sin(dot(p, vec3f(-0.320, 0.866, 0.384)) * f * 1.37 - t * 0.83 + s * 2.1);
  w    += sin(dot(p, vec3f( 0.269,-0.358, 0.894)) * f * 0.73 + t * 1.19 + s * 0.7);
  w    += sin(dot(p, vec3f(-0.707,-0.164, 0.688)) * f * 1.61 - t * 0.61 + s * 3.3);
  w    += sin(dot(p, vec3f( 0.577, 0.577,-0.577)) * f * 2.11 + t * 1.43 + s * 1.9);
  w    += sin(dot(p, vec3f(-0.110,-0.770,-0.628)) * f * 0.89 - t * 0.97 + s * 2.7);
  return w * 0.3333;
}
fn shapeAt(p: vec3f, k: u32) -> f32 {
  let t = u.sTime[k].x; let sh = u.sShape[k];
  let seed = f32(k) * 3.7;
  let q = p + sh.w * sin(p.yzx * 2.1 + vec3f(t * 0.7, t * 0.53, t * 0.61));
  let base = waves6(q, sh.y, t, seed) + sh.z * waves6(q * 2.3 + vec3f(1.7), sh.y, t * 1.6, seed + 5.0);
  return base * sh.x;
}
// where the stage colour has already arrived (0..1): from its segment, with a soft living edge — or all at once
fn floodMask(p: vec3f, k: u32) -> f32 {
  let fill = u.sCol[k].z;
  if (u.sMix.y > 0.5 || k != 0u) { return fill; }
  let fl = u.sFlood[k];
  let wob = 0.22 * waves6(p * 1.6, 1.7, u.sTime[k].x * 0.6, 7.0);
  let x = dot(p, normalize(fl.xyz)) + wob;               // 1 at the segment, -1 opposite
  let th = mix(1.0 + fl.w + 0.25, -1.0 - fl.w - 0.25, fill);
  return smoothstep(th - fl.w, th + fl.w, x);
}
// ALMA's voice (alma-lab shaders.js, mode 1 · Membrane): each "syllable" of the sound is a ring that travels over the
// skin from the point that faces you; the envelope swells it toward you and all over; the highs make it shiver.
fn voiceAt(p: vec3f, k: u32) -> vec2f {
  if (k != 0u || u.sVoice.z <= 0.0) { return vec2f(0.0); }
  let V = normalize(u.sView[k].xyz);
  let ur = normalize(cross(u.sUp[k].xyz, V) + vec3f(1e-5, 0.0, 0.0));
  let uu = cross(V, ur);
  let cv = dot(p, V);
  let front = pow(max(cv, 0.0), 2.0);
  let env = u.sVoice.x;
  var rp = 0.0;
  for (var i = 0u; i < 8u; i++) {
    let r = u.rip[i];
    if (r.y > 0.0) {
      let o = normalize(V + ur * r.z + uu * r.w);
      let a0 = acos(clamp(dot(p, o), -1.0, 1.0));
      let a = sqrt(a0 * a0 + 0.0064);                    // rounded at its origin (acos has a cusp there: a little spike)
      let fr = r.x * u.va.y;
      let x = (a - fr) / max(u.va.z, 0.02);
      rp += r.y * exp(-x * x) * cos(x * 2.2) * exp(-r.x * u.va.w) * (1.0 - smoothstep(2.3, PI, fr));
    }
  }
  var d = u.va.x * rp + u.va2.x * env * (0.2 + 0.8 * front) + u.va2.w * env;
  let ac = acos(clamp(cv, -1.0, 1.0));
  let a = sqrt(ac * ac + 0.0064);
  d += u.va2.y * u.sVoice.y * sin(a * u.va2.z - u.cam.w * 9.0) * (1.0 - smoothstep(0.2, 1.3, a));
  // the side that faces you is free; the back rests in the cradle's cup: it barely moves (never goes through it)
  let free = smoothstep(-0.2, 0.5, cv);                 // (fully at the silhouette it would push into the cradle's rim)
  let g = u.sVoice.z * select(mix(u.sV2.z, 1.0, floodMask(p, k)), 1.0, u.sV2.y > 0.5) * free;   // all of it at once; fuller where the colour has come (the recap: all)
  return vec2f(d * g, rp * g);
}
fn dispAt(p: vec3f, k: u32) -> f32 { return shapeAt(p, k) + voiceAt(p, k).x; }
struct AOut { @builtin(position) pos: vec4f, @location(0) wpos: vec3f, @location(1) nrm: vec3f, @location(2) op: vec3f, @location(3) d: f32, @location(4) @interpolate(flat) k: u32, @location(5) vs: f32 };
@vertex fn vs_alma(@location(0) inPos: vec3f, @builtin(instance_index) ii: u32) -> AOut {
  let p = normalize(inPos);
  var t1 = cross(p, vec3f(0.0, 1.0, 0.0));
  if (dot(t1, t1) < 1e-4) { t1 = cross(p, vec3f(1.0, 0.0, 0.0)); }
  t1 = normalize(t1);
  let t2 = cross(p, t1);
  let e = 0.012;
  let vo = voiceAt(p, ii);
  let d = shapeAt(p, ii) + vo.x;
  let pb = normalize(p + t1 * e); let pc = normalize(p + t2 * e);
  let a = p * (1.0 + d); let b = pb * (1.0 + dispAt(pb, ii)); let c = pc * (1.0 + dispAt(pc, ii));
  var n = normalize(cross(b - a, c - a));
  if (dot(n, a) < 0.0) { n = -n; }
  let s = u.sph[ii]; let q = u.sq[ii];
  let w = s.xyz + qrot(q, a * s.w * u.sTime[ii].y);
  var o: AOut;
  o.pos = u.viewProj * vec4f(w, 1.0); o.wpos = w; o.nrm = qrot(q, n); o.op = p; o.d = d; o.k = ii; o.vs = vo.y;
  return o;
}
// the 7 colours of Alma's ramp, for a stage (soft P, deep D): what it keeps (rest) ↔ while it charges (vivid)
struct Pal { L: vec3f, M: vec3f, S: vec3f, T: vec3f, R: vec3f, AT: vec3f, AB: vec3f };
fn whitePal() -> Pal { return Pal(u.wPal[0].rgb, u.wPal[1].rgb, u.wPal[2].rgb, u.wPal[3].rgb, u.wPal[4].rgb, u.wPal[5].rgb, u.wPal[6].rgb); }
fn fixedPal() -> Pal { return Pal(u.fPal[0].rgb, u.fPal[1].rgb, u.fPal[2].rgb, u.fPal[3].rgb, u.fPal[4].rgb, u.fPal[5].rgb, u.fPal[6].rgb); }
fn mixPal(a: Pal, b: Pal, t: f32) -> Pal {
  return Pal(mix(a.L, b.L, t), mix(a.M, b.M, t), mix(a.S, b.S, t), mix(a.T, b.T, t), mix(a.R, b.R, t), mix(a.AT, b.AT, t), mix(a.AB, b.AB, t));
}
fn stagePalPD(P: vec3f, D: vec3f, vivid: f32) -> Pal {
  let W = whitePal(); let one = vec3f(1.0); let r = u.sMix.x;
  // the stage's soft colour is very pale (it is the segment's pastel): the body takes a step toward its deep colour
  let rest = Pal(mix(W.L, mix(P, one, 0.2), r), mix(W.M, mix(P, D, 0.2), r), mix(W.S, mix(P, D, 0.55) * 0.5, r),
                 mix(W.T, mix(P, D, 0.4), r), mix(W.R, mix(P, one, 0.3), r), mix(W.AT, mix(P, one, 0.3), r), mix(W.AB, mix(P, D, 0.6) * 0.35, r));
  let viv = Pal(mix(P, one, 0.12), mix(P, D, 0.45), mix(P, D, 0.85) * 0.42, D, mix(P, one, 0.2), mix(P, D, 0.15), D * 0.26);
  return mixPal(rest, viv, vivid);
}
fn stagePal(k: u32, vivid: f32) -> Pal { return stagePalPD(u.stP[k].rgb, u.stD[k].rgb, vivid); }
fn palOf(idx: f32, vivid: f32) -> Pal {
  if (idx < -0.5) { return whitePal(); }
  if (idx > 4.5) { return fixedPal(); }
  return stagePal(u32(idx + 0.5), vivid);
}
@fragment fn fs_alma(i: AOut) -> @location(0) vec4f {
  let sc = u.sCol[i.k]; let fl = u.sFlood[i.k];
  // the colour that is there, the colour that comes in, and where it has arrived
  let A = palOf(sc.x, select(0.0, u.sMix.w, i.k == 0u));    // the colour that is leaving keeps its own brightness (the five stages)
  var B = palOf(sc.y, sc.w);
  if (u.sMix.z > 0.5 && i.k == 0u) {                 // the final: each part of the body takes the stage of its segment
    var wsum = 0.0; var P5 = vec3f(0.0); var D5 = vec3f(0.0);
    for (var j = 0u; j < 5u; j++) { let w = exp(4.0 * dot(i.op, u.stDir[j].xyz)); wsum += w; P5 += u.stP[j].rgb * w; D5 += u.stD[j].rgb * w; }
    B = stagePalPD(P5 / wsum, D5 / wsum, sc.w);
  }
  let m = floodMask(i.op, i.k);
  let Pm = mixPal(A, B, m);
  let N = normalize(mix(normalize(i.nrm), qrot(u.sq[i.k], i.op), u.aMat.y));
  let V = normalize(u.cam.xyz - i.wpos);
  let L = normalize(u.aLight.xyz);
  let gp = i.op * u.aMat2.x;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let dif = matteDiffuse(N, L, V, u.aMat.x, u.aLight.w);
  let cSh = mix(Pm.S, Pm.M, u.aMat.z);
  var c = mix(cSh, Pm.M, smoothstep(0.0, u.aRamp.x, dif));
  c = mix(c, Pm.L, smoothstep(u.aRamp.x, 1.0, dif));
  let tx = (dif - u.aRamp.y) / max(u.aRamp.z, 0.01);
  c = mix(c, Pm.T, exp(-tx * tx) * u.aRamp.w);
  let dn = i.d / max(u.sShape[i.k].x * 1.6 + 0.02, 0.02);
  c = mix(c, cSh, clamp(-dn, 0.0, 1.0) * u.aSurf.x * 0.55);
  c = mix(c, Pm.L, clamp(dn, 0.0, 1.0) * u.aSurf.x * 0.2);
  c = mix(c, mix(Pm.AB, Pm.AT, N.y * 0.5 + 0.5), u.aSurf.w);
  let H = normalize(L + V);
  c = mix(c, Pm.L, pow(max(dot(N, H), 0.0), 6.0) * u.aMat2.z);
  c *= 1.0 + u.aMat.w * grain3(gp) * gfade;
  // the voice (Alma): it lights her from inside, more on the side that faces you, and along each ring
  var gv = 0.0;
  if (i.k == 0u) {
    let gl = u.sV2.w > 0.5;                          // the five stages: the light stays all over, in the colour it has now
    let gate = u.sVoice.z * select(m, 1.0, gl);
    let front = pow(max(dot(i.op, normalize(u.sView[0].xyz)), 0.0), 2.0);
    gv = (u.sVoice.x * u.sVoice.w * (0.3 + 0.7 * front) + max(i.vs, 0.0) * u.sVoice.w * 0.9) * gate;
    // toward the stage's own colour (its mid tone, a little lighter): toward its light tone it washed to white
    c = mix(c, select(mix(B.M, B.L, 0.35), mix(Pm.M, Pm.L, 0.35), gl) * 1.08, clamp(gv, 0.0, 0.85));
  }
  let r = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), u.aSurf.y) * u.aSurf.z * (1.0 + u.sV2.x * u.sVoice.x * u.sVoice.z * select(m, 1.0, u.sV2.w > 0.5) * select(0.0, 1.0, i.k == 0u));
  let velvet = mix(vec3f(luma(c)), c, 0.6) * 1.12;
  c = mix(c, mix(Pm.R, velvet, u.aMat2.y), clamp(r, 0.0, 1.0));
  // the notice before it leaves: a hint of light
  let g = u.sTime[i.k].z * m;
  c = mix(c, B.L * 1.08, clamp(g * 0.55, 0.0, 0.8)) * (1.0 + 0.18 * g);
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy + u.cam.w) - 0.5) / 255.0, 1.0);
}
// =============================================================== the halo (light in the air) when it appears / goes
// A fine ring of light that closes onto the container and ends in a soft spark when it goes; when it is born, a glow in
// the centre and the ring opening outward. It brightens what is behind it toward its colour (never a black edge).
struct HOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) @interpolate(flat) k: u32 };
@vertex fn vs_halo(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> HOut {
  var c = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let h = u.halo[ii]; let h2 = u.halo2[ii];
  let ext = max(h2.x + h2.w * 3.0, 1.6);                // in units of R
  // in front of everything of its container: the HUD's face, and the soul even when it swells toward you (at 0,9 R the
  // swollen soul went through the halo's plane: a hard-edged patch)
  let toEye = normalize(u.cam.xyz - h.xyz) * h.w * 1.4;
  let w = h.xyz + toEye + (u.camR.xyz * c[vi].x + u.camU.xyz * c[vi].y) * ext * h.w;
  var o: HOut; o.pos = u.viewProj * vec4f(w, 1.0); o.uv = c[vi] * ext; o.k = ii;
  if (h.w <= 0.0) { o.pos = vec4f(2.0, 2.0, 2.0, 1.0); }
  return o;
}
@fragment fn fs_halo(i: HOut) -> @location(0) vec4f {
  let h2 = u.halo2[i.k];
  let d = length(i.uv);
  let ext = max(h2.x + h2.w * 3.0, 1.6);
  let x = (d - h2.x) / max(h2.w, 0.01);
  let ring = exp(-x * x) * h2.y * 0.5;
  let core = exp(-d * d / 0.3) * h2.z * 0.45;
  let bloom = exp(-d * d / 1.4) * h2.z * 0.12;         // the air around it, very soft
  let I = clamp(ring + core + bloom, 0.0, 1.0) * (1.0 - smoothstep(ext * 0.7, ext, d));   // nothing at the quad's edge
  let col = u.haloC[i.k].rgb;
  return vec4f(lin2srgb(col) * I * 0.75, I * 0.22);
}

// =============================================================== the background
// (Beltrán 24-11: no stand-in world, no veil) a plain gradient in the stage's colour: the soft colour around your
// eyes, deeper and darker above and below. Between stages it grades from one colour to the next; at the end, to black.
struct BOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_bg(@builtin(vertex_index) vi: u32) -> BOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: BOut; o.pos = vec4f(c[vi], 0.0, 1.0); o.ndc = c[vi]; return o;
}
fn bgOf(d: vec3f, P: vec3f, D: vec3f, w: f32) -> vec3f {
  let el = asin(clamp(d.y, -1.0, 1.0));
  if (w > 1.5) { return vec3f(0.0); }                                           // black
  if (w > 0.5) {                                                                 // the Hall: white, lit from the oculus
    return mix(vec3f(0.70, 0.73, 0.78), vec3f(0.95, 0.955, 0.965), smoothstep(-0.55, 0.3, el)) * mix(1.0, 1.03, smoothstep(0.2, 1.0, el));
  }
  let b = u.bgMix.y; let one = vec3f(1.0);
  let mid = mix(P, one, 0.15) * mix(0.55, 1.0, b);
  let top = mix(P, D, 0.30) * mix(0.28, 0.70, b);
  let bot = mix(P, D, 0.22) * mix(0.32, 0.74, b);
  var c = mix(mid, top, smoothstep(0.0, 1.3, el));
  c = mix(c, bot, smoothstep(0.0, 1.3, -el));
  return c;
}
@fragment fn fs_bg(i: BOut) -> @location(0) vec4f {
  let wp = u.invVP * vec4f(i.ndc, 1.0, 1.0);
  let d = normalize(wp.xyz / wp.w);
  let c = mix(bgOf(d, u.bgA.rgb, u.bgAD.rgb, u.bgA.w), bgOf(d, u.bgB.rgb, u.bgBD.rgb, u.bgB.w), clamp(u.bgMix.x, 0.0, 1.0));
  // a little dither: large soft gradients band on 8 bits
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy + u.cam.w * 7.0) - 0.5) / 255.0, 1.0);
}

// =============================================================== the end: the soul and its container dissolve into particles
// Organic, like ink in water or seeds in the wind: most particles travel in STRANDS. Each strand leaves the body along
// a curving path and its particles follow one another along it, so the cloud is made of curling wisps that widen and
// dissolve as they drift away; a fine dust fills the space between them. A pure function of the time since the burst
// (scrubbable). Strands carry the soul's last colour, some the colours of the five charges; the container's are pale.
struct POut { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) col: vec3f, @location(2) a: f32 };
fn hh(n: f32) -> f32 { return fract(sin(n * 12.9898 + 4.1414) * 43758.5453); }
fn rotA(v: vec3f, a: vec3f, t: f32) -> vec3f { let c = cos(t); let s = sin(t); return v * c + cross(a, v) * s + a * dot(a, v) * (1.0 - c); }
fn sphDir(z0: f32, p0: f32, ex: vec3f, ey: vec3f, ez: vec3f) -> vec3f {
  let z = z0 * 2.0 - 1.0; let ph = p0 * 6.2831853; let s = sqrt(max(0.0, 1.0 - z * z));
  return s * cos(ph) * ex + s * sin(ph) * ey + z * ez;
}
const NSTR = 44u;
@vertex fn vs_part(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> POut {
  var q = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  var o: POut; o.pos = vec4f(2.0, 2.0, 2.0, 1.0); o.uv = q[vi]; o.col = vec3f(0.0); o.a = 0.0;
  let j = f32(ii % NSTR);                                 // its strand
  let m = f32(ii / NSTR);                                 // its place along the strand
  let n = f32(ii) * 1.618;
  let r0 = hh(n + 0.17); let r1 = hh(n + 31.7); let r2 = hh(n + 57.3); let r3 = hh(n + 91.1);
  let r4 = hh(n + 123.9); let r5 = hh(n + 171.3); let r6 = hh(n + 203.7); let r7 = hh(n + 241.1);
  let s0 = hh(j * 7.31 + 1.1); let s1 = hh(j * 7.31 + 2.3); let s2 = hh(j * 7.31 + 3.7); let s3 = hh(j * 7.31 + 4.9);
  let s4 = hh(j * 7.31 + 6.1); let s5 = hh(j * 7.31 + 7.7); let s6 = hh(j * 7.31 + 8.3); let s7 = hh(j * 7.31 + 9.9);
  let C = u.pA.xyz; let tau = u.pA.w;
  let ex = u.pAxX.xyz; let ey = u.pAxY.xyz; let ez = normalize(cross(ex, ey));
  let dust = r0 < 0.22;
  let fromCont = select(s0, r2, dust) < u.pD.y;
  // when it leaves the body: the dust in the plop; each strand at its own moment in the next 0,45 s (they unfurl one
  // after another from where the body was, not all at once)
  let tr = select(s3 * 0.45, r1 * u.pB.w, dust);
  let life = u.pD.x * mix(0.6, 1.2, select(s6 * 0.6 + r1 * 0.4, r1, dust));
  let age = tau - tr;
  if (age <= 0.0 || age >= life) { return o; }
  let k = 1.0 - smoothstep(0.0, 1.0, clamp(tr / max(u.pB.z, 0.01), 0.0, 1.0));   // the body's size when it leaves
  // its direction: the strand's (from the soul's skin, or around the container's ring), or its own for the dust
  var dir: vec3f;
  if (fromCont) {
    let an = select(s1, r3, dust) * 6.2831853;
    dir = normalize(ex * cos(an) + ey * sin(an) + ez * (select(s2, r4, dust) - 0.5) * 0.5);
  } else { dir = select(sphDir(s1, s2, ex, ey, ez), sphDir(r3, r4, ex, ey, ez), dust); }
  let R = select(u.pB.x, u.pB.y, fromCont);
  let p0 = C + dir * R * max(k, 0.15) * mix(0.85, 1.0, select(s7, r5, dust));
  var p: vec3f;
  if (dust) {
    p = p0 + dir * u.pC.x * mix(0.25, 0.75, r6) * (1.0 - exp(-2.6 * age)) + dir * u.pC.y * age * 0.6;   // the plop: out at once
  } else {
    // a TENDRIL: it unfurls from the body, growing fast and then slowly, curling as it grows and straightening at its
    // tip. Its particles keep their place along it (0 = root, 1 = tip), so it stays a line that stretches (no clumps).
    let v = 0.12 + 0.88 * fract(m * 0.618034 + s3 * 0.37);
    let L = u.pC.x * mix(0.5, 1.3, s4) * (1.0 - exp(-1.4 * age)) + u.pC.y * age * mix(0.6, 1.4, s5);
    let sArc = v * L;
    // it curls mostly in the plane you see (around the axis toward you), each strand its own way
    let ax = normalize(ez * select(-1.0, 1.0, s7 < 0.5) + sphDir(s6, s7, ex, ey, ez) * 0.35);
    let th = 2.6 * u.pC.z * (1.0 - exp(-sArc / mix(0.15, 0.4, s6)));
    let h = max(th * 0.5, 1e-3);
    p = p0 + rotA(dir, ax, h) * sArc * (sin(h) / h);
    // the tendril widens and dissolves: each particle wanders off it a little more as it ages (more toward the tip)
    let side = sphDir(r3, r4, ex, ey, ez);
    p += side * (0.01 + 0.06 * (1.0 - exp(-age * 0.45))) * mix(0.3, 1.0, r5) * (0.4 + 0.6 * v);
  }
  p += vec3f(0.0, 0.012, 0.0) * age;                      // a slight rise, like warm air
  // a slow shared flow (neighbours move together), and the whole cloud turns a little around the axis toward you
  let A = u.pC.z * 0.035 * (1.0 - exp(-age * 0.6));
  let q0 = (p - C) * 2.2;
  p += A * vec3f(sin(q0.y * 2.1 + age * 0.5 + 1.3), sin(q0.z * 1.9 + age * 0.45 + 4.1), sin(q0.x * 1.7 + age * 0.4 + 2.2));
  let ang = u.pC.z * 0.22 * (1.0 - exp(-age * 0.4));
  let rel = p - C; let ca = cos(ang); let sa = sin(ang);
  let rx = dot(rel, ex); let ry = dot(rel, ey); let rz = dot(rel, ez);
  p = C + ex * (rx * ca - ry * sa) + ey * (rx * sa + ry * ca) + ez * rz;
  // size and fade: fine motes, a few large soft ones; they stay a while, then fade slowly
  let x = age / life;
  let big = r7 > 0.95;
  let sz = u.pC.w * select(mix(0.35, 0.95, r6), 2.6, big) * (1.0 - 0.35 * x) * (1.0 + 0.15 * exp(-age * 4.0));
  var a = smoothstep(0.0, select(0.25, 0.04, dust), age) * (1.0 - smoothstep(0.3, 1.0, x)) * (0.85 + 0.15 * sin(age * (2.5 + r1 * 3.0) + r2 * 30.0));
  if (big) { a *= 0.3; }
  if (dust) { a *= 0.7; }
  // colour: the strand's (the soul's last colour, soft to deep, or one of the five charges); the container's pale
  var col: vec3f;
  if (fromCont) { col = mix(vec3f(0.80, 0.85, 0.94), vec3f(1.0), r4 * 0.7); }
  else {
    let cs = select(s5, r6, dust);
    col = mix(u.pCol[10].rgb, u.pCol[11].rgb, 0.12 + 0.4 * cs);
    if (select(s4, r7, dust) < select(0.3, 0.9, u.pD.w > 0.5)) {
      let kk = min(u32(select(s3, r3, dust) * 5.0), 4u);
      col = mix(u.pCol[kk].rgb, u.pCol[kk + 5u].rgb, 0.2 + 0.3 * cs);
    }
    col = mix(col, vec3f(1.0), select(0.12, 0.4, dust) * r3);
  }
  col *= u.pD.z * (1.0 + 0.25 * exp(-age * 3.0));         // a little brighter as they leave
  let w = p + (u.camR.xyz * q[vi].x + u.camU.xyz * q[vi].y) * sz;
  o.pos = u.viewProj * vec4f(w, 1.0); o.col = col; o.a = a;
  return o;
}
@fragment fn fs_part(i: POut) -> @location(0) vec4f {
  let d2 = dot(i.uv, i.uv);
  let g = exp(-d2 * 3.2) * (1.0 - smoothstep(0.7, 1.0, d2));     // a soft mote
  let core = exp(-d2 * 16.0);
  let I = clamp(i.a * (g * 0.75 + core * 0.5), 0.0, 1.0);
  return vec4f(lin2srgb(i.col) * I, I * 0.8);
}
`;
}

// =============================================================== the STAGE TITLES (the five stages, in the Hall)
// The Obra's titles: Microgramma, wide tracking, a ramp of colours that flows along the word, and a liquid sweep when
// they come and when they go (M_TourTitle_SC: Reveal / Out). Here each title is bent along an arc around the container,
// next to its segment, so it reads upright (the lower ones read left to right with their tops toward the centre).
export const TITLE_UNIFORMS = [
  ['viewProj', 'm4'],
  ['model', 'm4'],    // the container's pose in front (WITHOUT its trembling: the titles are steady)
  ['tcam', 'v4'],     // time, -, -, -
  ['tl', 'a4:5'],     // per title: reveal (0..1.2), out (0..1.2), alpha, glow
  ['tc', 'a4:20'],    // per title: the 4 colours of its ramp
  ['tg', 'a4:5'],     // per title: the glow colour
];
export function titleShaderCode(structWgsl) {
  return /* wgsl */`
${structWgsl}
@group(0) @binding(0) var<uniform> u: TU;
@group(0) @binding(1) var atlas: texture_2d<f32>;
@group(0) @binding(2) var samp: sampler;
fn lin2srgb(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}
struct TOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) uw: f32, @location(2) @interpolate(flat) k: u32, @location(3) vr: f32 };
@vertex fn vs_title(@location(0) p: vec3f, @location(1) uv: vec2f, @location(2) w: vec2f) -> TOut {
  var o: TOut;
  o.pos = u.viewProj * (u.model * vec4f(p, 1.0));
  o.uv = uv; o.uw = w.x; o.k = u32(w.y + 0.5); o.vr = uv.y;
  return o;
}
fn ramp(k: u32, x: f32) -> vec3f {
  let b = k * 4u;
  let s = fract(x) * 4.0; let i = u32(floor(s)); let f = smoothstep(0.0, 1.0, fract(s));
  return mix(u.tc[b + i % 4u].rgb, u.tc[b + (i + 1u) % 4u].rgb, f);
}
@fragment fn fs_title(i: TOut) -> @location(0) vec4f {
  let s = textureSample(atlas, samp, i.uv);
  let t = u.tcam.x; let L = u.tl[i.k];
  // the liquid sweep: in from the first letter, out the same way; its edge breathes a little
  let wav = 0.035 * sin(i.vr * 900.0 * 0.01 + t * 2.3) + 0.02 * sin(i.uw * 17.0 - t * 1.7);
  let inn = smoothstep(i.uw - 0.12, i.uw + 0.02, L.x + wav);
  let gone = smoothstep(i.uw - 0.12, i.uw + 0.02, L.y + wav);
  let vis = inn * (1.0 - gone) * L.z;
  let col = ramp(i.k, i.uw * 0.6 - t * 0.05);
  let a = s.r * vis;
  let g = s.g * vis * L.w * (1.0 - s.r);
  let rgb = lin2srgb(col) * a + lin2srgb(u.tg[i.k].rgb) * g;
  return vec4f(rgb, a + g * 0.55);
}
`;
}
