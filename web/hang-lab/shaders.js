// shaders.js — Hang Lab WGSL. The buttons are Alma's skin on a piece of sphere: the same matte body, light, indigo
// shadow and "noise" (six plane waves), and they react to their note the way Alma reacts to her voice: the noise
// wakes up, the crown swells, a fine shiver tuned to the pitch, rings that travel from the finger, and the note lights
// them from inside. The rim is held by the stone (a drum skin): nothing moves where the button meets its nest.
// Unreal mapping: shapeAt → World Position Offset (all ALU), fs_* → Unlit Opaque; per-button values → Custom Primitive Data.

import { MATTE_WGSL } from '../alma-lab/matte.js';

export const UNIFORMS = [
  ['viewProj', 'm4'], ['model', 'm4'],
  ['cam', 'v4'],      // xyz camera, w time
  ['obj', 'v4'],      // xyz sphere center (m), w sphere radius (m)
  ['geo', 'v4'],      // x stone level on the unit sphere (rim), y pitch factor, z press 0..1, w seed
  ['shape', 'v4'],    // amp, freq, clock, detail
  ['shape2', 'v4'],   // warp, react, swell, shiver
  ['shape3', 'v4'],   // shiver freq, dent, dent width, rim margin
  ['env', 'v4'],      // x note envelope, y -, z sympathetic envelope, w -
  ['hit', 'v4'],      // xyz last touch (unit, object space), w where the button is cut (flat bottom, unit sphere y)
  ['rip', 'a4:6'],    // age, strength, pitch speed, -
  ['ripd', 'a4:6'],   // xyz origin (unit, object space)
  ['va', 'v4'],       // ripple amp, speed, width, decay
  ['mat', 'v4'],      // matte: roughness, normal softness, shadow lift, grain
  ['mat2', 'v4'],     // grain scale, velvet
  ['lightDir', 'v4'], ['ramp', 'v4'], ['surf', 'v4'], ['surf2', 'v4'],
  ['cLight', 'v4'], ['cMid', 'v4'], ['cShadow', 'v4'], ['cTerm', 'v4'], ['cRim', 'v4'], ['cAmbTop', 'v4'], ['cAmbBot', 'v4'],
  ['cGlow', 'v4'],    // the light of the note (voice color with the note's hue)
  ['misc', 'v4'],     // x inner light, y rim grows with the note, z light in the rings
  ['sFace', 'v4'], ['sJoint', 'v4'], ['sBack', 'v4'], ['sShadow', 'v4'], ['sGap', 'v4'],
  ['stone', 'v4'],    // x occlusion of the buttons, y grain, z grain scale, w velvet
  ['stone2', 'v4'],   // x joint line half width (cm), y shade along the joints, z tone difference between pieces, w (B) groove center (cm)
  ['blobs', 'a4:9'],  // for the stone: the visible part of each button (xyz, radius)
  ['bgTop', 'v4'], ['bgBot', 'v4'],
  // version B: one continuous skin
  ['bpos', 'a4:9'],   // each button's crown (m), its radius (m)
  ['bst', 'a4:9'],    // note envelope, sympathetic, press 0..1, pitch factor
  ['bcol', 'a4:9'],   // the light of each note
  ['bcl', 'a4:9'], ['bcm', 'a4:9'],   // each button's lit and body colors
  ['bhit', 'a4:9'],   // last touch point (m)
  ['rw', 'a4:12'],    // rings: origin (m), age (s)
  ['rs', 'a4:12'],    // notes: strength, pitch factor, button, envelope now
  ['vb', 'v4'],       // ring height (m), speed (m/s), width (m), fade
  ['vb2', 'v4'],      // energy swell (m), shiver (m), energy radius (m), how strongly energies melt into one
  ['vb3', 'v4'],      // life amp (m), life freq (1/m), life outside the buttons, ring reach (m)
  ['vb4', 'v4'],      // dent (m), dent radius (m), shiver freq (1/m), ring light
  ['vb5', 'v4'],      // halo, inner light, skin clock, detail
  ['vb6', 'v4'],      // noise wakes with the energy, sound -> noise, sound lows -> swell (m), sound highs -> shiver (m)
  ['aud', 'v4'],      // the sound itself: level, lows, highs
  ['cLine', 'v4'],    // color of the divisions engraved in the skin
  ['vb7', 'v4'],      // x how deep the blue is (light scale)
  ['chan', 'v4'],     // A: light in the joint of each button at rest, with the note; ink of the joints between pieces
  ['apr', 'a4:3'],    // the entrance: progress 0..1 of each piece of the stone (0 ding plate, 1-8 petals, 9 rim, 10 back)
  ['aprG', 'v4'],
  ['bls', 'a4:3'],    // the entrance: how much each button has grown (its nest only darkens when it is there)     // petals' pivot radius (m), petals' pivot height (m), ding plate height (m), rim height (m)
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

// the family "noise" (Alma's): six plane waves with ratios that never line up
fn waves6(p: vec3f, f: f32, t: f32, s: f32) -> f32 {
  var w = sin(dot(p, vec3f( 0.802, 0.444, 0.400)) * f        + t        + s * 1.3);
  w    += sin(dot(p, vec3f(-0.320, 0.866, 0.384)) * f * 1.37 - t * 0.83 + s * 2.1);
  w    += sin(dot(p, vec3f( 0.269,-0.358, 0.894)) * f * 0.73 + t * 1.19 + s * 0.7);
  w    += sin(dot(p, vec3f(-0.707,-0.164, 0.688)) * f * 1.61 - t * 0.61 + s * 3.3);
  w    += sin(dot(p, vec3f( 0.577, 0.577,-0.577)) * f * 2.11 + t * 1.43 + s * 1.9);
  w    += sin(dot(p, vec3f(-0.110,-0.770,-0.628)) * f * 0.89 - t * 0.97 + s * 2.7);
  return w * 0.3333;
}

// 0 where the stone holds the button, 1 on the crown
fn skinW(p: vec3f) -> f32 {
  return smoothstep(u.geo.x + u.shape3.w, mix(u.geo.x, 1.0, 0.7), p.y);
}

fn ripples(p: vec3f) -> f32 {
  var s = 0.0;
  for (var i = 0u; i < 6u; i++) {
    let r = u.rip[i];
    if (r.y > 0.0 && r.x >= 0.0) {
      let a = acos(clamp(dot(p, u.ripd[i].xyz), -1.0, 1.0));
      let front = r.x * u.va.y * r.z;
      let x = (a - front) / max(u.va.z / sqrt(r.z), 0.02);
      s += r.y * exp(-x * x) * cos(x * 2.2) * exp(-r.x * u.va.w) * smoothstep(0.0, 0.05, r.x);
    }
  }
  return s;
}

fn shapeAt(p: vec3f) -> vec2f {
  let t = u.shape.z;
  let env = u.env.x;
  let q = p + u.shape2.x * sin(p.yzx * 2.1 + vec3f(t * 0.7, t * 0.53, t * 0.61));
  let base = waves6(q, u.shape.y, t, u.geo.w) + u.shape.w * waves6(q * 2.3 + vec3f(1.7), u.shape.y, t * 1.6, u.geo.w + 5.0);
  var d = base * u.shape.x * (1.0 + u.shape2.y * (env + u.env.z));
  let top = smoothstep(u.geo.x, 1.0, p.y);
  d += u.shape2.z * env * top;                                          // the crown swells with the note
  let k = sqrt(u.geo.y);
  let a = acos(clamp(p.y, -1.0, 1.0));
  d += u.shape2.w * env * sin(a * u.shape3.x * k - u.cam.w * 11.0 * k); // a shiver tuned to the pitch
  let ah = acos(clamp(dot(p, u.hit.xyz), -1.0, 1.0));
  d -= u.shape3.y * u.geo.z * exp(-(ah * ah) / max(u.shape3.z * u.shape3.z, 1e-4));   // the finger's dent
  let rp = ripples(p);
  d += u.va.x * rp;
  let w = skinW(p);
  return vec2f(d * w, rp * w);
}

struct VOut {
  @builtin(position) pos: vec4f,
  @location(0) wpos: vec3f,
  @location(1) nrm: vec3f,
  @location(2) op: vec3f,
  @location(3) dv: vec2f,
};
@vertex fn vs_blob(@location(0) inPos: vec3f) -> VOut {
  let p = normalize(inPos);
  var t1 = cross(p, vec3f(0.0, 1.0, 0.0));
  if (dot(t1, t1) < 1e-4) { t1 = cross(p, vec3f(1.0, 0.0, 0.0)); }
  t1 = normalize(t1);
  let t2 = cross(p, t1);
  let fa = shapeAt(p);
  let pb = normalize(p + t1 * 0.01);
  let pc = normalize(p + t2 * 0.01);
  var a = p * (1.0 + fa.x);
  // below the cut the sphere folds into a flat disc inside its nest (never pokes out under a thin stone)
  let yc = u.hit.w;
  if (p.y < yc) {
    let rc = sqrt(max(1.0 - yc * yc, 0.0));
    let t = clamp((yc - p.y) / (yc + 1.0), 0.0, 1.0);
    let dxz = normalize(vec2f(p.x, p.z) + vec2f(1e-5, 0.0));
    a = vec3f(dxz.x * rc * (1.0 - t), yc, dxz.y * rc * (1.0 - t));
  }
  let b = pb * (1.0 + shapeAt(pb).x);
  let c = pc * (1.0 + shapeAt(pc).x);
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

@fragment fn fs_blob(i: VOut) -> @location(0) vec4f {
  let gp = i.op * u.mat2.x;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let Nd = normalize(i.nrm);
  let Nsph = normalize((u.model * vec4f(i.op, 0.0)).xyz);
  let N = normalize(mix(Nd, Nsph, u.mat.y));
  let V = normalize(u.cam.xyz - i.wpos);
  let L = normalize(u.lightDir.xyz);
  let dif = matteDiffuse(N, L, V, u.mat.x, u.lightDir.w);
  let cSh = mix(u.cShadow.rgb, u.cMid.rgb, u.mat.z);
  var c = mix(cSh, u.cMid.rgb, smoothstep(0.0, u.ramp.x, dif));
  c = mix(c, u.cLight.rgb, smoothstep(u.ramp.x, 1.0, dif));
  let tx = (dif - u.ramp.y) / max(u.ramp.z, 0.01);
  c = mix(c, u.cTerm.rgb, exp(-tx * tx) * u.ramp.w);
  let dn = i.dv.x / max(u.shape.x * 1.6 + 0.02, 0.02);
  c = mix(c, cSh, clamp(-dn, 0.0, 1.0) * u.surf.x * 0.55);
  c = mix(c, u.cLight.rgb, clamp(dn, 0.0, 1.0) * u.surf.x * 0.2);
  c = mix(c, mix(u.cAmbBot.rgb, u.cAmbTop.rgb, N.y * 0.5 + 0.5), u.surf.w);
  let H = normalize(L + V);
  c = mix(c, u.cLight.rgb, pow(max(dot(N, H), 0.0), 6.0) * u.surf2.x);
  c *= 1.0 + u.mat.w * grain3(gp) * gfade;
  // the note lights the button from inside (Alma's voice), more on the crown; the rings carry a little light
  let top = smoothstep(u.geo.x, 1.0, i.op.y);
  let env = u.env.x;
  c = mix(c, u.cGlow.rgb, clamp(env * u.misc.x * (0.35 + 0.65 * top) + max(i.dv.y, 0.0) * u.misc.z + u.env.z * u.misc.x * 0.4, 0.0, 1.0));
  let r = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), u.surf.y) * u.surf.z * (1.0 + u.misc.y * env);
  let velvet = mix(vec3f(luma(c)), c, 0.6) * 1.12;
  c = mix(c, mix(u.cRim.rgb, velvet, u.mat2.y), clamp(r, 0.0, 1.0));
  // below the stone level the button is inside its nest: it reads as the fine dark joint
  let chanLit = clamp(u.chan.x + u.env.x * u.chan.y + u.env.z * u.chan.y * 0.4, 0.0, 1.0);
  c = mix(mix(u.sGap.rgb, u.cGlow.rgb, chanLit), c, smoothstep(u.geo.x - 0.12, u.geo.x + 0.01, i.op.y));
  return vec4f(lin2srgb(c) + dither(i.pos.xy) * u.surf2.y / 255.0, 1.0);
}

