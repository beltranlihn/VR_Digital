// shaders.js — WGSL for the Alma lab. One uniform struct per Alma instance, shared by every pass.
// Written so each block maps to Unreal material nodes (see README "Paso a Unreal"):
//   shapeAt()  → World Position Offset (vertex shader), sums of sines only: no textures, no Noise node
//   vs_body    → normals recomputed from 2 extra shapeAt() samples → Vertex Interpolator → Normal
//   fs_body    → Unlit OPAQUE, custom light ramp from a LightDir parameter (no scene lights needed)

import { MATTE_WGSL } from './matte.js';

export const UNIFORMS = [
  ['mat', 'v4'],      // matte: roughness (Oren-Nayar), normal softness, shadow lift, grain
  ['mat2', 'v4'],     // grain scale, velvet rim
  ['viewProj', 'm4'], ['model', 'm4'],
  ['cam', 'v4'],      // xyz camera, w time (s)
  ['camR', 'v4'], ['camU', 'v4'],
  ['head', 'v4'],     // xyz viewer head, w shapeTime (integrated speed)
  ['obj', 'v4'],      // xyz center, w radius × appear scale
  ['obj2', 'v4'],     // x base radius, y presence 0..1
  ['vdir', 'v4'],     // object-space direction toward the viewer
  ['vup', 'v4'],      // object-space up
  ['stretch', 'v4'],  // object-space dir, w amount
  ['lag', 'v4'],      // object-space velocity dir, w amount
  ['anim', 'v4'],     // x -, y excite, z flatten, w color lift
  ['anim2', 'v4'],    // x -, y mote mode (0 idle 1 gather 2 scatter), z mote progress, w mote alpha
  ['audio', 'v4'],    // env, low, mid, high (0..1, already × reaction)
  ['audio2', 'v4'],   // sfxEnv, onset pulse, listen weight, think weight
  ['mode', 'v4'],     // x proposal 0..3
  ['shape', 'v4'],    // amp, freq, -, detail
  ['shape2', 'v4'],   // warp, seed, -, frontCalm
  ['va', 'v4'],       // A: rippleAmp, rippleSpeed, rippleWidth, rippleDecay
  ['va2', 'v4'],      // A: frontBulge, shiver, shiverFreq, bodySwell
  ['vb', 'v4'],       // B: lowSwell, midLobes, lobeFreq, highGrain
  ['vb2', 'v4'],      // B: grainFreq, bandColor
  ['vc', 'v4'],       // C: rimDisp, silPow, histSpread, rimVoice
  ['st', 'v4'],       // x lobe / contour angle, y listenLean, z thinkPulse, w -
  ['rip', 'a4:8'],    // 8 ripples: age, strength, origin offset (2 tangent coords)
  ['hist', 'a4:16'],  // 64 envelope samples, [0] = now
  ['lightDir', 'v4'], // xyz toward the light, w wrap
  ['ramp', 'v4'],     // midPos, termPos, termWidth, termStr
  ['surf', 'v4'],     // cavity, rimPow, rimStr, ambAmt
  ['surf2', 'v4'],    // sheen, dither, voiceTint, voiceRim
  ['cLight', 'v4'], ['cMid', 'v4'], ['cShadow', 'v4'], ['cTerm', 'v4'], ['cRim', 'v4'],
  ['cAmbTop', 'v4'], ['cAmbBot', 'v4'], ['cVoice', 'v4'], ['cLow', 'v4'], ['cMidB', 'v4'], ['cHigh', 'v4'],
  ['lwob', 'v4'],     // WobbleAmount, WobbleFreq, WobbleSpeed, -
  ['lsurf', 'v4'],    // FresnelPower, Brightness, OpacityCore, OpacityRim
  ['lgrad', 'v4'],    // GradAmount, GradFreq, GradSpeed, EdgePower
  ['ledge', 'v4'],    // EdgeIntensity, DitherAmt, -, legacy time
  ['lCore', 'v4'], ['lRim', 'v4'], ['lGradA', 'v4'], ['lGradB', 'v4'], ['lEdge', 'v4'],
  ['halo', 'v4'],     // size, alpha, voice, softness
  ['halo2', 'v4'],    // ring amount, ring radius, ring width
  ['cHalo', 'v4'],
  ['mote', 'v4'],     // size m, alpha, voice, spread
  ['mote2', 'v4'],    // speed, legacy flag, shell min, shell max
  ['cMote', 'v4'], ['cMote2', 'v4'],
  ['bg', 'v4'],       // glow amount, glow size, aspect, glow voice
  ['cBgTop', 'v4'], ['cBgBot', 'v4'], ['cBgGlow', 'v4'],
  ['almaScreen', 'v4'], // ndc xy, screen radius (ndc y units)
  // speaking sign (the "face" of the agent): dots, lines, bars or ring
  ['gly', 'v4'],      // style (0 none 1 dots 2 lines 3 bars 4 ring), place (0 skin 1 inside 2 floating), size (× radius), weight
  ['gly2', 'v4'],     // opacity, opacity when silent, reaction, -
  ['gly3', 'v4'],     // depth inside (× radius), softness inside, gap in front (× radius), -
  ['cGly', 'v4'],
  ['gband', 'v4'],    // 5 voice bands: 90-250, 250-600, 600-1400, 1400-3200 Hz
  ['gband2', 'v4'],   // x band 3200-8000 Hz, y speaking weight (eased), z sign clock, w -
  ['gly4', 'v4'],     // relief height (x radius), relief softness
  ['pt', 'v4'],       // particle mode (0 off 1 breath 2 voice shells 3 orbit swarm 4 flow), look (0 soft 1 beads 2 streaks), clock, trail
  ['pt2', 'v4'],      // w: shells lean toward the viewer
  ['pt3', 'v4'],      // shell speed, shell fade, swarm radius (x radius), swarm thickness
];

