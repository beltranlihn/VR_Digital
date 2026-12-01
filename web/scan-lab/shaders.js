// shaders.js — Scan Lab WGSL. The platform (matte, the family's colors), the milky plane with the two hands
// drawn by a 2D distance field (crisp at any distance: in Unreal the same SDF goes in the material), the scan
// light under the plane, the light ribbon in the joint, and the rings of light that leave the edge.

import { MATTE_WGSL } from '../alma-lab/matte.js';

export const UNIFORMS = [
  ['viewProj', 'm4'], ['model', 'm4'],
  ['cam', 'v4'],      // xyz camera, w time
  ['lightDir', 'v4'], // xyz, w wrap
  ['mat', 'v4'],      // roughness, grain, grain scale (per cm), velvet
  ['sFace', 'v4'], ['sBand', 'v4'], ['sJoint', 'v4'], ['sBase', 'v4'], ['sShadow', 'v4'], ['sLam', 'v4'], ['sWell', 'v4'],
  ['cLight', 'v4'],   // the light (ribbon, rings, hand lines)
  ['cScan', 'v4'],    // the scan light under the plane
  ['tray', 'v4'],     // tray step distance to the outline (cm), hairline distance (cm), hairline half width (cm), ribbon half width (cm)
  ['tray2', 'v4'],    // glow under the plane at rest, shade inside the step, hand outer line distance (cm), hand outer line strength
  ['st3', 'v4'],      // the plane sinks (cm, now), glow when the hands are on, light from the step's edge, scan visibility (fades out)
  ['hq', 'a4:6'],     // assembly, per half-piece (base L/R, side back/front, frame L/R): rotation (quaternion)
  ['ho', 'a4:6'],     // ... offset (cm), scale
  ['hp', 'a4:6'],     // ... pivot (cm)
  ['pg', 'v4'],       // the plane grows like the panel's window: disc radius (cm), pill half length (cm), corners fill 0..1, shown 0..1
  ['apr', 'v4'],      // assembly: -, outline center z (cm), hands drawn 0..1, lights on 0..1
  ['htex', 'v4'],     // hand SDF texture: origin column, origin row, cm per texel, -
  ['htex2', 'v4'],    // hand SDF texture: width, height (texels)
  ['hand', 'v4'],     // hand scale, spacing (cm), inward turn (rad), forward (cm)
  ['hand2', 'v4'],    // well look, line half width (cm), line at rest, line lit
  ['st', 'v4'],       // wake 0..1, scan progress 0..1, done 0..1, hand lines lit beyond this z (cm)
  ['st2', 'v4'],      // scan bar z (cm), bar width (cm), flash, ribbon level
  ['ring', 'v4'],     // speed (cm/s), width (cm), alpha, fade (s)
  ['rg', 'a4:8'],     // rings: age (s), strength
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
@group(0) @binding(1) var handTex: texture_2d<f32>;
@group(0) @binding(2) var handSmp: sampler;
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

// ---- the hands: a signed distance texture (cm) made from a real hand mesh posed open (right hand, palm down,
// fingers toward row 0). The left hand is its mirror.
fn rot2(p: vec2f, a: f32) -> vec2f { let c = cos(a); let s = sin(a); return vec2f(c * p.x - s * p.y, s * p.x + c * p.y); }
fn sdHandTex(q: vec2f) -> f32 {   // q: hand-local cm (x right, y toward the fingers)
  let px = vec2f(u.htex.x + q.x / u.htex.z, u.htex.y - q.y / u.htex.z);
  let uv = (px + vec2f(0.5)) / u.htex2.xy;
  let v = textureSampleLevel(handTex, handSmp, clamp(uv, vec2f(0.0), vec2f(1.0)), 0.0).r;
  let outside = max(max(-uv.x, uv.x - 1.0), max(-uv.y, uv.y - 1.0));
  return select(v, 3.0, outside > 0.0);
}
fn sdHands(xz: vec2f) -> f32 {
  let sc = u.hand.x;
  let hs = u.hand.y * 0.5;
  let qR = vec2f(xz.x - hs, u.hand.w - xz.y);
  let qL = vec2f(-(xz.x + hs), u.hand.w - xz.y);
  let dR = sdHandTex(rot2(qR, -u.hand.z) / sc) * sc;
  let dL = sdHandTex(rot2(qL, -u.hand.z) / sc) * sc;
  return min(dR, dL);
}

// ---- the platform
struct SOut {
  @builtin(position) pos: vec4f,
  @location(0) wpos: vec3f,
  @location(1) nrm: vec3f,
  @location(2) lp: vec3f,
  @location(3) kind: f32,
  @location(4) d: f32,
  @location(5) grp: vec3f,     // which piece (a point on a circle: cos, sin) + is it in its place
};
fn qrot(q: vec4f, v: vec3f) -> vec3f { let t = 2.0 * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
// the distance from the center to a pill (segment ±hx, radius rr) along a direction
fn pillDist(d: vec2f, rr: f32, hx: f32) -> f32 {
  let t1 = rr / max(abs(d.y), 1e-4);
  if (abs(t1 * d.x) <= hx) { return t1; }
  let e = vec2f(sign(d.x) * hx, 0.0);
  let de = dot(d, e);
  return de + sqrt(max(de * de - dot(e, e) + rr * rr, 0.0));
}
@vertex fn vs_plat(@location(0) p: vec3f, @location(1) n: vec3f, @location(2) at: vec2f, @location(3) a2: vec2f) -> SOut {
  var o: SOut;
  // the plane sinks under your hands (the step wall stretches; the face and edge stay)
  var q = p;
  var nn = n;
  let top = 1.0 - smoothstep(0.3, 0.7, at.x);
  q.y -= u.st3.x * top * smoothstep(u.tray.x - 0.05, u.tray.x + 0.1, at.y);
  // ASSEMBLY, the family's way. The base, the side and the frame come in HALVES, each from its own side, turning,
  // and lock together (like the sensor and the controller); the plane is born like the panel's window:
  // a drop, a disc, a pill whose round ends roll out, then the corners fill. Nothing is stretched.
  let cz = u.apr.y;
  var h = -1;
  if (at.x > 2.5) { h = select(1, 0, p.x < 0.0); }                          // the base: left / right
  else if (at.x > 0.5) { h = select(3, 2, p.z < cz); }                      // the edge and side: back / front
  else if (at.y < u.tray.x - 0.03) { h = select(5, 4, p.x < 0.0); }         // the frame: left / right
  // a triangle that joins two pieces is cut while either of them is not in its place (otherwise it would stretch
  // between them like a membrane); the piece id is a point on a circle so a mixed triangle interpolates inside it
  let gi = select(6.0, f32(h), h >= 0);
  var seated = step(0.9999, u.pg.z);
  if (h >= 0) {
    let k = u32(h);
    let rq = u.hq[k];
    let ho = u.ho[k];
    let hp = u.hp[k].xyz;
    q = hp + qrot(rq, (q - hp) * ho.w) + ho.xyz;
    nn = qrot(rq, nn);
    seated = u.hp[k].w;
  } else {
    // the plane: what is not born yet waits on the growing front (zero area), the rest is already in its place
    let v = vec2f(q.x, q.z - cz);
    let L = length(v);
    if (a2.x > 1e-4 && L > 1e-4) {
      let dir = v / L;
      let B = L / a2.x;
      let F = mix(min(pillDist(dir, u.pg.x, u.pg.y), B), B, u.pg.z);
      let Lp = min(L, F);
      q.x = dir.x * Lp; q.z = cz + dir.y * Lp;
    }
    q.y -= (1.0 - u.pg.w) * 0.8;
  }
  let w = (u.model * vec4f(q * 0.01, 1.0)).xyz;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.wpos = w;
  o.nrm = normalize((u.model * vec4f(nn, 0.0)).xyz);
  o.lp = p;
  o.kind = at.x;
  o.d = at.y;
  let ga = gi * 0.8975979;                       // 2π / 7
  o.grp = vec3f(cos(ga), sin(ga), seated);
  return o;
}
@fragment fn fs_plat(i: SOut, @builtin(front_facing) ff: bool) -> @location(0) vec4f {
  if (length(i.grp.xy) < 0.9995 && i.grp.z < 0.9999) { discard; }
  let xz = i.lp.xz;
  let gp = i.lp * u.mat.z;
  let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let d = i.d;                                   // cm to the outline (face rows)
  let daa = max(fwidth(d), 0.003);
  let hd = sdHands(xz);
  let haa = max(fwidth(hd), 0.003);
  let isTop = 1.0 - smoothstep(0.3, 0.7, i.kind);
  let inTray = isTop * smoothstep(u.tray.x - daa, u.tray.x + daa, d);
  let inH = inTray * (1.0 - smoothstep(-haa, haa, hd));
  // the hands are shallow impressions: a soft bevel along their outline
  var N = normalize(i.nrm);
  if (inTray > 0.0) {
    let e = 0.06;
    let gx = (sdHands(xz + vec2f(e, 0.0)) - hd) / e;
    let gz = (sdHands(xz + vec2f(0.0, e)) - hd) / e;
    let bev = exp(-(hd * hd) / 0.06) * u.hand2.x * inTray;
    let up = (u.model * vec4f(0.0, 1.0, 0.0, 0.0)).xyz;
    let tx = (u.model * vec4f(1.0, 0.0, 0.0, 0.0)).xyz;
    let tz = (u.model * vec4f(0.0, 0.0, 1.0, 0.0)).xyz;
    N = normalize(N - (tx * gx + tz * gz) * bev * 0.35);
  }
  let V = normalize(u.cam.xyz - i.wpos);
  let L = normalize(u.lightDir.xyz);
  let dif = matteDiffuse(N, L, V, u.mat.x, u.lightDir.w);
  // the pieces
  var base = u.sFace.rgb;
  base = mix(base, u.sBand.rgb, smoothstep(0.5, 1.0, i.kind) * (1.0 - smoothstep(1.5, 2.0, i.kind)));
  let jk = 1.0 - smoothstep(0.3, 0.7, abs(i.kind - 2.0));
  base = mix(base, u.sJoint.rgb, jk);
  base = mix(base, u.sBase.rgb, smoothstep(2.4, 2.9, i.kind));
  base = mix(base, u.sLam.rgb, inTray);
  base = mix(base, u.sWell.rgb, inH * u.apr.z);
  let hemi = mix(0.82, 1.0, N.y * 0.5 + 0.5);
  var c = base * mix(u.sShadow.rgb, vec3f(1.0), dif) * hemi;
  // soft shade inside the tray, along its step
  c *= 1.0 - u.tray2.y * inTray * exp(-max(d - u.tray.x, 0.0) / 0.35) * (1.0 - u.st.x * 0.7);
  c *= 1.0 + u.mat.y * grain3(gp) * gfade;
  // the light under the plane: a glow when the hands arrive, and the scan bar
  let wake = u.st.x;
  let bar = exp(-pow((xz.y - u.st2.x) / max(u.st2.y, 0.05), 2.0)) * step(0.001, u.st.y) * (1.0 - u.st.z) * u.st3.w;
  // lit from below when the hands are on, and the light comes in from the step's edge
  // (all of it lives on the plane itself, down where it sinks: from the foot of the step inward, never on the step's top)
  let dFoot = u.tray.x + 0.1;
  let onPlane = isTop * smoothstep(dFoot - 0.05, dFoot + 0.02, d);
  let edgeLight = exp(-max(d - dFoot, 0.0) / 0.9) * u.st3.z;
  let under = onPlane * clamp(u.tray2.x * u.apr.w + wake * (u.st3.y + edgeLight) + bar * 0.7 + u.st.z * 0.06 + u.st2.z * 0.45, 0.0, 1.0);
  c = mix(c, u.cScan.rgb, under * (1.0 - inH * 0.35));
  // the hairline on the face, parallel to the edge
  let hl = isTop * (1.0 - smoothstep(u.tray.z - daa, u.tray.z + daa, abs(d - u.tray.y)));
  c = mix(c, u.sJoint.rgb * mix(u.sShadow.rgb, vec3f(1.0), dif), hl * 0.75);
  // the tray step carries the ribbon of light (a fine dark line at rest)
  let rb = isTop * (1.0 - smoothstep(u.tray.w - daa, u.tray.w + daa, abs(d - dFoot - u.tray.w * 0.5)));
  c = mix(c, mix(u.sJoint.rgb * 0.9, u.cLight.rgb, clamp(u.st2.w * 1.1 * u.apr.w, 0.0, 1.0)), rb);
  // the hand lines: quiet at rest, lit as the scan passes, with a second fine line outside
  let scanned = max(u.st.z, smoothstep(u.st.w - 0.4, u.st.w + 0.4, xz.y)) * u.st3.w;
  let lineLit = mix(u.hand2.z, u.hand2.w, max(scanned, wake * 0.35));
  // the hands are drawn from the wrist to the fingertips when the platform appears
  let drawn = smoothstep(-0.05, 0.05, u.apr.z * 1.15 - (u.hand.w - xz.y + 8.0) / 22.0);
  let hl1 = inTray * drawn * (1.0 - smoothstep(u.hand2.y - haa, u.hand2.y + haa, abs(hd)));
  let hl2 = inTray * drawn * (1.0 - smoothstep(u.hand2.y * 0.6 - haa, u.hand2.y * 0.6 + haa, abs(hd - u.tray2.z))) * u.tray2.w;
  let lineCol = mix(u.sJoint.rgb, u.cLight.rgb, clamp(lineLit, 0.0, 1.0));
  c = mix(c, lineCol, hl1 * clamp(0.5 + lineLit, 0.0, 1.0));
  c = mix(c, lineCol, hl2 * clamp(0.35 + lineLit * 0.6, 0.0, 1.0));
  let halo = inTray * exp(-abs(hd) / 0.35) * clamp(lineLit - u.hand2.z, 0.0, 1.0) * 0.45;
  c = mix(c, u.cLight.rgb, halo);
  let r = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.0) * u.mat.w;
  c = mix(c, mix(vec3f(luma(c)), c, 0.6) * 1.08, clamp(r, 0.0, 1.0));
  // while it assembles, the inside of a half (its cut) reads as the family's dark gap
  if (ff) { c = vec3f(0.027, 0.034, 0.058) * (0.6 + 0.4 * dif); }      // (the mesh winds clockwise: front_facing = the inside)
  return vec4f(lin2srgb(c) + dither(i.pos.xy) / 255.0, 1.0);
}

// ---- the rings of light leaving the edge (premultiplied, additive-ish)
struct ROut { @builtin(position) pos: vec4f, @location(0) r: f32 };
@vertex fn vs_ring(@location(0) p: vec4f) -> ROut {
  var o: ROut;
  let w = (u.model * vec4f(vec3f(p.x, p.y - u.st3.x, p.z) * 0.01, 1.0)).xyz;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.r = p.w;
  return o;
}
@fragment fn fs_ring(i: ROut) -> @location(0) vec4f {
  var a = 0.0;
  for (var k = 0u; k < 8u; k++) {
    let g = u.rg[k];
    if (g.y > 0.0) {
      let front = g.x * u.ring.x;
      let x = (i.r - front) / max(u.ring.y, 0.02);
      a += g.y * exp(-x * x) * exp(-g.x / max(u.ring.w, 0.05)) * smoothstep(0.0, 0.15, g.x);
    }
  }
  a = clamp(a * u.ring.z, 0.0, 1.0);
  return vec4f(u.cLight.rgb * a, a);
}

// ---- background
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