// ---- the stone
struct SOut {
  @builtin(position) pos: vec4f,
  @location(0) wpos: vec3f,
  @location(1) nrm: vec3f,
  @location(2) at: vec4f,
};
fn bk(p: f32, k: f32) -> f32 { if (p <= 0.0) { return 0.0; } let q = p - 1.0; return 1.0 + (k + 1.0) * q * q * q + k * q * q; }
fn asmAt(k: u32) -> f32 { return u.apr[k / 4u][k % 4u]; }
// the entrance (the family's curves): the back grows from nothing, the rim grows and rises, the 8 petals close like an
// iris (they turn in around the axis, growing, from a little outside and above), the ding's plate comes down
@vertex fn vs_stone(@location(0) p: vec3f, @location(1) n: vec3f, @location(2) at: vec4f) -> SOut {
  var o: SOut;
  let pc = u32(floor(at.w + 0.5));
  let pr = asmAt(min(pc, 11u));
  var q = p; var nn = n;
  if (pr < 0.9999) {
    let s = max(bk(pr, 1.25), 1e-4);
    let e = 1.0 - bk(pr, 0.55);
    if (pc == 10u) {
      q = p * s;
    } else if (pc == 9u) {
      let piv = vec3f(0.0, u.aprG.w, 0.0);
      q = (p - piv) * s + piv + vec3f(0.0, -0.06 * e, 0.0);
    } else if (pc == 0u) {
      let piv = vec3f(0.0, u.aprG.z, 0.0);
      q = (p - piv) * s + piv + vec3f(0.0, 0.05 * e, 0.0);
    } else {
      let th = (f32(pc) - 0.5) * PI / 4.0;
      let dir = vec3f(sin(th), 0.0, cos(th));
      let piv = dir * u.aprG.x + vec3f(0.0, u.aprG.y, 0.0);
      let ang = 0.7 * (1.0 - bk(pr, 0.9));
      let c = cos(ang); let sn = sin(ang);
      let v = (p - piv) * s + piv + dir * (0.05 * e) + vec3f(0.0, 0.03 * e, 0.0);
      q = vec3f(c * v.x + sn * v.z, v.y, -sn * v.x + c * v.z);
      nn = vec3f(c * n.x + sn * n.z, n.y, -sn * n.x + c * n.z);
    }
  }
  o.pos = u.viewProj * vec4f(q, 1.0);
  o.wpos = q; o.nrm = nn; o.at = at;
  return o;
}
@fragment fn fs_stone(i: SOut) -> @location(0) vec4f {
  let gp = i.wpos * u.stone.z;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let jd = i.at.z;                        // cm to the nearest joint between pieces
  let jaa = max(fwidth(jd), 0.004);
  let pid = floor(i.at.w + 0.5);
  let N = normalize(i.nrm);
  let V = normalize(u.cam.xyz - i.wpos);
  let L = normalize(u.lightDir.xyz);
  let dif = matteDiffuse(N, L, V, u.mat.x, u.lightDir.w);
  let kind = i.at.x;
  var base = mix(u.sFace.rgb, u.sBack.rgb, smoothstep(1.0, 1.6, kind));
  base = mix(base, u.sJoint.rgb, 1.0 - smoothstep(0.25, 0.6, abs(kind - 1.0)));
  // each piece its own slightly different white (the pieces read as assembled, not carved)
  base *= 1.0 + u.stone2.z * (fract(sin(pid * 12.9898 + 4.1) * 43758.5453) * 2.0 - 1.0);
  let dep = i.at.y;                       // cm below the stone, inside a nest
  var bl = 1.0; var bd = 1e9;
  for (var k = 0u; k < 9u; k++) {
    let dd = distance(i.wpos, u.blobs[k].xyz);
    if (dd < bd) { bd = dd; bl = u.bls[k / 4u][k % 4u]; }
  }
  base = mix(base, u.sGap.rgb, smoothstep(0.02, 0.3, dep) * bl);
  var c = base * mix(u.sShadow.rgb, vec3f(1.0), dif);
  // each button shades the stone around it a little (analytic sphere occlusion of its visible part)
  var ao = 1.0;
  for (var k = 0u; k < 9u; k++) {
    let b = u.blobs[k];
    if (b.w > 0.0) {
      let d = b.xyz - i.wpos;
      let l = max(length(d), 1e-4);
      ao *= 1.0 - u.stone.x * clamp(dot(N, d / l), 0.0, 1.0) * clamp(b.w * b.w / (l * l), 0.0, 1.0);
    }
  }
  c *= ao;
  c *= 1.0 - u.stone2.y * exp(-jd / 0.35);
  // hairline joints; they fade out at grazing angles instead of breaking into dashes
  let graze = smoothstep(0.3, 0.65, abs(dot(N, V)));
  c = mix(c, u.sJoint.rgb * mix(u.sShadow.rgb, vec3f(1.0), dif), (1.0 - smoothstep(u.stone2.x - jaa, u.stone2.x + jaa, jd)) * u.chan.z * graze);
  c *= 1.0 - smoothstep(0.3, 2.5, dep) * 0.7;
  // the light channel: the joint around each button glows with its note (faint at rest), like the sensor's ribbon
  if (dep > 0.005) {
    var kb = 0u;
    var bd = 1e9;
    for (var k2 = 0u; k2 < 9u; k2++) { let dd = distance(i.wpos, u.blobs[k2].xyz); if (dd < bd) { bd = dd; kb = k2; } }
    let lit = clamp(u.chan.x + u.bst[kb].x * u.chan.y + u.bst[kb].y * u.chan.y * 0.4, 0.0, 1.0);
    let band = smoothstep(0.02, 0.25, dep) * (1.0 - smoothstep(0.6, 2.2, dep));
    c = mix(c, u.bcol[kb].rgb, lit * band);
  }
  c *= 1.0 + u.stone.y * grain3(gp) * gfade;
  let r = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.0) * u.stone.w;
  c = mix(c, mix(vec3f(luma(c)), c, 0.6) * 1.08, clamp(r, 0.0, 1.0));
  return vec4f(lin2srgb(c) + dither(i.pos.xy) / 255.0, 1.0);
}