export function uniformLayout() {
  const off = {}; let o = 0; let wgsl = 'struct U {\n';
  for (const [n, t] of UNIFORMS) {
    off[n] = o;
    if (t === 'm4') { wgsl += `  ${n}: mat4x4f,\n`; o += 16; }
    else if (t === 'v4') { wgsl += `  ${n}: vec4f,\n`; o += 4; }
    else { const c = +t.split(':')[1]; wgsl += `  ${n}: array<vec4f, ${c}>,\n`; o += 4 * c; }
  }
  wgsl += '};\n';
  return { off, floats: o, wgsl };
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
fn dither(px: vec2f) -> f32 {   // triangular, -1..1 LSB
  let t = fract(u.cam.w * 7.13) * 97.0;
  return hash12(px + t) + hash12(px * 1.37 + 17.0 + t) - 1.0;
}
fn hash11(n: f32) -> f32 { return fract(sin(n * 127.1 + 1.7) * 43758.5453); }

// Six plane waves on fixed, non-aligned directions, frequency ratios that never line up.
// This is the whole "noise": 6 sin + 6 dot. Same trick as M_Alma, in 6 directions instead of the 3 axes.
fn waves6(p: vec3f, f: f32, t: f32, s: f32) -> f32 {
  var w = sin(dot(p, vec3f( 0.802, 0.444, 0.400)) * f        + t        + s * 1.3);
  w    += sin(dot(p, vec3f(-0.320, 0.866, 0.384)) * f * 1.37 - t * 0.83 + s * 2.1);
  w    += sin(dot(p, vec3f( 0.269,-0.358, 0.894)) * f * 0.73 + t * 1.19 + s * 0.7);
  w    += sin(dot(p, vec3f(-0.707,-0.164, 0.688)) * f * 1.61 - t * 0.61 + s * 3.3);
  w    += sin(dot(p, vec3f( 0.577, 0.577,-0.577)) * f * 2.11 + t * 1.43 + s * 1.9);
  w    += sin(dot(p, vec3f(-0.110,-0.770,-0.628)) * f * 0.89 - t * 0.97 + s * 2.7);
  return w * 0.3333;
}

fn histAt(x: f32) -> f32 {
  let fx = clamp(x, 0.0, 1.0) * 63.0;
  let i0 = u32(floor(fx));
  let i1 = min(i0 + 1u, 63u);
  let a = u.hist[i0 / 4u][i0 % 4u];
  let b = u.hist[i1 / 4u][i1 % 4u];
  return mix(a, b, fx - floor(fx));
}

// ---- the speaking sign: coverage 0..1 at uv (sign units, x in -1..1); aa = pixel size in uv units ----
// Everything is a closed formula of 5 band levels + 3 state weights, so it maps 1:1 to a material function.
fn win(x: f32) -> f32 { let a = clamp(1.0 - x * x, 0.0, 1.0); return a * a; }
fn glyph(uv: vec2f, aa: f32) -> f32 {
  let st = u32(u.gly.x + 0.5);
  let w = u.gly.w;
  let t = u.gband2.z;
  let sw = u.gband2.y * u.gly2.z;          // speaking × reaction
  let lw = u.audio2.z;                      // listening
  let tw = u.audio2.w;                      // thinking
  let b0 = u.gband.x; let b1 = u.gband.y; let b2 = u.gband.z; let b3 = u.gband.w; let b4 = u.gband2.x;
  var cov = 0.0;
  if (st == 1u) {
    // three dots: lows · mids · highs. Thinking = the classic wave, listening = they breathe together
    var vals = array<f32, 3>(0.5 * (b0 + b1), b2, 0.5 * (b3 + b4));
    for (var k = 0u; k < 3u; k++) {
      let fk = f32(k);
      var r = w * 2.8 * (1.0 + 1.3 * sw * vals[k]);
      r *= 1.0 + lw * 0.18 * sin(t * 1.7);
      let dy = tw * 0.32 * max(sin(t * 5.0 - fk * 1.2), 0.0) + sw * vals[k] * 0.12;
      let d = length(uv - vec2f((fk - 1.0) * 0.62, dy)) - r;
      cov = max(cov, 1.0 - smoothstep(-aa, aa, d));
    }
  } else if (st == 2u) {
    // three fine waves, tapered at the ends, each driven by a part of the spectrum
    var vals = array<f32, 3>(0.5 * (b0 + b1), b2, 0.5 * (b3 + b4));
    for (var k = 0u; k < 3u; k++) {
      let fk = f32(k);
      let kf = 3.2 + fk * 1.9;
      let ph = t * (1.6 + fk * 0.7) + fk * 2.1;
      let amp = 0.035 + sw * vals[k] * 0.55 + tw * 0.14 + lw * 0.05 * (0.6 + 0.4 * sin(t * 1.7));
      let x = uv.x;
      let wv = win(x);
      let f = amp * wv * sin(x * kf + ph);
      let f2 = amp * win(x + 0.01) * sin((x + 0.01) * kf + ph);
      let sl = (f2 - f) / 0.01;
      let d = abs(uv.y - f) / sqrt(1.0 + sl * sl);
      let th = w * 0.55 * (0.3 + 0.7 * wv) * (1.0 - fk * 0.18);
      cov = max(cov, (1.0 - smoothstep(th - aa, th + aa, d)) * step(abs(x), 1.0) * (1.0 - fk * 0.25));
    }
  } else if (st == 3u) {
    // five rounded bars (the LiveKit bar visualizer, softened)
    var vals = array<f32, 5>(b3, b1, b0, b2, b4);
    for (var k = 0u; k < 5u; k++) {
      let fk = f32(k);
      let wave = max(sin(t * 5.0 - fk * 0.9), 0.0);
      let h = w * 1.2 + sw * vals[k] * 0.7 + tw * 0.22 * wave + lw * 0.06 * (0.5 + 0.5 * sin(t * 1.7));
      let q = vec2f(uv.x - (fk - 2.0) * 0.38, max(abs(uv.y) - h, 0.0));
      cov = max(cov, 1.0 - smoothstep(-aa, aa, length(q) - w * 1.6));
    }
  } else if (st == 4u) {
    // a thin ring that breathes with the voice; thinking turns it into a travelling arc
    let r = length(uv);
    let th = atan2(uv.y, uv.x);
    var rr = 0.72 * (1.0 + 0.14 * sw * (b0 + b1) * 0.5 + 0.07 * sw * b2 * sin(3.0 * th + t * 2.0) + 0.05 * sw * b4 * sin(7.0 * th - t * 3.0));
    rr += lw * 0.04 * sin(t * 1.7);
    var a = 1.0 - smoothstep(-aa, aa, abs(r - rr) - w * 0.5);
    a *= mix(1.0, smoothstep(0.35, 0.9, 0.5 + 0.5 * cos(th - t * 3.5)), tw);
    cov = a;
  }
  return cov;
}
fn glyphAlpha() -> f32 {
  let awake = max(max(u.gband2.y, u.audio2.z), u.audio2.w);
  return u.gly2.x * mix(u.gly2.y, 1.0, awake);
}

// A · Membrane: each syllable is a ring travelling over the skin from the point that faces you.
fn ripples(p: vec3f, V: vec3f, ur: vec3f, uu: vec3f) -> f32 {
  var s = 0.0;
  for (var i = 0u; i < 8u; i++) {
    let r = u.rip[i];
    let age = r.x;
    let str = r.y;
    if (str > 0.0) {
      // each syllable starts from a slightly different point of the face that looks at you
      let o = normalize(V + ur * r.z + uu * r.w);
      let a = acos(clamp(dot(p, o), -1.0, 1.0));
      let front = age * u.va.y;
      let x = (a - front) / max(u.va.z, 0.02);
      s += str * exp(-x * x) * cos(x * 2.2) * exp(-age * u.va.w) * (1.0 - smoothstep(2.3, PI, front));
    }
  }
  return s;
}

// Radial displacement (fraction of the radius) + the voice signal the surface can use for color.
fn shapeAt(p: vec3f) -> vec2f {
  let m = u32(u.mode.x + 0.5);
  if (m == 0u) {
    // M_Alma exactly: 3 sines on the Unreal local axes (cm, mesh radius 50), × WobbleAmount × ObjectRadius
    let pl = vec3f(-p.z, p.x, p.y) * 50.0;
    let F = u.lwob.y; let S = u.lwob.z; let T = u.ledge.w;
    let s = (sin(pl.x * F + T * S) + sin(pl.y * F - T * S * 1.37) + sin(pl.z * F + T * S * 0.63)) / 3.0;
    return vec2f(s * u.lwob.x, 0.0);
  }
  let t = u.head.w;
  let V = u.vdir.xyz;
  let cv = dot(p, V);
  let env = u.audio.x;
  let front = pow(max(cv, 0.0), 2.0);
  // organic body: warped sum of sines, two octaves
  let q = p + u.shape2.x * sin(p.yzx * 2.1 + vec3f(t * 0.7, t * 0.53, t * 0.61));
  let base = waves6(q, u.shape.y, t, u.shape2.y) + u.shape.w * waves6(q * 2.3 + vec3f(1.7), u.shape.y, t * 1.6, u.shape2.y + 5.0);
  var amp = u.shape.x * (1.0 + u.anim.y) * (1.0 - u.audio2.z * u.st.w);
  if (m == 3u) { amp *= mix(1.0, 1.0 - u.shape2.w, front); }
  var d = base * amp;
  // entrance / exit excitement: a fast fine tremor
  d += u.anim.y * 0.03 * waves6(p * 3.1, u.shape.y, t * 3.0, 9.0);
  // listening: leans toward you · thinking: an inner pulse
  d += u.audio2.z * u.st.y * front;
  d += u.audio2.w * u.st.z * sin(u.cam.w * 5.0 + cv * 3.0 + base * 2.0);
  var voice = 0.0;
  if (m == 1u) {
    let ur = normalize(cross(u.vup.xyz, V) + vec3f(1e-5, 0.0, 0.0));
    let uu = cross(V, ur);
    let rp = ripples(p, V, ur, uu);
    voice = rp;
    d += u.va.x * rp;
    d += u.va2.x * env * (0.2 + 0.8 * front);
    d += u.va2.w * env;
    let a = acos(clamp(cv, -1.0, 1.0));
    d += u.va2.y * u.audio.w * sin(a * u.va2.z - u.cam.w * 9.0) * (1.0 - smoothstep(0.2, 1.3, a));
  } else if (m == 2u) {
    let ang = u.st.x;
    let cs = cos(ang); let sn = sin(ang);
    let pr = vec3f(cs * p.x + sn * p.z, p.y, -sn * p.x + cs * p.z);
    let lobes = waves6(pr, u.vb.z, ang * 0.5, 7.0);
    let grain = waves6(p, u.vb2.x, u.cam.w * 4.0, 11.0);
    d += u.vb.x * u.audio.y;
    d += u.vb.y * u.audio.z * lobes;
    d += u.vb.w * u.audio.w * grain;
    voice = lobes;
  } else if (m == 3u) {
    let sil = pow(clamp(1.0 - abs(cv), 0.0, 1.0), u.vc.y);
    let ur = normalize(cross(u.vup.xyz, V) + vec3f(1e-5, 0.0, 0.0));
    let uu = cross(V, ur);
    // the waveform unrolls around the outline from a write head at the top (it turns with ContourSpin):
    // newest sample at the head, older ones travel around, the oldest fade before closing the circle
    let th = atan2(dot(p, ur), dot(p, uu)) - u.st.x;
    let uc = fract(th / (2.0 * PI));
    let h = histAt(uc * u.vc.z) * smoothstep(0.0, 0.035, uc) * (1.0 - smoothstep(0.78, 1.0, uc));
    voice = h * sil;
    d += u.vc.x * h * sil + u.vc.w * env * sil;
  }
  // the speaking sign raised in her skin: a real relief, so the light shades it
  if (u.gly.y > 2.5 && u.gly.x > 0.5 && u.gly.x < 4.5) {
    let gr = normalize(cross(u.vup.xyz, V) + vec3f(1e-5, 0.0, 0.0));
    let gu = cross(V, gr);
    let guv = vec2f(dot(p, gr), dot(p, gu)) / max(u.gly.z, 0.05);
    d += u.gly4.x * glyph(guv, u.gly4.y) * smoothstep(0.15, 0.45, cv) * glyphAlpha();
  }
  return vec2f(d, voice);
}

// Animation transforms in object space (volume preserving squash/stretch, teardrop lag, lens flatten)
fn place(p: vec3f, d: f32) -> vec3f {
  var q = p * (1.0 + d);
  let fz = max(u.anim.z, 0.05);
  q = vec3f(q.x * inverseSqrt(fz), q.y * fz, q.z * inverseSqrt(fz));
  let s = u.stretch.xyz; let k = u.stretch.w;
  let al = dot(q, s);
  q = (q - s * al) * inverseSqrt(max(1.0 + k, 0.1)) + s * al * (1.0 + k);
  let ld = u.lag.xyz;
  let back = max(-dot(p, ld), 0.0);
  q -= ld * back * back * u.lag.w;
  return q;
}

fn toWorld(q: vec3f) -> vec3f { return u.obj.xyz + (u.model * vec4f(q * u.obj.w, 0.0)).xyz; }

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
  let e = 0.012;
  let fa = shapeAt(p);
  let pb = normalize(p + t1 * e);
  let pc = normalize(p + t2 * e);
  let a = place(p, fa.x);
  let b = place(pb, shapeAt(pb).x);
  let c = place(pc, shapeAt(pc).x);
  var n = normalize(cross(b - a, c - a));
  if (dot(n, a) < 0.0) { n = -n; }
  var o: VOut;
  let w = toWorld(a);
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.wpos = w;
  o.nrm = normalize((u.model * vec4f(n, 0.0)).xyz);
  o.op = p;
  o.dv = fa;
  return o;
}

