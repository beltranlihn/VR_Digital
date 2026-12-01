// shaders.js — Hall Lab WGSL. A WHITE, COOL room, unlit (no lamps): the light comes from the oculus (a fixed, baked-like
// term) and the room is bathed in it. The joints are drawn like on the objects: rings given as arc length along the
// profile, meridians per piece (staggered by row if asked), leaving the door free. Set-in parts are pale blue (the
// objects' line of shadow), light lines glow and wash the surface around them. The base (it appears and leaves) and the
// portal (it assembles by pieces at the end) share the same light. The beam is a soft volume. Walking into the portal,
// everything fades to white.
export const UNIFORMS = [
  ['viewProj', 'm4'],
  ['cam', 'v4'],      // eye (m), time
  ['room', 'v4'],     // R, sky disc height, sky disc radius, beam radius
  ['room2', 'v4'],    // door radius, door center height, door free band, version (0..3)
  ['merid', 'v4'],    // meridians: floor, wall, vault, floor meridians start at r
  ['mer2', 'v4'],     // stagger by row (0/1), ring count, glow count, plate variation
  ['jnt', 'v4'],      // joint half width (m), strength, -, -
  ['rings', 'a4:8'],  // ring joints: arc length along the profile (m), 32 values
  ['ringN', 'a4:9'],  // plates per band (band i = before ring i): 0 none, 1 a disc/annulus, N plates around
  ['plate', 'v4'],    // rounded plates on (0/1), half gap (m), corner radius (m), gap fill
  ['glows', 'v4'],    // light lines: arc length (m), 4 values
  ['glowP', 'v4'],    // wash amount, wash spread (m), line intensity, -
  ['light', 'v4'],    // ambient, sky gain, floor pool, beam density
  ['vol', 'v4'],      // aoStr, hemiStr, base contact shadow, -
  ['col', 'a4:16'],   // floor, wall, vault, rim, reveal, glass, sky, beam, joint, tint, base, outside, portal: face, canto, back, throat
  ['col2', 'a4:8'],   // portal: bowl center, bowl rim, glow, joint · set-in (pale) · light line · mote · haze
  ['camR', 'v4'],     // camera right (world)
  ['camU', 'v4'],     // camera up (world)
  ['screen', 'v4'],   // width, height (px), focal length (px), -
  ['mote', 'v4'],     // opacity, size (m), drift speed, rise (m/s)
  ['mote2', 'v4'],    // beam glow x, bokeh (close motes out of focus), -, -
  ['haze', 'v4'],     // amount, distance (m), -, -
  ['ent', 'v4'],      // entrance: face plane z, door leaf slide (m), body length L, pill radius
  ['ent2', 'v4'],     // door radius, door center y, pieces around the door, plates along the body
  ['ent3', 'v4'],     // title: left x, top y, width, height (m)
  ['ent4', 'v4'],     // title strength, pool intensity, pool spread (m), key strength
  ['col3', 'a4:4'],   // title, ground, -, -
  ['anim', 'v4'],     // base shown 0..1 (back curves inside), portal bowl shown 0..1, bowl light, fade to white
  ['portal', 'v4'],   // portal center x, y, z (m), pieces
  ['portal2', 'v4'],  // portal turn (rad), -, -, -
  ['room3', 'v4'],    // the bench's seat height (B; 0 = none), its edge line (arc length s; < 0 none), -, -
  ['pseg', 'a4:3'],   // portal frame pieces: progress 0..1 (12 values)
  ['pgeo', 'v4'],     // portal: opening radius, outer radius, frame width, joint z (negative)
  ['pbowl', 'v4'],    // portal: bowl gradient power, grazing darkening, cut half width (m), side joint half width (m)
  ['baseA', 'v4'],    // the base's loop: ring turn (rad), plate tilt (rad), where the tilt points (rad), plate height (m)
  ['baseB', 'v4'],    // ring pieces, joint turn (rad), joint half width (m), nest radius (m)
  ['baseC', 'v4'],    // plate radius (m), plate ring joint radius (m), design (0 classic, 1 layers), disc radius (m)
  // Alma (web/alma-lab, Beltrán's preset of 21-11: the matte skin), floating over the base
  ['alma', 'v4'],     // center (m), radius (m)
  ['almaS', 'v4'],    // deformation, lobe frequency, time x speed, detail octave
  ['almaL', 'v4'],    // light direction (xyz), wrap
  ['almaR', 'v4'],    // mid tone position, terminator position, terminator width, terminator strength
  ['almaR2', 'v4'],   // rim power, rim strength, fill amount, -
  ['almaC', 'a4:7'],  // light, mid, shadow, terminator, rim, sky fill, ground fill
  // the hand-scan platform (ParaImportar/PlataformaEscaneo, its material M_ScanPlat_SC at rest), in front of the seat
  ['scanP', 'v4'],    // position (m), tilt (rad)
  ['scan2', 'v4'],    // -, trayD (cm), dFoot (cm), -
  ['scanC', 'a4:8'],  // face, band, joint, base, plane, hands, shadow, light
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
@group(0) @binding(1) var titleTex: texture_2d<f32>;
@group(0) @binding(2) var titleSamp: sampler;
@group(0) @binding(3) var handTex: texture_2d<f32>;
const PI = 3.14159265;
fn lin2srgb(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}
fn hash12(p: vec2f) -> f32 { var p3 = fract(vec3f(p.x, p.y, p.x) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
fn back(p: f32, k: f32) -> f32 { if (p <= 0.0) { return 0.0; } let q = p - 1.0; return 1.0 + (k + 1.0) * q * q * q + k * q * q; }
fn pseg(k: u32) -> f32 { return u.pseg[k / 4u][k % 4u]; }
fn rotX(v: vec3f, a: f32) -> vec3f { let c = cos(a); let s = sin(a); return vec3f(v.x, c * v.y - s * v.z, s * v.y + c * v.z); }
// Alma's skin: slow lobes (six travelling waves) and a finer octave
fn almaWaves(p: vec3f, f: f32, t: f32) -> f32 {
  var w = sin(dot(p, vec3f(0.577, 0.577, 0.577)) * f + t);
  w += sin(dot(p, vec3f(-0.577, 0.577, -0.577)) * f * 1.13 - t * 0.83 + 1.3);
  w += sin(dot(p, vec3f(0.707, -0.707, 0.0)) * f * 0.91 + t * 0.71 + 2.1);
  w += sin(dot(p, vec3f(0.0, 0.707, 0.707)) * f * 1.07 - t * 1.17 + 0.4);
  w += sin(dot(p, vec3f(-0.8, 0.0, 0.6)) * f * 0.97 + t * 0.61 + 3.3);
  w += sin(dot(p, vec3f(0.110, -0.770, -0.628)) * f * 0.89 - t * 0.97 + 2.7);
  return w / 3.0;
}
fn almaShape(p: vec3f) -> f32 {
  let t = u.almaS.z;
  let q = p + 0.05 * sin(p.yzx * 2.1 + vec3f(t * 0.7, t * 0.53, t * 0.61));
  return (almaWaves(q, u.almaS.y, t) + u.almaS.w * almaWaves(q * 2.3 + vec3f(1.7), u.almaS.y, t * 1.6)) * u.almaS.x * 0.5;
}
fn rotY(v: vec3f, a: f32) -> vec3f { let c = cos(a); let s = sin(a); return vec3f(c * v.x + s * v.z, v.y, -s * v.x + c * v.z); }
// the base's plate: tilted by baseA.y, the tilt pointing to baseA.z (it goes around without spinning)
fn plateTilt(v: vec3f) -> vec3f {
  let w = rotY(v, -u.baseA.z); let ca = cos(u.baseA.y); let sa = sin(u.baseA.y);
  return rotY(vec3f(w.x, ca * w.y - sa * w.z, sa * w.y + ca * w.z), u.baseA.z);
}
fn ringAt(k: u32) -> f32 { return u.rings[k / 4u][k % 4u]; }
fn ringNAt(k: u32) -> f32 { return u.ringN[k / 4u][k % 4u]; }
fn sdRoundBox(p: vec2f, b: vec2f, rr: f32) -> f32 {
  let rad = max(min(rr, min(b.x, b.y)), 0.0);
  let q = abs(p) - b + vec2f(rad);
  return length(max(q, vec2f(0.0))) + min(max(q.x, q.y), 0.0) - rad;
}
struct VOut {
  @builtin(position) pos: vec4f,
  @location(0) wp: vec3f,
  @location(1) n: vec3f,
  @location(2) ao: f32,
  @location(3) @interpolate(flat) piece: u32,
  @location(4) lp: vec3f,       // local position (the portal's own frame for its pieces)
  @location(5) jd: f32,         // room: arc length s · portal: radial cut distance
  @location(6) rr: f32,         // room: radius · portal: bowl radius 0..1 · beam: cylinder radius
};
@vertex fn vs_main(@location(0) p: vec3f, @location(1) n: vec3f, @location(2) a: vec4f, @location(3) b: vec2f) -> VOut {
  var o: VOut;
  let piece = u32(a.y + 0.5);
  var q = p; var nn = n;
  if (piece == 5u) { q.x += u.ent.y; }                         // the door's leaf slides to the right, behind the face
  if (piece == 10u) {                                         // the base: rises into place, growing (the family's curves)
    let pb = u.anim.x;
    let layer = u32(max(a.z, 0.0) + 0.5) / 2u;               // the new base: 0 body, 1 ring (turns), 2 plate (tilts, breathes)
    var lq = p;
    if (u.baseC.z > 0.5 && layer == 1u) { lq = rotY(p, u.baseA.x); nn = rotY(n, u.baseA.x); }
    if (u.baseC.z > 0.5 && layer == 2u) { lq = plateTilt(p) + vec3f(0.0, u.baseA.w, 0.0); nn = plateTilt(n); }
    q = lq * max(back(pb, 1.25), 1e-4) + vec3f(0.0, -(1.0 - back(pb, 0.55)) * 0.6, 0.0);
  } else if (piece >= 20u && piece < 30u) {                   // the portal: its frame by pieces, then the bowl
    let N = max(u.portal.w, 1.0);
    if (piece <= 22u) {
      // the ring grows out of its center (the family's curve, a soft overshoot), turning open like an iris; its pieces
      // breathe a little apart while they grow and close at the end
      let k = u32(b.y + 0.5);
      let pr = pseg(k);
      let th = (f32(k) + 0.5) / N * 2.0 * PI;
      let dir = vec3f(cos(th), sin(th), 0.0);
      let g = max(back(pr, 1.1), 1e-4);
      let ang = 0.55 * (1.0 - back(pr, 0.85));
      let c = cos(ang); let sn = sin(ang);
      let v = q * g;
      q = vec3f(c * v.x - sn * v.y, sn * v.x + c * v.y, v.z) + dir * (0.03 * sin(PI * clamp(pr, 0.0, 1.0)));
      nn = vec3f(c * n.x - sn * n.y, sn * n.x + c * n.y, n.z);
    } else {
      // the bowl grows from the same center a moment later, first as a disc, and deepens into the hollow at the end
      let sxy = max(back(u.anim.y, 1.1), 1e-4);
      let sz = mix(0.3, 1.0, smoothstep(0.35, 1.0, u.anim.y)) * sxy;   // (never flat: the bowl and its shell must not touch)
      q = vec3f(q.x * sxy, q.y * sxy, q.z * sz);
      nn = normalize(vec3f(n.x * sz, n.y * sz, n.z * sxy));
    }
    q = rotY(q, u.portal2.x) + u.portal.xyz; nn = rotY(nn, u.portal2.x);
  }
  var lpo = p;
  if (piece == 12u) {                                         // the scan platform: tilted toward you, in front of the seat
    q = rotY(rotX(p, u.scanP.w), u.scan2.x) + u.scanP.xyz; nn = rotY(rotX(n, u.scanP.w), u.scan2.x); lpo = vec3f(b.x, 1.0 - b.y, 0.0);
  }
  if (piece == 13u) {                                         // Alma: a sphere with her skin (normal from two neighbours)
    let pu = normalize(p);
    var t1 = cross(pu, vec3f(0.0, 1.0, 0.0));
    if (dot(t1, t1) < 1e-4) { t1 = cross(pu, vec3f(1.0, 0.0, 0.0)); }
    t1 = normalize(t1);
    let t2 = cross(pu, t1);
    let pb = normalize(pu + t1 * 0.01); let pc2 = normalize(pu + t2 * 0.01);
    let A = pu * (1.0 + almaShape(pu)); let B = pb * (1.0 + almaShape(pb)); let C = pc2 * (1.0 + almaShape(pc2));
    var nA = normalize(cross(B - A, C - A));
    if (dot(nA, A) < 0.0) { nA = -nA; }
    q = u.alma.xyz + A * u.alma.w; nn = nA;
  }
  o.pos = u.viewProj * vec4f(q, 1.0);
  o.wp = q; o.n = nn; o.ao = a.x; o.piece = piece; o.lp = lpo; o.jd = a.z; o.rr = a.w;
  return o;
}
fn roomLight(p: vec3f, n: vec3f, ao: f32) -> f32 {
  // the light of the oculus: what a point sees of the sky disc (cosine × the disc's solid angle), on top of a white room
  let c = vec3f(0.0, u.room.y, 0.0);
  let d = c - p; let L = length(d);
  let cosn = max(dot(n, d / L), 0.0);
  let f = (u.room.z * u.room.z) / (L * L + u.room.z * u.room.z);
  let e = u.light.x + u.light.y * cosn * f * 3.0;
  return e * mix(1.0, ao, u.vol.x) * mix(1.0 - u.vol.y, 1.0, 0.5 + 0.5 * n.y);
}
// outside, the building is black: only what is seen through the door's opening (the end of its reveal) shows
fn throughDoor(p: vec3f) -> bool {
  let cm = u.cam.xyz;
  if (length(cm.xz) <= u.room.x + 0.1) { return true; }
  let zd = u.room.x + 0.33;
  if (cm.z <= zd || p.z >= zd) { return false; }
  let q = mix(cm, p, (zd - cm.z) / (p.z - cm.z));
  return q.x * q.x + (q.y - u.room2.y) * (q.y - u.room2.y) < u.room2.x * u.room2.x;
}
@fragment fn fs_main(i: VOut) -> @location(0) vec4f {
  let n = normalize(i.n);
  let p = i.wp;
  let pc = i.piece;
  // ---- derivatives first (uniform control flow)
  let th = atan2(p.x, p.z);                                   // azimuth, 0 at the door
  let r = length(p.xz);
  let s = i.jd;
  // the scan platform: the hands' distance (cm, from its texture), its own distances' pixel sizes
  let sdH = (textureSample(handTex, titleSamp, clamp(i.lp.xy, vec2f(0.0), vec2f(1.0))).r - 0.5) * 2.4;
  let aSd = max(fwidth(sdH), 1e-4);
  let aDs = max(fwidth(i.jd), 1e-4);
  let aS = max(fwidth(s), 1e-4);
  let nRing = u32(u.mer2.y);
  var ri = 0.0;
  var dRing = 1e3;
  var sb0 = 0.0; var sb1 = 1e4;
  for (var k = 0u; k < 32u; k++) {
    if (k >= nRing) { break; }
    let rk = ringAt(k);
    ri += step(rk, s);
    dRing = min(dRing, abs(s - rk));
    if (s >= rk) { sb0 = max(sb0, rk); } else { sb1 = min(sb1, rk); }
  }
  // rounded plates (like the first Hall): the band between two rings is cut in Nb plates, each a rounded box in
  // (arc around, arc along the profile) shrunk by half the gap. dP < 0 inside a plate.
  let Nb = ringNAt(u32(ri + 0.5));
  let gH = u.plate.y;
  let cellP = th / (2.0 * PI) * max(Nb, 1.0) + 0.5;
  var dP = 1e3;
  if (Nb > 1.5) {
    let fc = fract(cellP) - 0.5;
    let pw = 2.0 * PI / Nb * r;
    dP = sdRoundBox(vec2f(fc * pw, s - 0.5 * (sb0 + sb1)), vec2f(0.5 * pw - gH, 0.5 * (sb1 - sb0) - gH), u.plate.z);
  } else if (Nb > 0.5) {
    dP = select(max(sb0 + gH - s, s - (sb1 - gH)), s - (sb1 - gH), ri < 0.5);
  }
  let aP = max(fwidth(dP), 1e-4);
  let Nm = select(select(select(0.0, u.merid.z, pc == 2u), u.merid.y, pc == 1u), u.merid.x, pc == 0u);
  let stag = select(0.0, 0.5 * (ri - 2.0 * floor(ri * 0.5)), u.mer2.x > 0.5);
  let um = th / (2.0 * PI) * max(Nm, 1.0) - 0.5 + stag;     // the door sits in the middle of a plate
  let dMer = abs(um - round(um)) * (2.0 * PI / max(Nm, 1.0)) * r;
  let aMer = max(fwidth(dMer), 1e-4);
  let ds = r * th; let dv = p.y - u.room2.y;
  let dDoor = sqrt(ds * ds + dv * dv) - u.room2.x;
  let aDoor = max(fwidth(dDoor), 1e-4);

  // the base's joints, in its own frame (they turn with it): the ring's turning joints, the plate's ring
  let bCode = u32(max(i.jd, 0.0) + 0.5);
  let bLayer = bCode / 2u; let bKind = bCode % 2u;
  let bRho = length(i.lp.xz);
  let bN = max(u.baseB.x, 1.0);
  let bPhi = atan2(i.lp.x, i.lp.z) - u.baseB.y * clamp((bRho - u.baseB.w) / max(u.baseC.w - u.baseB.w, 1e-3), 0.0, 1.0);
  let dRad = abs(fract(bPhi * bN / (2.0 * PI) + 0.5) - 0.5) * (2.0 * PI / bN) * bRho;
  let dJb = select(abs(bRho - u.baseC.y), dRad, bLayer == 1u);
  let aJb = max(fwidth(dJb), 1e-4);

  let aJd = max(fwidth(i.jd), 1e-5);
  let lpz = i.lp.z; let aZ = max(fwidth(lpz), 1e-4);
  let tuv = vec2f((p.x - u.ent3.x) / u.ent3.z, (u.ent3.y - p.y) / u.ent3.w);
  let tMask = textureSample(titleTex, titleSamp, clamp(tuv, vec2f(0.0), vec2f(1.0))).a * step(0.0, tuv.x) * step(tuv.x, 1.0) * step(0.0, tuv.y) * step(tuv.y, 1.0);
  // the entrance's face joints: the door ring, its pieces, the plates of the body
  let ex = p.x; let ey = p.y - u.ent2.y;
  let eR = length(vec2f(ex, ey));
  let dRingE = abs(eR - u.ent.w) + select(1e3, 0.0, ex > 0.0);
  let angE = atan2(ey, ex) / (2.0 * PI) * max(u.ent2.z, 1.0) + 0.25;
  let dCutE = abs(angE - round(angE)) * (2.0 * PI / max(u.ent2.z, 1.0)) * eR + select(1e3, 0.0, eR < u.ent.w && eR > u.ent2.x);
  let plW = u.ent.z / max(u.ent2.w, 1.0);
  let pxE = (ex - u.ent.w * 0.0) / plW;
  let dPlE = abs(pxE - round(pxE)) * plW + select(1e3, 0.0, eR > u.ent.w && ex < u.ent.z - 0.05 && round(pxE) > 0.5);
  let dEnt = min(dRingE, min(dCutE, dPlE));
  let aEnt = max(max(fwidth(ex), fwidth(ey)), 1e-4);          // the pixel's size (the distances jump between pieces)
  let w = u.jnt.x;
  var c = vec3f(1.0);
  let Vd = normalize(u.cam.xyz - p);
  let wallish = pc == 1u || pc == 2u || pc == 8u || pc == 9u;
  if ((wallish || pc == 0u) && s > -5.0 && dDoor < -0.004 && p.z > 0.0 && p.y > 0.02) { discard; }   // (the cove's lower half is piece 0 too)   // the door's opening (a hair smaller than its reveal: no crack)
  let camOut = select(-0.3, 0.08, length(u.cam.xz) > u.room.x + 0.1);    // outside, also its grazing edges (no outline); inside only what truly faces away (no dotted silhouettes)
  if (pc < 30u && !throughDoor(p)) { return vec4f(lin2srgb(u.col[11].rgb), 1.0); }
  if ((pc <= 4u || pc == 8u || pc == 9u || pc == 6u) && dot(n, Vd) < camOut && s > -5.0) {
    return vec4f(lin2srgb(u.col[11].rgb), 1.0);                // outside: the building is black, it disappears
  } else if (pc >= 30u && pc <= 34u) {
    // ---------------- the entrance outside (a fixed soft key, no lamps), the ground and its pool of light
    let pe = pc - 30u;
    let key = max(dot(n, normalize(vec3f(-0.45, 0.65, 0.6))), 0.0);
    let ext = 0.6 + u.ent4.w * key + 0.12 * n.y;
    var b = u.col[12u + min(pe, 2u)].rgb;
    if (pe == 3u) {                                            // the throat: lit from inside, deeper = brighter
      b = mix(u.col[15].rgb, u.col[5].rgb * 1.05, smoothstep(0.1, 0.9, i.jd));
    }
    c = b * mix(u.col[9].rgb, vec3f(1.0), clamp(ext, 0.0, 1.0));
    if (pe == 0u && p.z > u.ent.x - 0.002) {
      // the face: a hair lighter at the top, softly shaded into the door's throat (volume without lamps)
      c *= (0.97 + 0.05 * clamp(ey / u.ent.w, -1.0, 1.0)) * (1.0 - 0.08 * (1.0 - smoothstep(u.ent2.x + 0.05, u.ent2.x + 0.4, eR)));
    }
    if (pe == 0u) {
      c = mix(c, u.col3[0].rgb, tMask * u.ent4.x);             // the title
      c = mix(c, u.col2[3].rgb, (1.0 - smoothstep(u.jnt.x - aEnt, u.jnt.x + aEnt, dEnt)) * 0.55 * step(u.ent.x - 0.002, p.z));
    }
    if (pe <= 1u) {                                            // the fine joint on the side
      let sj = 1.0 - smoothstep(0.0025 - aZ, 0.0025 + aZ, abs(p.z - (u.ent.x - 0.12)));
      c = mix(c, u.col2[3].rgb, sj * 0.6);
    }
    if (pe == 4u) {
      // the pool of light in front of the door; it fades before the building (so the black building never shows an edge)
      let dz = p.z - (u.ent.x + 1.7);
      let pool = exp(-(p.x * p.x * 0.7 + dz * dz * 0.45) / (u.ent4.z * u.ent4.z));
      let front = smoothstep(u.ent.x - 0.2, u.ent.x + 1.4, p.z);
      c = u.col3[1].rgb + u.col[5].rgb * u.ent4.y * pool * front;
    }
  } else if (pc <= 4u || pc == 8u) {
    // ---------------- the room
    var base = u.col[min(pc, 4u)].rgb;
    if (pc == 8u) { base = u.col2[4].rgb; }
    var k = roomLight(p, n, i.ao);
    for (var g = 0u; g < 4u; g++) {                           // the light lines wash the surface around them
      if (f32(g) >= u.mer2.z) { break; }
      let x = (s - u.glows[g]) / max(u.glowP.y, 0.01);
      k += u.glowP.x * exp(-x * x);
    }
    // plates: each a hair different (stone plates), id from the meridian and the ring
    if (pc <= 2u) {
      var plate = vec2f(select(floor(um), 0.0, Nm < 0.5) + f32(pc) * 31.0, ri);
      if (u.plate.x > 0.5) { plate = vec2f(floor(cellP), ri); }
      base *= 1.0 + u.mer2.w * (hash12(plate) - 0.5) * 2.0;
    }
    c = base * mix(u.col[9].rgb, vec3f(1.0), clamp(k, 0.0, 1.15));
    if (pc == 0u) {
      c = mix(c, u.col[0].rgb * 1.08, u.light.z * exp(-pow(r / (u.room.z * 1.15), 2.0)));
      c *= 1.0 - u.vol.z * u.anim.x * (1.0 - smoothstep(1.05, 2.1, r));    // the base sits: a soft contact shade
    }
    // the joints
    var ln = 0.0;
    let free = select(1.0, step(u.room2.z, dDoor), pc != 0u && p.z > 0.0) * step(-5.0, s);   // the band around the door stays free; the frame has none
    if (pc <= 2u && u.plate.x > 0.5) {
      // the gap between plates shows the set-in color (the objects' back), the plate's edge is a fine line
      let has = select(0.0, 1.0, Nb > 0.5) * free;
      let gapC = u.col2[4].rgb * mix(u.col[9].rgb, vec3f(1.0), clamp(k * 0.92, 0.0, 1.0));
      c = mix(c, gapC, smoothstep(-aP, aP, dP) * u.plate.w * has);
      ln = max(ln, (1.0 - smoothstep(w - aP, w + aP, abs(dP))) * has);
    } else if (pc <= 2u) {
      ln = max(ln, (1.0 - smoothstep(w - aS, w + aS, dRing)) * free);
      let merOk = select(0.0, 1.0, Nm > 0.5) * select(1.0, step(u.merid.w, r), pc == 0u);
      ln = max(ln, (1.0 - smoothstep(w - aMer, w + aMer, dMer)) * free * merOk);
    }
    if (u.room3.y > 0.0 && pc <= 1u) { ln = max(ln, 1.0 - smoothstep(w - aS, w + aS, abs(s - u.room3.y))); }   // the step's canto line
    if (pc == 1u || pc == 2u) { ln = max(ln, (1.0 - smoothstep(w - aDoor, w + aDoor, abs(dDoor - u.room2.z))) * step(-5.0, s) * step(u.room3.x + 0.01, p.y)); }  // the ring around the door (never down the bench's front)
    c = mix(c, u.col[8].rgb, ln * u.jnt.y);
  } else if (pc == 9u) {
    c = u.col2[5].rgb * u.glowP.z;                             // a light line
  } else if (pc == 6u) {
    c = u.col[6].rgb;                                          // the sky in the oculus
  } else if (pc == 10u) {
    // ---------------- the base (white stone, in the oculus' light)
    let kb = roomLight(p, n, 1.0) * (0.92 + 0.08 * dot(n, normalize(vec3f(-0.4, 0.8, 0.45))));
    var bc = u.col[10].rgb;
    var lnB = 0.0;
    if (u.baseC.z > 0.5) {
      if (bKind == 1u) { bc = u.col2[4].rgb; }                  // the set-in lines, the nest, the plate's underside: the pale back
      if (bKind == 0u && (bLayer == 1u || (bLayer == 2u && i.lp.y > 0.02))) {
        lnB = 1.0 - smoothstep(u.baseB.z - aJb, u.baseB.z + aJb, dJb);
      }
      if (bLayer == 0u && bKind == 1u && bRho < u.baseB.w) {   // the nest under the plate: a soft shade where it floats close
        let nP = plateTilt(vec3f(0.0, 1.0, 0.0));
        let dy = dot(nP, vec3f(0.0, u.baseA.w, 0.0) - i.lp) / max(nP.y, 0.2);
        bc *= 1.0 - 0.3 * exp(-max(dy, 0.0) / 0.035) * (1.0 - smoothstep(u.baseC.x * 0.8, u.baseC.x * 1.15, bRho));
      }
    }
    c = bc * mix(u.col[9].rgb, vec3f(1.0), clamp(kb, 0.0, 1.0));
    c = mix(c, u.col[8].rgb, lnB * min(1.0, u.jnt.y * 2.5));
  } else if (pc == 12u) {
    // ---------------- the scan platform at rest (M_ScanPlat_SC: zones and distances baked in its mesh, the hands in a texture)
    let d = i.jd; let zone = i.rr;
    let up = 1.0 - smoothstep(0.3, 0.7, zone);
    let onPlane = up * smoothstep(u.scan2.y - aDs, u.scan2.y + aDs, d);
    let onHand = onPlane * step(sdH, 0.0);
    var cs = u.scanC[0].rgb;
    cs = mix(cs, u.scanC[1].rgb, step(0.5, zone));
    cs = mix(cs, u.scanC[2].rgb, step(1.5, zone));
    cs = mix(cs, u.scanC[3].rgb, step(2.4, zone));
    cs = mix(cs, u.scanC[4].rgb, onPlane);
    cs = mix(cs, u.scanC[5].rgb, onHand);
    let sh = clamp(dot(n, normalize(vec3f(-0.45, 0.70, -0.55))) * 0.6 + 0.45, 0.0, 1.0);
    let shade = mix(u.scanC[6].rgb, vec3f(1.0), sh);
    cs *= shade;
    cs *= 1.0 - 0.2 * onPlane * exp(-max(d - u.scan2.y, 0.0) / 0.35);
    cs = mix(cs, u.scanC[7].rgb, up * smoothstep(u.scan2.z - 0.05, u.scan2.z + 0.02, d) * 0.02);
    cs = mix(cs, u.scanC[2].rgb * shade, 0.75 * up * (1.0 - smoothstep(0.022 - aDs, 0.022 + aDs, abs(d - 1.331))));   // the fine line
    cs = mix(cs, u.scanC[2].rgb * 0.9, up * (1.0 - smoothstep(0.07 - aDs, 0.07 + aDs, abs(d - u.scan2.z - 0.035))));    // the ribbon, dark at rest
    cs = mix(cs, u.scanC[2].rgb, onPlane * (1.0 - smoothstep(0.03 - aSd, 0.03 + aSd, abs(sdH))) * 0.5);                // the hands' line
    cs = mix(cs, u.scanC[2].rgb, onPlane * (1.0 - smoothstep(0.018 - aSd, 0.018 + aSd, abs(sdH - 0.45))) * 0.55 * 0.35);
    c = cs;
  } else if (pc == 13u) {
    // ---------------- Alma (the matte model of alma-lab: wrapped light, a three-tone ramp, the terminator band, rim, fill)
    let L = normalize(u.almaL.xyz);
    let V = normalize(u.cam.xyz - p);
    let dif = clamp((dot(n, L) + u.almaL.w) / (1.0 + u.almaL.w), 0.0, 1.0);
    var ca = mix(u.almaC[2].rgb, u.almaC[1].rgb, smoothstep(0.0, u.almaR.x, dif));
    ca = mix(ca, u.almaC[0].rgb, smoothstep(u.almaR.x, 1.0, dif));
    let tx = (dif - u.almaR.y) / max(u.almaR.z, 0.01);
    ca = mix(ca, u.almaC[3].rgb, exp(-tx * tx) * u.almaR.w);
    ca = mix(ca, u.almaC[4].rgb, pow(1.0 - clamp(dot(n, V), 0.0, 1.0), u.almaR2.x) * u.almaR2.y);
    ca = mix(ca, mix(u.almaC[6].rgb, u.almaC[5].rgb, n.y * 0.5 + 0.5), u.almaR2.z);
    c = ca;
  } else {
    // ---------------- the portal
    let pp = pc - 20u;
    let k = roomLight(p, n, mix(1.0, i.ao, 0.8));
    var base = u.col[12u + min(pp, 3u)].rgb;
    if (pp == 4u) { base = u.col2[0].rgb; }
    if (pp == 5u) { base = u.col[14].rgb; }                    // the lens behind (the back's color, assembled with the bowl)
    c = base * mix(u.col[9].rgb, vec3f(1.0), clamp(k, 0.0, 1.0));
    let rl = length(i.lp.xy);
    let cut = (1.0 - smoothstep(u.pbowl.z - aJd, u.pbowl.z + aJd, i.jd + u.pbowl.z)) * step(u.pgeo.x, rl) * step(f32(pp), 2.5);
    let side = step(u.pgeo.y - 0.004, rl) * step(f32(pp), 1.5);
    let jl = side * (1.0 - smoothstep(u.pbowl.w - aZ, u.pbowl.w + aZ, abs(lpz - u.pgeo.w)));
    c = mix(c, u.col2[3].rgb, max(cut, jl) * 0.6);
    if (pp == 4u) {
      let center = pow(1.0 - clamp(i.rr, 0.0, 1.0), u.pbowl.x);
      var cb = mix(u.col2[1].rgb, u.col2[0].rgb, center);
      let V = normalize(u.cam.xyz - p);
      cb *= 1.0 - u.pbowl.y * pow(1.0 - clamp(abs(dot(n, V)), 0.0, 1.0), 2.0);
      c = cb * mix(u.col[9].rgb, vec3f(1.0), 0.9);
      let g = clamp(u.anim.z * (0.45 + 0.55 * center), 0.0, 1.0);
      c = mix(c, u.col2[2].rgb, g);
    }
  }
  if (dot(n, normalize(u.cam.xyz - p)) < -0.05 && pc >= 10u) { c = c * 0.86; }
  if (pc != 6u && pc < 30u) { c = mix(c, u.col2[7].rgb, u.haze.x * (1.0 - exp(-length(u.cam.xyz - p) / max(u.haze.y, 0.1)))); }   // depth
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy + u.cam.w) - 0.5) / 255.0, 1.0);
}
// the door's frosted leaf (translucent)
@fragment fn fs_glass(i: VOut) -> @location(0) vec4f {
  let a = 0.9;
  let g = 0.93 + 0.07 * (1.0 - i.jd * i.jd);
  return vec4f(lin2srgb(u.col[5].rgb * g) * a, a);
}
// the beam: a soft volume under the oculus. The mesh only holds it (cylinder + floor disc + top disc): each pixel takes
// ONE fragment (the entry when the eye is outside, the exit when inside) and integrates a density 1 − d²/R² along the ray.
@fragment fn fs_beam(i: VOut) -> @location(0) vec4f {
  let Rb = i.rr;
  let eye = u.cam.xyz;
  let toF = i.wp - eye;
  let dist = length(toF);
  let d = toF / dist;
  let q0 = eye.xz; let v = d.xz;
  let A = dot(v, v); let B = 2.0 * dot(q0, v); let C = dot(q0, q0) - Rb * Rb;
  var t0 = 0.0; var t1 = 1e4;
  if (A > 1e-8) {
    let disc = B * B - 4.0 * A * C;
    if (disc <= 0.0) { discard; }
    let sq = sqrt(disc);
    t0 = (-B - sq) / (2.0 * A); t1 = (-B + sq) / (2.0 * A);
  } else if (C > 0.0) { discard; }
  let top = u.room.y;
  if (abs(d.y) > 1e-6) {
    let ta = (0.0 - eye.y) / d.y; let tb = (top - eye.y) / d.y;
    t0 = max(t0, min(ta, tb)); t1 = min(t1, max(ta, tb));
  }
  t0 = max(t0, 0.0);
  let inside = C < 0.0 && eye.y > 0.0 && eye.y < top;
  let facing = dot(normalize(i.n), -d) > 0.0;
  if (inside == facing) { discard; }
  if (inside) { t1 = min(t1, dist + 1e-3); }
  if (t1 <= t0) { discard; }
  let dt = t1 - t0;
  let I = dt - (dot(q0, q0) * dt + dot(q0, v) * (t1 * t1 - t0 * t0) + A * (t1 * t1 * t1 - t0 * t0 * t0) / 3.0) / (Rb * Rb);
  let a = clamp(u.light.w * max(I, 0.0) / Rb, 0.0, 0.7);
  return vec4f(lin2srgb(u.col[7].rgb) * a + (hash12(i.pos.xy + u.cam.w) - 0.5) / 255.0, a);
}
// dust motes: tiny soft discs that drift, rise slowly, are born and die; in the beam they catch the light
struct MOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) a: f32 };
@vertex fn vs_mote(@builtin(vertex_index) vi: u32, @location(0) m0: vec4f, @location(1) m1: vec4f) -> MOut {
  let t = u.cam.w * u.mote.z;
  let ph = m0.w;
  let beamK = m1.y > 0.5;
  let H = select(min(u.room.y - 1.0, 5.0), u.room.y, beamK);
  var y = m0.y + u.cam.w * u.mote.w * (0.6 + 0.8 * m1.z);
  y = y - floor(y / H) * H;
  let ang = t * 0.012 * (m1.w - 0.5) * select(1.0, 0.3, beamK);
  let ca = cos(ang); let sa = sin(ang);
  var p = vec3f(ca * m0.x - sa * m0.z, y, sa * m0.x + ca * m0.z);
  p += 0.18 * vec3f(sin(t * 0.21 + ph * 6.28), 0.5 * sin(t * 0.17 + ph * 4.1), cos(t * 0.19 + ph * 5.3));
  let life = fract(t / (9.0 + 4.0 * m1.z) + ph);
  var a = sin(PI * life); a = a * a;
  a *= smoothstep(0.0, 0.4, y) * smoothstep(H, H - 0.6, y);
  // a size in meters, never smaller than ~1.6 px (then fainter instead: no shimmer)
  let cc = u.viewProj * vec4f(p, 1.0);
  // close to the eye a mote goes out of focus: bigger, softer, fainter (depth)
  let blur = 1.0 + 5.0 * u.mote2.y * (1.0 - smoothstep(0.25, 2.2, cc.w));
  let sz = u.mote.y * (0.6 + 0.8 * m1.x) * blur;
  a *= 1.0 / blur;
  let px = sz * u.screen.z / max(cc.w, 0.05);
  let k = max(1.0, 1.6 / max(px, 1e-4));
  a *= 1.0 / (k * k);
  var corners = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(-1.0, 1.0), vec2f(-1.0, 1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0));
  let q = corners[vi];
  let wpos = p + (u.camR.xyz * q.x + u.camU.xyz * q.y) * sz * k * 0.5;
  let inBeam = 1.0 - smoothstep(0.75, 1.05, length(p.xz) / max(u.room.w, 0.1));
  var o: MOut;
  o.pos = u.viewProj * vec4f(wpos, 1.0); o.uv = q; o.a = a * mix(1.0, u.mote2.x, inBeam);
  return o;
}
@fragment fn fs_mote(i: MOut) -> @location(0) vec4f {
  let d2 = dot(i.uv, i.uv);
  if (d2 > 1.0) { discard; }
  let a = clamp(i.a * u.mote.x * (1.0 - d2) * (1.0 - d2), 0.0, 1.0);
  return vec4f(lin2srgb(u.col2[6].rgb) * a, a);
}
struct BOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_bg(@builtin(vertex_index) vi: u32) -> BOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: BOut; o.pos = vec4f(c[vi], 0.0, 1.0); o.ndc = c[vi]; return o;
}
@fragment fn fs_bg(i: BOut) -> @location(0) vec4f { return vec4f(lin2srgb(u.col[11].rgb), 1.0); }
@fragment fn fs_fade(i: BOut) -> @location(0) vec4f { let a = clamp(u.anim.w, 0.0, 1.0); return vec4f(vec3f(a), a); }
`;
}