// ---- version B: ONE SKIN. The whole hang is one mesh of Alma's skin, with divisions engraved in it.
// Every note is a field of energy around the finger (it blooms, then fades with the note). The fields of several
// notes ADD and then saturate, so two touches melt into one swelling, their shivers interfere, their rings cross,
// and their colors mix where they meet. On top, the skin listens to the sound itself, like Alma to her voice:
// the level wakes the noise, the lows swell it, the highs make it shiver. The edge holds the top still (mask).
fn defSkin(p: vec3f, mask: f32, bw: f32, col: ptr<function, vec4f>) -> vec2f {
  if (mask <= 0.0) { return vec2f(0.0); }
  let t = u.cam.w;
  var F = 0.0;
  var sh = 0.0;
  var ring = 0.0;
  for (var i = 0u; i < 12u; i++) {
    let rw = u.rw[i];
    let rs = u.rs[i];
    if (rs.x > 0.0 && rw.w >= 0.0) {
      let dist = distance(p, rw.xyz);
      let kk = sqrt(rs.y);
      let R = u.vb2.z * (0.7 + 0.6 * (1.0 - exp(-rw.w * 1.5)));
      let f = rs.w * exp(-(dist * dist) / (R * R));
      F += f;
      sh += f * sin(dist * u.vb4.z * kk - t * 11.0 * kk);
      let x = (dist - rw.w * u.vb.y * kk) / max(u.vb.z / kk, 1e-4);
      let v = rs.x * exp(-x * x) * cos(x * 2.2) * exp(-rw.w * u.vb.w) / (1.0 + dist / u.vb3.w) * smoothstep(0.0, 0.04, rw.w);
      ring += v;
      (*col) += vec4f(u.bcol[min(u32(rs.z), 8u)].rgb, 1.0) * (f * u.vb5.x + max(v, 0.0));
    }
  }
  let merged = 1.0 - exp(-F * u.vb2.w);
  var d = u.vb2.x * merged + u.vb2.y * sh + u.vb.x * ring;
  let life = u.vb3.z + (1.0 - u.vb3.z) * bw + u.vb6.x * merged + u.vb6.y * u.aud.x;
  let q = p * u.vb3.y;
  d += u.vb3.x * life * (waves6(q, 1.0, u.vb5.z, 0.0) + u.vb5.w * waves6(q * 2.3 + vec3f(1.7), 1.0, u.vb5.z * 1.6, 5.0));
  d += u.vb6.z * u.aud.y;
  d += u.vb6.w * u.aud.z * waves6(p * u.vb4.z * 0.7, 1.0, t * 9.0, 3.0);
  for (var k = 0u; k < 9u; k++) {
    let bs = u.bst[k];
    if (bs.z > 0.001) {
      let h = distance(p, u.bhit[k].xyz);
      d -= u.vb4.x * bs.z * exp(-(h * h) / (u.vb4.y * u.vb4.y));
    }
  }
  return vec2f(d * mask, merged * mask);
}