// ---- matte surface: wrapped light → 3-color ramp, colored terminator, cavities, fill, soft rim ----
@fragment fn fs_body(i: VOut) -> @location(0) vec4f {
  let m = u32(u.mode.x + 0.5);
  let gp = i.op * u.mat2.x;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let Nd = normalize(i.nrm);
  let Nsph = normalize((u.model * vec4f(i.op, 0.0)).xyz);
  let N = normalize(mix(Nd, Nsph, u.mat.y));
  let Vv = normalize(u.cam.xyz - i.wpos);
  let L = normalize(u.lightDir.xyz);
  let wrap = u.lightDir.w;
  let env = u.audio.x;
  let dif = matteDiffuse(N, L, Vv, u.mat.x, wrap);

  // speaking-sign coordinates: the face plane that looks at the viewer. "Inside" adds parallax, as if the sign
  // were drawn on a plane deeper in her body (each eye sees it from its own place → it reads as inside in VR)
  let gur = normalize(cross(u.vup.xyz, u.vdir.xyz) + vec3f(1e-5, 0.0, 0.0));
  let guu = cross(u.vdir.xyz, gur);
  let inside = u.gly.y > 0.5 && u.gly.y < 1.5;
  let mo = mat3x3f(u.model[0].xyz, u.model[1].xyz, u.model[2].xyz);
  let eo = transpose(mo) * Vv;
  let gdepth = select(0.0, u.gly3.x, inside);
  let guv = (vec2f(dot(i.op, gur), dot(i.op, guu)) - vec2f(dot(eo, gur), dot(eo, guu)) * gdepth) / max(u.gly.z, 0.05);
  let gaa = max(fwidth(guv.x), fwidth(guv.y)) * 0.9 + select(0.0, u.gly3.y, inside);

  var cSh = mix(u.cShadow.rgb, u.cMid.rgb, u.mat.z);
  var cTe = u.cTerm.rgb;
  var cBand = vec3f(0.0);
  var bandAmt = 0.0;
  if (m == 2u) {
    // B: the shadows take the color of the voice
    let w = clamp(i.dv.y * 0.5 + 0.5, 0.0, 1.0);
    let lo = u.audio.y * (1.0 - w) + 1e-3;
    let hi = u.audio.w * w + 1e-3;
    let mi = u.audio.z * 0.8 + 1e-3;
    cBand = (u.cLow.rgb * lo + u.cMidB.rgb * mi + u.cHigh.rgb * hi) / (lo + mi + hi);
    bandAmt = u.vb2.y * clamp((u.audio.y + u.audio.z + u.audio.w) * 0.8, 0.0, 1.0);
    cSh = mix(cSh, cBand, bandAmt);
    cTe = mix(cTe, cBand, bandAmt * 0.8);
  }
  var c = mix(cSh, u.cMid.rgb, smoothstep(0.0, u.ramp.x, dif));
  c = mix(c, u.cLight.rgb, smoothstep(u.ramp.x, 1.0, dif));
  let tw = max(u.ramp.z, 0.01);
  let tx = (dif - u.ramp.y) / tw;
  c = mix(c, cTe, exp(-tx * tx) * u.ramp.w);
  if (m == 2u) { c = mix(c, cBand, bandAmt * 0.2); }

  // cavities darker and colored, bumps lighter: makes the deformation readable from the front
  let dn = i.dv.x / max(u.shape.x * 1.6 + 0.02, 0.02);
  c = mix(c, cSh, clamp(-dn, 0.0, 1.0) * u.surf.x * 0.55);
  c = mix(c, u.cLight.rgb, clamp(dn, 0.0, 1.0) * u.surf.x * 0.2);

  // sky / ground fill (keeps the shadow side rich, never black)
  c = mix(c, mix(u.cAmbBot.rgb, u.cAmbTop.rgb, N.y * 0.5 + 0.5), u.surf.w);

  // satin sheen: broad, low, matte
  let H = normalize(L + Vv);
  c = mix(c, u.cLight.rgb, pow(max(dot(N, H), 0.0), 6.0) * u.surf2.x);
  c *= 1.0 + u.mat.w * grain3(gp) * gfade;

  // the voice lights her from inside, more on the side that faces you
  let front = pow(max(dot(i.op, u.vdir.xyz), 0.0), 2.0);
  var vt = env * u.surf2.z * (0.3 + 0.7 * front);
  if (m == 1u) { vt += max(i.dv.y, 0.0) * u.surf2.z * 0.9; }
  if (m == 3u) { vt += i.dv.y * u.surf2.z * 1.2; }
  c = mix(c, u.cVoice.rgb, clamp(vt, 0.0, 1.0));

  // the speaking sign, painted on the skin (it follows every bump) or under it
  if (u.gly.x > 0.5 && u.gly.x < 4.5 && (u.gly.y < 1.5 || u.gly.y > 2.5)) {
    let face = smoothstep(0.15, 0.45, dot(i.op, u.vdir.xyz));
    let relief = u.gly.y > 2.5;
    let ga = glyph(guv, select(gaa, max(gaa, u.gly4.y), relief)) * face * glyphAlpha() * select(select(1.0, 0.88, inside), 0.22, relief);
    var gcol = u.cGly.rgb * (0.8 + 0.2 * dif);
    if (inside) { gcol = mix(gcol, cSh, 0.18); }
    c = mix(c, gcol, clamp(ga, 0.0, 1.0));
  }

  // rim: interpolated, never added (adding clips to white on Quest)
  let r = pow(1.0 - clamp(dot(N, Vv), 0.0, 1.0), u.surf.y) * u.surf.z * (1.0 + u.surf2.w * env);
  let velvet = mix(vec3f(luma(c)), c, 0.6) * 1.12;
  c = mix(c, mix(u.cRim.rgb, velvet, u.mat2.y), clamp(r, 0.0, 1.0));

  // birth / farewell whiteness
  c = mix(c, u.cLight.rgb, u.anim.w);
  return vec4f(lin2srgb(c) + dither(i.pos.xy) * u.surf2.y / 255.0, 1.0);
}

// ---- Current: M_Alma (Unlit, Translucent, one sided). Fresnel on the UNDEFORMED normal, like Unreal ----
@fragment fn fs_legacy(i: VOut) -> @location(0) vec4f {
  let N = normalize(i.op);
  let Vv = normalize(u.cam.xyz - i.wpos);
  let ndv = clamp(dot(N, Vv), 0.0, 1.0);
  let f3 = 0.04 + 0.96 * pow(1.0 - ndv, max(u.lsurf.x, 0.01));
  let f8 = 0.04 + 0.96 * pow(1.0 - ndv, max(u.lgrad.w, 0.01));
  let pl = vec3f(-i.op.z, i.op.x, i.op.y) * 50.0 * (1.0 + i.dv.x);
  let GF = u.lgrad.y; let GS = u.lgrad.z; let T = u.ledge.w;
  let g = (sin(pl.x * GF + T * GS) + sin(pl.y * GF * 1.7 - T * GS * 0.8) + sin(pl.z * GF * 2.3 + T * GS * 1.6)) / 6.0 + 0.5;
  let base = mix(mix(u.lCore.rgb, u.lRim.rgb, f3), mix(u.lGradA.rgb, u.lGradB.rgb, g), u.lgrad.x) * u.lsurf.y;
  var em = mix(base, u.lEdge.rgb * u.ledge.x, f8);
  em *= (fract(dot(i.pos.xy, vec2f(0.7549, 0.5698))) - 0.5) * u.ledge.y + 1.0;
  let op = clamp(mix(u.lsurf.z, u.lsurf.w, f3) + f8 * u.ledge.x, 0.0, 1.0);
  return vec4f(lin2srgb(em), op);
}