struct KOut {
  @builtin(position) pos: vec4f,
  @location(0) wpos: vec3f,
  @location(1) nrm: vec3f,
  @location(2) at: vec4f,
  @location(3) bt: vec2f,
  @location(4) glow: vec4f,
  @location(5) en: f32,
};
@vertex fn vs_skin(@location(0) p: vec3f, @location(1) n: vec3f, @location(2) at: vec4f, @location(3) bt: vec2f) -> KOut {
  let mask = at.y;
  let bw = 1.0 - smoothstep(-0.25, 0.25, bt.y);
  var col = vec4f(0.0);
  var dummy = vec4f(0.0);
  let f0 = defSkin(p, mask, bw, &col);
  var N = n;
  if (mask > 0.0) {
    var t1 = cross(n, vec3f(0.0, 0.0, 1.0));
    if (dot(t1, t1) < 1e-4) { t1 = cross(n, vec3f(1.0, 0.0, 0.0)); }
    t1 = normalize(t1);
    let t2 = cross(n, t1);
    let e = 0.002;
    let f1 = defSkin(p + t1 * e, mask, bw, &dummy).x;
    let f2 = defSkin(p + t2 * e, mask, bw, &dummy).x;
    N = normalize(n - t1 * ((f1 - f0.x) / e) - t2 * ((f2 - f0.x) / e));
  }
  var o: KOut;
  let w = p + n * f0.x;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.wpos = w; o.nrm = N; o.at = at; o.bt = bt; o.glow = col; o.en = f0.y;
  return o;
}