// ---- halo: a soft disc / ring of colored air behind her (alpha blended, not additive) ----
struct HOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f };
@vertex fn vs_halo(@builtin(vertex_index) vi: u32) -> HOut {
  var c = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let uv = c[vi];
  let R = u.obj2.x;
  let size = R * u.halo.x * (1.0 + u.halo.z * u.audio.x * 0.12);
  let fwd = normalize(u.obj.xyz - u.cam.xyz);
  let center = u.obj.xyz + fwd * R * 1.5;
  let w = center + u.camR.xyz * uv.x * size + u.camU.xyz * uv.y * size;
  var o: HOut;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.uv = uv;
  return o;
}
@fragment fn fs_halo(i: HOut) -> @location(0) vec4f {
  let d = length(i.uv);
  let env = u.audio.x;
  let soft = max(u.halo.w, 0.05);
  let disc = exp(-d * d / (soft * soft));
  let rr = u.halo2.y * (1.0 + 0.1 * env * u.halo.z);
  let rx = (d - rr) / max(u.halo2.z * (1.0 + 0.6 * env * u.halo.z), 0.01);
  let ring = exp(-rx * rx);
  var a = mix(disc, ring, u.halo2.x);
  a *= u.halo.y * (1.0 + u.halo.z * env) * u.obj2.y * smoothstep(1.0, 0.8, d);
  return vec4f(lin2srgb(u.cHalo.rgb), clamp(a, 0.0, 1.0));
}

// ---- particles: analytic (no simulation state), like BP_AlmaAura_SC: everything in the vertex shader ----
// pt.z is a clock integrated on the CPU (speed x voice x thinking), so changing a speed never makes them jump.
struct MOut {
  @builtin(position) pos: vec4f,
  @location(0) uv: vec2f,
  @location(1) a: f32,
  @location(2) k: f32,
  @location(3) wpos: vec3f,
  @location(4) kind: f32,
};
fn rotAxis(v: vec3f, ax: vec3f, a: f32) -> vec3f {
  let c = cos(a); let s = sin(a);
  return v * c + cross(ax, v) * s + ax * dot(ax, v) * (1.0 - c);
}
// xyz: offset from her center in radius units (object space) / w: life (size or opacity factor)
fn particle(fi: f32, ck: f32) -> vec4f {
  let h1 = hash11(fi + 0.13); let h2 = hash11(fi * 1.7 + 3.1); let h3 = hash11(fi * 2.3 + 7.7); let h4 = hash11(fi * 3.1 + 1.9);
  let dir = normalize(vec3f(h1 * 2.0 - 1.0, h2 * 2.0 - 1.0, h3 * 2.0 - 1.0) + vec3f(1e-4, 0.0, 0.0));
  let t = u.cam.w;
  let env = u.audio.x;
  let lw = u.audio2.z;
  let tw = u.audio2.w;
  let md = u32(u.pt.x + 0.5);
  var pos = dir;
  var s = 0.0;
  // breath layer (also the quiet base of the voice shells)
  let bd = rotAxis(dir, normalize(vec3f(0.3, 1.0, 0.2)), ck * (0.35 + h4));
  let ph = fract(ck * 0.35 * (0.6 + h4) + h1);
  let breathPos = bd * mix(1.05 + u.mote.w * ph * (1.0 + env * 0.6), 1.08, lw * 0.5);
  let breathS = sin(ph * PI) * (0.25 + u.mote.z * env * 0.6 + u.audio2.y * 0.5);
  if (u.mote2.y > 0.5) {
    // the current aura: a shell 66-90 cm around a 50 cm body, slow twinkle
    pos = bd * (mix(u.mote2.z, u.mote2.w, h2) + 0.05 * sin(t * 0.7 + h1 * 20.0));
    s = (0.55 + 0.45 * sin(t * (0.6 + h3) + h4 * 30.0)) * (1.0 + 0.6 * env);
  } else if (md == 1u) {
    pos = breathPos; s = breathS;
  } else if (md == 2u) {
    // voice shells: every syllable releases a shell of particles that travels out, mostly toward you
    if (h4 < 0.2) {
      pos = breathPos; s = breathS * 0.6;
    } else {
      let rp = u.rip[u32(fi) % 8u];
      let V = u.vdir.xyz;
      let d2 = normalize(mix(dir, V, u.pt2.w * h2));
      pos = rotAxis(d2, V, rp.x * 0.5 * (h4 - 0.6)) * (1.03 + rp.x * u.pt3.x * (0.6 + 0.8 * h3));
      s = rp.y * exp(-rp.x * u.pt3.y) * smoothstep(0.0, 0.06, rp.x) * (0.7 + 0.5 * h1);
    }
  } else if (md == 3u) {
    // orbit swarm: three tilted rings of particles; thinking pulls them into one whirlpool
    let j = u32(h1 * 3.0) % 3u;
    var n = normalize(vec3f(0.35, 1.0, 0.1));
    if (j == 1u) { n = normalize(vec3f(-0.8, 0.55, 0.3)); }
    if (j == 2u) { n = normalize(vec3f(0.7, 0.45, -0.6)); }
    n = normalize(mix(n, vec3f(0.0, 1.0, 0.0), tw * 0.85));
    let e1 = normalize(cross(n, vec3f(0.31, 0.17, 0.93)));
    let e2 = cross(n, e1);
    let th = h2 * 6.2832 + ck * (0.6 + 0.8 * h3) * select(1.0, -1.0, j == 1u);
    var rr = u.pt3.z * (1.0 + (h4 - 0.5) * u.pt3.w) + env * u.mote.z * 0.08 * sin(th * 3.0 + t * 2.0);
    rr = mix(rr, 1.12, lw * 0.6);
    pos = (e1 * cos(th) + e2 * sin(th)) * rr + n * (h3 - 0.5) * u.pt3.w * 0.4;
    s = (0.6 + 0.4 * sin(t * (0.7 + h3) + h4 * 30.0)) * (0.55 + 0.45 * u.mote.z * env + u.audio2.y * 0.4);
  } else if (md == 4u) {
    // flow: each particle circles her around its own axis, like threads in a current
    let ax = normalize(vec3f(h3 * 2.0 - 1.0, h4 * 2.0 - 1.0, h1 * 2.0 - 1.0) + vec3f(0.0, 1e-3, 0.0));
    let dd = rotAxis(dir, ax, ck * (0.3 + h3));
    let rr = 1.08 + u.mote.w * 0.5 * (0.5 + 0.5 * sin(ck * 0.4 * (0.5 + h4) + h1 * 6.28)) + env * u.mote.z * 0.15 * h2;
    pos = dd * mix(rr, 1.07, lw * 0.5);
    s = (0.6 + 0.4 * sin(t * (0.5 + h3) + h4 * 20.0)) * (0.6 + 0.4 * u.mote.z * env);
  }
  s *= u.obj2.y;
  // entrance / exit choreography overrides
  let mm = u32(u.anim2.y + 0.5);
  let pr = u.anim2.z;
  if (mm == 1u) {
    let far = 1.0 + 3.2 * (0.35 + h2);
    let k = smoothstep(0.0, 1.0, clamp(pr * 1.15 - h3 * 0.15, 0.0, 1.0));
    pos = normalize(pos) * mix(far, 1.0 + 0.05 * h1, k);
    s = 1.2 * u.anim2.w * smoothstep(0.0, 0.2, pr);
  } else if (mm == 2u) {
    pos = normalize(pos) * (1.0 + pr * 3.0 * (0.35 + h2) + 0.05 * h1);
    s = 1.2 * u.anim2.w * (1.0 - pr);
  }
  return vec4f(pos, s);
}
@vertex fn vs_mote(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> MOut {
  var c = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let q = c[vi];
  let fi = f32(ii);
  let h3 = hash11(fi * 2.3 + 7.7); let h4 = hash11(fi * 3.1 + 1.9);
  let env = u.audio.x;
  let look = u32(u.pt.y + 0.5);
  let A = particle(fi, u.pt.z);
  let wA = u.obj.xyz + (u.model * vec4f(A.xyz * u.obj2.x, 0.0)).xyz;
  var sz = u.mote.x * (0.6 + 0.8 * h3) * (1.0 + 0.4 * env * u.mote.z);
  if (u.anim2.y > 0.5) { sz *= 1.8; }
  var w = wA;
  var uv = q;
  var a = u.mote.y * A.w;
  if (look == 2u) {
    // streak: a short silky thread from where it was to where it is
    let B = particle(fi, u.pt.z - u.pt.w);
    let wB = u.obj.xyz + (u.model * vec4f(B.xyz * u.obj2.x, 0.0)).xyz;
    var ax = wA - wB;
    if (dot(ax, ax) < 1e-10) { ax = u.camU.xyz * 1e-4; }
    let dA = normalize(ax);
    let toCam = normalize(u.cam.xyz - wA);
    let side = normalize(cross(dA, toCam) + vec3f(1e-5, 0.0, 0.0)) * sz * 0.6;
    let x = q.x * 0.5 + 0.5;
    w = mix(wB, wA, x) + side * q.y + dA * sz * (x - 0.5);
    uv = vec2f(x, q.y);
  } else {
    var rad = sz;
    if (look == 1u) { rad = sz * clamp(A.w, 0.0, 1.3); a = 1.0; }   // beads grow and shrink instead of fading
    w = wA + (u.camR.xyz * q.x + u.camU.xyz * q.y) * rad;
  }
  var o: MOut;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.uv = uv;
  o.a = a;
  o.k = h4;
  o.wpos = w;
  o.kind = 0.0;
  return o;
}
@fragment fn fs_mote(i: MOut) -> @location(0) vec4f {
  var s = 0.0;
  if (u32(u.pt.y + 0.5) == 2u) {
    s = (1.0 - smoothstep(0.3, 1.0, abs(i.uv.y))) * smoothstep(0.0, 0.9, i.uv.x);
  } else {
    s = smoothstep(1.0, 0.0, length(i.uv));
    s = s * s;
  }
  let col = mix(u.cMote.rgb, u.cMote2.rgb, i.k);
  return vec4f(lin2srgb(col), clamp(i.a * s, 0.0, 1.0));
}

// ---- matte shading shared by beads, moons and orbits (same light ramp as her body) ----
fn matteShade(N: vec3f, wpos: vec3f, cL: vec3f, cM: vec3f, cS: vec3f) -> vec3f {
  let Vv = normalize(u.cam.xyz - wpos);
  let L = normalize(u.lightDir.xyz);
  let wrap = u.lightDir.w;
  let dif = clamp((dot(N, L) + wrap) / (1.0 + wrap), 0.0, 1.0);
  var c = mix(cS, cM, smoothstep(0.0, u.ramp.x, dif));
  c = mix(c, cL, smoothstep(u.ramp.x, 1.0, dif));
  c = mix(c, mix(u.cAmbBot.rgb, u.cAmbTop.rgb, N.y * 0.5 + 0.5), u.surf.w * 0.7);
  let r = pow(1.0 - clamp(dot(N, Vv), 0.0, 1.0), u.surf.y) * u.surf.z * 0.6;
  return mix(c, u.cRim.rgb, clamp(r, 0.0, 1.0));
}
// matte beads (particles and moons): a sphere impostor, opaque with alpha-to-coverage (MSAA), lit like her
@fragment fn fs_bead(i: MOut) -> @location(0) vec4f {
  let r2 = dot(i.uv, i.uv);
  let nz = sqrt(max(1.0 - r2, 0.0));
  let back = normalize(cross(u.camR.xyz, u.camU.xyz));
  let N = normalize(u.camR.xyz * i.uv.x + u.camU.xyz * i.uv.y + back * nz);
  var cL = u.cMote.rgb;
  var cS = u.cMote2.rgb;
  var cM = mix(cL, cS, 0.45);
  if (i.kind > 0.5) {
    cL = mix(u.cGly.rgb, u.cLight.rgb, 0.55);
    cS = mix(u.cGly.rgb * 0.55, u.cShadow.rgb * 0.6, 0.35);
    cM = u.cGly.rgb;
  }
  let col = matteShade(N, i.wpos, cL, cM, cS);
  return vec4f(lin2srgb(col), 1.0 - smoothstep(0.86, 1.0, sqrt(r2)));
}

// ---- 3D sign / moons: three small matte spheres. Idle they orbit above her; speaking they come to the front and
// bounce with lows, mids and highs; thinking they circle around her (passing behind her); listening they wait close ----
fn faceFrame() -> mat3x3f {
  let Vw = normalize(u.head.xyz - u.obj.xyz);
  let rg = normalize(cross(vec3f(0.0, 1.0, 0.0), Vw) + vec3f(1e-5, 0.0, 0.0));
  return mat3x3f(rg, cross(Vw, rg), Vw);   // right, up, toward the viewer
}
@vertex fn vs_moon(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> MOut {
  var c = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let q = c[vi];
  let F = faceFrame();
  let rg = F[0]; let up = F[1]; let Vw = F[2];
  let k = f32(ii);
  let R = u.obj.w;
  let ctr = u.obj.xyz;
  let t = u.gband2.z;
  let ws = u.gband2.y; let wl = u.audio2.z; let wt = u.audio2.w;
  let sw = ws * u.gly2.z;
  var bands = array<f32, 3>(0.5 * (u.gband.x + u.gband.y), u.gband.z, 0.5 * (u.gband.w + u.gband2.x));
  let bk = bands[ii];
  let pS = ctr + Vw * R * 1.42 + rg * (k - 1.0) * R * 0.44 + up * R * (0.02 + 0.3 * sw * bk);
  let pL = ctr + Vw * R * 1.3 + rg * (k - 1.0) * R * 0.3 + up * R * 0.05 * sin(t * 1.7 + k);
  let aT = t * 3.0 + k * 2.094;
  let pT = ctr + R * 1.45 * (rg * cos(aT) + normalize(Vw * 0.92 + up * 0.38) * sin(aT));
  let aI = t * 0.35 + k * 2.094;
  let pI = ctr + R * (1.5 * (rg * cos(aI) + Vw * sin(aI) * 0.8) + up * (0.6 + 0.06 * sin(t * 0.8 + k)));
  let wi = max(0.0, 1.0 - ws - wl - wt);
  let p = (pS * ws + pL * wl + pT * wt + pI * wi) / (ws + wl + wt + wi + 1e-4);
  let rad = R * u.gly.w * 1.5 * (1.0 + 0.7 * sw * bk) * (1.0 + 0.15 * wl * sin(t * 1.7)) * u.obj2.y;
  let w = p + (u.camR.xyz * q.x + u.camU.xyz * q.y) * rad;
  var o: MOut;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.uv = q;
  o.a = 1.0;
  o.k = 0.0;
  o.wpos = w;
  o.kind = 1.0;
  return o;
}

// ---- 3D sign / orbits: three thin matte rings around her. The voice runs along them as a wave;
// thinking spins them like a gyroscope; listening draws them in close ----
const OSEG = 192u;
const OSIDE = 6u;
fn ringPt(k: u32, phi: f32) -> vec3f {
  let F = faceFrame();
  let rg = F[0]; let up = F[1]; let Vw = F[2];
  let R = u.obj.w;
  let t = u.gband2.z;
  let sw = u.gband2.y * u.gly2.z; let lw = u.audio2.z; let tw = u.audio2.w;
  let fk = f32(k);
  var n = normalize(up * 0.95 + Vw * 0.3);
  var bk = 0.5 * (u.gband.x + u.gband.y);
  if (k == 1u) { n = normalize(rg * 0.85 + up * 0.4 + Vw * 0.2); bk = u.gband.z; }
  if (k == 2u) { n = normalize(-rg * 0.85 + up * 0.4 + Vw * 0.2); bk = 0.5 * (u.gband.w + u.gband2.x); }
  n = rotAxis(n, up, t * (0.12 + 1.4 * tw) + fk * 0.7);
  let e1 = normalize(cross(n, Vw + rg * 0.013));
  let e2 = cross(n, e1);
  let ph = phi + t * (0.25 + 2.6 * tw) * select(1.0, -1.0, k == 1u);
  let r = R * (1.3 + 0.1 * fk) * (1.0 - 0.16 * lw);
  let dr = R * (0.13 * sw * bk * sin(phi * (3.0 + 2.0 * fk) + t * (2.0 + fk)) + 0.06 * sw * u.gband2.x * sin(phi * (9.0 + 2.0 * fk) - t * 4.0) + 0.012 * sin(phi * 2.0 + t * 0.5));
  let dn = R * 0.08 * sw * bk * sin(phi * (2.0 + fk) - t * 3.0);
  return u.obj.xyz + (e1 * cos(ph) + e2 * sin(ph)) * (r + dr) + n * dn;
}
struct TOut { @builtin(position) pos: vec4f, @location(0) wpos: vec3f, @location(1) nrm: vec3f };
@vertex fn vs_orbit(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> TOut {
  var cu = array<vec2f, 6>(vec2f(0.0, 0.0), vec2f(1.0, 0.0), vec2f(1.0, 1.0), vec2f(0.0, 0.0), vec2f(1.0, 1.0), vec2f(0.0, 1.0));
  let quad = vi / 6u;
  let cc = cu[vi % 6u];
  let phi = (f32(quad / OSIDE) + cc.x) / f32(OSEG) * 2.0 * PI;
  let psi = (f32(quad % OSIDE) + cc.y) / f32(OSIDE) * 2.0 * PI;
  let P = ringPt(ii, phi);
  let T = normalize(ringPt(ii, phi + 0.01) - P);
  let rad = P - u.obj.xyz;
  let N1 = normalize(rad - T * dot(rad, T));
  let N2 = cross(T, N1);
  let nrm = N1 * cos(psi) + N2 * sin(psi);
  let awake = max(max(u.gband2.y, u.audio2.z), u.audio2.w);
  var bk = 0.5 * (u.gband.x + u.gband.y);
  if (ii == 1u) { bk = u.gband.z; }
  if (ii == 2u) { bk = 0.5 * (u.gband.w + u.gband2.x); }
  let tube = u.obj.w * u.gly.w * 0.22 * mix(0.6, 1.0, awake) * (1.0 + 0.6 * u.gband2.y * u.gly2.z * bk) * u.obj2.y;
  let w = P + nrm * tube;
  var o: TOut;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.wpos = w;
  o.nrm = nrm;
  return o;
}
@fragment fn fs_tube(i: TOut) -> @location(0) vec4f {
  let cL = mix(u.cGly.rgb, u.cLight.rgb, 0.55);
  let cS = mix(u.cGly.rgb * 0.55, u.cShadow.rgb * 0.6, 0.35);
  let col = matteShade(normalize(i.nrm), i.wpos, cL, u.cGly.rgb, cS);
  return vec4f(lin2srgb(col) + dither(i.pos.xy) / 255.0, 1.0);
}

// ---- the speaking sign floating just in front of her, facing the viewer ----
struct GOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f };
@vertex fn vs_glyph(@builtin(vertex_index) vi: u32) -> GOut {
  var c = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let uv = c[vi] * 1.45;
  let R = u.obj.w;
  let fwd = normalize(u.head.xyz - u.obj.xyz);
  let center = u.obj.xyz + fwd * R * (1.0 + u.gly3.z);
  let s = R * u.gly.z;
  let w = center + (u.camR.xyz * uv.x + u.camU.xyz * uv.y) * s;
  var o: GOut;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.uv = uv;
  return o;
}
@fragment fn fs_glyph(i: GOut) -> @location(0) vec4f {
  let aa = max(fwidth(i.uv.x), fwidth(i.uv.y)) * 0.9;
  let a = glyph(i.uv, aa) * glyphAlpha() * u.obj2.y;
  return vec4f(lin2srgb(u.cGly.rgb), clamp(a, 0.0, 1.0));
}

// ---- the void: vertical gradient + colored air around her (Turrell) ----
struct BOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_bg(@builtin(vertex_index) vi: u32) -> BOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: BOut;
  o.pos = vec4f(c[vi], 0.0, 1.0);
  o.ndc = c[vi];
  return o;
}
@fragment fn fs_bg(i: BOut) -> @location(0) vec4f {
  let y = i.ndc.y * 0.5 + 0.5;
  var c = mix(u.cBgBot.rgb, u.cBgTop.rgb, smoothstep(0.0, 1.0, y));
  let dd = (i.ndc - u.almaScreen.xy) * vec2f(u.bg.z, 1.0);
  let rad = max(u.almaScreen.z * u.bg.y, 0.02);
  let g = exp(-dot(dd, dd) / (rad * rad)) * u.bg.x * (1.0 + u.bg.w * u.audio.x) * u.obj2.y;
  c = mix(c, u.cBgGlow.rgb, clamp(g, 0.0, 1.0));
  return vec4f(lin2srgb(c) + dither(i.pos.xy) / 255.0, 1.0);
}
`;
}