@fragment fn fs_skin(i: KOut) -> @location(0) vec4f {
  let gp = i.wpos * u.stone.z;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let jd = i.at.z;
  let jaa = max(fwidth(jd), 0.004);
  let sd = i.bt.y;
  let saa = max(fwidth(sd), 0.004);
  let isB = select(0.0, 1.0, i.bt.x > -0.5);
  let k = u32(clamp(floor(i.bt.x + 0.5), 0.0, 8.0));
  let Nd = normalize(i.nrm);
  let N = Nd;
  let V = normalize(u.cam.xyz - i.wpos);
  let L = normalize(u.lightDir.xyz);
  let dif = matteDiffuse(N, L, V, u.mat.x, u.lightDir.w) * u.vb7.x;
  // one skin: Alma's matte body everywhere; inside each button a little more of its note
  let tint = isB * (1.0 - smoothstep(-saa, saa, sd));
  let cm = mix(u.cMid.rgb, u.bcm[k].rgb, tint);
  let cl = mix(u.cLight.rgb, u.bcl[k].rgb, tint);
  let cSh = mix(u.cShadow.rgb, cm, u.mat.z);
  var c = mix(cSh, cm, smoothstep(0.0, u.ramp.x, dif));
  c = mix(c, cl, smoothstep(u.ramp.x, 1.0, dif));
  let tx = (dif - u.ramp.y) / max(u.ramp.z, 0.01);
  c = mix(c, u.cTerm.rgb, exp(-tx * tx) * u.ramp.w);
  c = mix(c, mix(u.cAmbBot.rgb, u.cAmbTop.rgb, N.y * 0.5 + 0.5), u.surf.w);
  let H = normalize(L + V);
  c = mix(c, cl, pow(max(dot(N, H), 0.0), 6.0) * u.surf2.x);
  c *= 1.0 + u.stone.y * grain3(gp) * gfade;
  // where the notes are, the skin lights from inside with their colors, mixed where they meet
  let gw = i.glow.w;
  let gcol = select(u.cGlow.rgb, i.glow.rgb / max(gw, 1e-4), gw > 1e-4);
  c = mix(c, gcol, clamp(i.en * u.vb5.y + gw * u.vb4.w * 0.35 + u.aud.x * u.vb5.y * 0.15, 0.0, 0.9));
  // velvet rim, a little brighter with the energy
  let r = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), u.surf.y) * u.surf.z * (1.0 + u.misc.y * i.en);
  let velvet = mix(vec3f(luma(c)), c, 0.6) * 1.12;
  c = mix(c, mix(u.cRim.rgb, velvet, u.mat2.y), clamp(r, 0.0, 1.0));
  // divisions engraved in the skin: between the pieces, around each button, and the joint of the edge
  let bj = select(99.0, abs(sd - u.stone2.w), isB > 0.5);
  let edgeJ = 1.0 - smoothstep(0.25, 0.6, abs(i.at.x - 1.0));
  let jl = max(max(1.0 - smoothstep(u.stone2.x - jaa, u.stone2.x + jaa, jd), 1.0 - smoothstep(u.stone2.x - saa, u.stone2.x + saa, bj)), edgeJ);
  c *= 1.0 - u.stone2.y * exp(-min(jd, bj) / 0.35);
  c = mix(c, u.cLine.rgb * mix(u.sShadow.rgb, vec3f(1.0), dif), jl);
  return vec4f(lin2srgb(c) + dither(i.pos.xy) * u.surf2.y / 255.0, 1.0);
}

// ---- the background: dark and neutral, nothing else
struct BOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_bg(@builtin(vertex_index) vi: u32) -> BOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: BOut;
  o.pos = vec4f(c[vi], 0.0, 1.0);
  o.ndc = c[vi];
  return o;
}
@fragment fn fs_bg(i: BOut) -> @location(0) vec4f {
  let c = mix(u.bgBot.rgb, u.bgTop.rgb, smoothstep(-0.8, 1.0, i.ndc.y));
  return vec4f(lin2srgb(c) + dither(i.pos.xy) / 255.0, 1.0);
}
`;
}
