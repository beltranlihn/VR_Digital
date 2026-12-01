"""make_estudio_lab.py - builds web/arbusto-lab-estudio/main.js from web/arbusto-lab/main.js (which is NOT modified).

The study copy shows the proposed direction against the reference (docs/arbusto-attract/ESTUDIO-REFE.md):
  - dunes with real relief instead of the flat striped sand
  - bushes in CLUSTERS that follow bands, half buried, squashed (low wide mounds), strong scale hierarchy, heroes that frame
  - colour: warm saturated cavities (fake subsurface), fake transmission against the low sun, thin pale rims,
    colour families per cluster; shadows are coral / mauve, never grey
  - atmosphere: haze by distance and height, warm toward the sun, lilac away from it; sky glow around the sun
  - (carpet=1) far field: the terrain itself swells into a continuous sea of ruffles (vertex relief + procedural rims)
Everything stays opaque and unlit, same data as the lab (read from ../arbusto-lab/data).
Run:  python tools/arbusto_attract/estudio/make_estudio_lab.py
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
src = (ROOT / 'web/arbusto-lab/main.js').read_text(encoding='utf-8')


def rep(a, b, count=1):
    global src
    n = src.count(a)
    assert n >= 1 and (count == 0 or n == count), (a[:60], n)
    src = src.replace(a, b)


def rep_block(start, end, new):
    """replace from `start` (inclusive) to `end` (exclusive)"""
    global src
    i = src.index(start); j = src.index(end, i)
    src = src[:i] + new + src[j:]


rep('./data/', '../arbusto-lab/data/', 0)

COMMON = r'''const COMMON = /* wgsl */`
struct U { vp: mat4x4f, cam: vec4f, p0: vec4f, light: vec4f, ivp: mat4x4f };   // p0: time, growDur, wpoAmp, haze   light.w: carpet amount
struct Pal { shadow: vec4f, mid: vec4f, light: vec4f, term: vec4f, rim: vec4f, ambTop: vec4f, ambBot: vec4f, alt: vec4f,
             skyTop: vec4f, skyHor: vec4f, sand: vec4f, sandDark: vec4f,
             cavity: vec4f, trans: vec4f, cream: vec4f, hazeWarm: vec4f, hazeCool: vec4f, glow: vec4f };
@group(0) @binding(0) var<uniform> u: U;
@group(0) @binding(1) var<uniform> pal: Pal;
fn dune(p: vec2f) -> f32 {
  let r = length(p); let m = smoothstep(6.0, 34.0, r);
  let amp = 1.4 + 0.065 * min(r, 300.0);
  let az = atan2(p.y, p.x);
  let rise = smoothstep(35.0, 320.0, r) * min(r, 420.0) * 0.075 * (0.5 + 0.5 * sin(az * 2.0 + 0.9)) * (0.6 + 0.4 * sin(az * 3.0 - 1.1));
  return rise + m * amp * (0.50 * sin(0.083 * p.x + 0.031 * p.y + 1.0) + 0.40 * sin(0.061 * p.y - 0.047 * p.x + 2.0)
            + 0.22 * sin(0.13 * p.x - 0.11 * p.y + 0.5));
}
// where the far field is covered by the continuous sea (bands that follow the dunes)
fn coverBand(p: vec2f) -> f32 {
  let b = sin(0.050 * p.x - 0.031 * p.y + 0.7) + sin(0.027 * p.x + 0.043 * p.y + 2.1);
  return smoothstep(-0.25, 0.35, b);
}
// the sea of ruffles as relief: rounded billows of several sizes (cheap: a few sines), 0..1
fn billow(p: vec2f) -> f32 {
  let q = p + 2.2 * vec2f(sin(0.11 * p.y + 1.3), sin(0.13 * p.x + 0.4));
  let a = abs(sin(0.17 * q.x + 0.5 * sin(0.13 * q.y))) * abs(sin(0.15 * q.y + 0.5 * sin(0.12 * q.x + 1.0)));
  let s = q * 2.3 + vec2f(3.1, 1.7);
  let b = abs(sin(0.21 * s.x + 0.6 * sin(0.17 * s.y))) * abs(sin(0.19 * s.y + 0.6 * sin(0.15 * s.x + 1.0)));
  let fine = 0.30 * exp(-length(p) / 130.0);
  return pow(a, 0.75) * (1.0 - fine) + pow(b, 0.8) * fine;
}
fn carpetAmt(p: vec2f) -> f32 { let r = length(p); return u.light.w * smoothstep(40.0, 75.0, r) * max(coverBand(p), smoothstep(110.0, 190.0, r)); }
fn ground(p: vec2f) -> f32 { let c = carpetAmt(p); return dune(p) + c * billow(p) * (2.0 + 0.030 * min(length(p), 300.0)); }
// ---- the matte body of the work (web/alma-lab/matte.js, values of the approved TestAlma preset) ----
fn matteDiffuse(N: vec3f, L: vec3f, V: vec3f, rough: f32, wrap: f32) -> f32 {
  let s2 = rough * rough; let A = 1.0 - 0.5 * s2 / (s2 + 0.33); let B = 0.45 * s2 / (s2 + 0.09);
  let nl = dot(N, L); let nv = clamp(dot(N, V), 0.0, 1.0);
  let ti = acos(clamp(nl, 0.0, 1.0)); let tr = acos(nv);
  let lp = L - N * nl; let vp = V - N * nv;
  let cphi = max(0.0, dot(normalize(lp + vec3f(1e-5, 0.0, 0.0)), normalize(vp + vec3f(1e-5, 0.0, 0.0))));
  let on = A + B * cphi * sin(max(ti, tr)) * min(tan(min(ti, tr)), 4.0);
  let w = clamp((nl + wrap) / (1.0 + wrap), 0.0, 1.0);
  return clamp(w * on / (A + 0.25 * B), 0.0, 1.0);
}
fn grain3(p: vec3f) -> f32 {
  return sin(p.x + 1.7 * sin(p.y * 0.83)) * sin(p.y * 1.31 + 1.3 * sin(p.z * 0.71)) * sin(p.z * 1.13 + 1.1 * sin(p.x * 0.97));
}
fn luma(c: vec3f) -> f32 { return dot(c, vec3f(0.2126, 0.7152, 0.0722)); }
fn family(tint: f32) -> vec3f {                 // colour family of the cluster: rose .. peach .. cream
  var mid = pal.mid.xyz; let t3 = tint * 3.0;
  mid = mix(mid, pal.alt.xyz, clamp(1.0 - t3, 0.0, 1.0) * 0.85);
  mid = mix(mid, pal.cream.xyz, clamp(t3 - 2.0, 0.0, 1.0) * 0.75);
  return mid;
}
// N: shading normal (already facing the viewer), Nsoft: radial from the bush centre, ao/rimv: baked, op: object position
fn bushShade(Nin: vec3f, Nsoft: vec3f, V: vec3f, ao: f32, rimv: f32, tint: f32, op: vec3f, gfade: f32) -> vec3f {
  let N = normalize(mix(Nin, Nsoft, 0.3));                         // normalSoft 0.3
  let L = u.light.xyz;
  let dif = matteDiffuse(N, L, V, 0.9, 0.35);
  let mid = family(tint);
  let cSh = mix(pal.shadow.xyz, mid, 0.25);                         // shadow side: rose / mauve, never grey
  var c = mix(cSh, mid, smoothstep(0.0, 0.55, dif));
  c = mix(c, pal.light.xyz, smoothstep(0.55, 1.0, dif));
  c = mix(c, pal.light.xyz, rimv * rimv * 0.28);                    // each sheet: saturated heart -> pale rim
  c = mix(c, pal.cavity.xyz, (1.0 - smoothstep(0.30, 0.97, ao)) * 0.9);                    // cavities glow WARM (fake subsurface), not dark
  // fake transmission: the sun hits the back of a thin sheet and it lights up (strongest near the thin rim)
  let tr = smoothstep(0.0, 0.7, -dot(Nin, L)) * (0.35 + 0.65 * rimv) * (0.35 + 0.65 * ao);
  c = mix(c, pal.trans.xyz, tr * 0.85);
  c = mix(c, pal.rim.xyz, smoothstep(0.84, 0.985, rimv) * 0.55);    // the thin pale edge of every sheet
  c = mix(c, mix(pal.ambBot.xyz, pal.ambTop.xyz, N.z * 0.5 + 0.5), 0.10);
  c *= 1.0 + 0.03 * grain3(op * 120.0) * gfade;
  return c;
}
fn sandShade(n: vec3f) -> vec3f {
  let k = clamp((dot(n, u.light.xyz) + 0.20) / 0.90, 0.0, 1.0);
  return mix(pal.sandDark.xyz, pal.sand.xyz, smoothstep(0.0, 1.0, k));
}
fn toSrgb(c: vec3f) -> vec3f { let x = c / (vec3f(1.0) + 0.12 * c); return pow(clamp(x, vec3f(0.0), vec3f(1.0)), vec3f(1.0 / 2.2)); }
fn hazeCol(dir: vec3f) -> vec3f {               // warm toward the sun, lilac away from it
  let s = clamp(dot(normalize(dir.xy + vec2f(1e-5, 0.0)), normalize(u.light.xy)) * 0.5 + 0.5, 0.0, 1.0);
  return mix(pal.hazeCool.xyz, pal.hazeWarm.xyz, s * s);
}
fn haze(col: vec3f, wp: vec3f) -> vec3f {       // by distance, thinner with height (crests come out of the haze)
  let v = wp - u.cam.xyz; let d = length(v);
  let hf = mix(1.0, 0.5, clamp(wp.z / 16.0, 0.0, 1.0));
  return mix(col, hazeCol(v / d), 1.0 - exp(-d / u.p0.w * hf));
}
`;
'''
rep_block('const COMMON = /* wgsl */`', 'const BUSH = COMMON', COMMON)

# squash (low wide mounds): per instance in b.w
rep('  let ps = p * I.b.x;\n', '  var ps = p * I.b.x; ps.z *= I.b.w;\n', 2)
rep('struct Inst { a: vec4f, b: vec4f };            // a: pos.xyz, yaw   b: scale, birth, tint, -',
    'struct Inst { a: vec4f, b: vec4f };            // a: pos.xyz, yaw   b: scale, birth, tint, squash')

# VAT fragment
rep('''  let hgt = i.wp.z - dune(i.wp.xy);
  let ao = clamp(i.ar.x, 0.0, 1.0) * mix(0.45, 1.0, smoothstep(0.0, 0.35, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let col = bushShade(n, ns, vd, ao, i.tint, i.op, gfade);''',
    '''  let hgt = i.wp.z - ground(i.wp.xy);
  let ao = clamp(i.ar.x, 0.0, 1.0) * mix(0.6, 1.0, smoothstep(0.0, 0.5, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  var col = bushShade(n, ns, vd, ao, clamp(i.ar.y, 0.0, 1.0), i.tint, i.op, gfade);
  col = mix(col, sandShade(vec3f(0.0, 0.0, 1.0)), (1.0 - smoothstep(0.0, 0.28, hgt)) * 0.75);   // sand piles on the base''')
# baked fragment
rep('''  let hgt = i.wp.z - dune(i.wp.xy);
  let ao = clamp(mp.x, 0.0, 1.0) * mix(0.45, 1.0, smoothstep(0.0, 0.35, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let col = bushShade(n, ns, vd, ao, i.tint, i.op, gfade);''',
    '''  let hgt = i.wp.z - ground(i.wp.xy);
  let ao = clamp(mp.x, 0.0, 1.0) * mix(0.6, 1.0, smoothstep(0.0, 0.5, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  var col = bushShade(n, ns, vd, ao, clamp(mp.y, 0.0, 1.0), i.tint, i.op, gfade);
  col = mix(col, sandShade(vec3f(0.0, 0.0, 1.0)), (1.0 - smoothstep(0.0, 0.28, hgt)) * 0.75);''')

GROUND = r'''const GROUND = COMMON + /* wgsl */`
struct VO { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) n: vec3f, @location(2) cb: vec2f };
@vertex fn vs(@location(0) xy: vec2f) -> VO {
  let h = ground(xy); let e = 0.35;
  let n = normalize(vec3f(ground(xy - vec2f(e, 0.0)) - ground(xy + vec2f(e, 0.0)), ground(xy - vec2f(0.0, e)) - ground(xy + vec2f(0.0, e)), 2.0 * e));
  var o: VO; let wp = vec3f(xy, h); o.pos = u.vp * vec4f(wp, 1.0); o.wp = wp; o.n = n;
  o.cb = vec2f(carpetAmt(xy), billow(xy)); return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  let p = i.wp.xy; let n = normalize(i.n);
  let tone = 0.96 + 0.04 * sin(p.x * 0.05 + 1.0) * sin(p.y * 0.07 + 2.0);
  var col = sandShade(n) * tone;
  // far field: the terrain becomes the sea of ruffles. Colour like the bushes (same ramp), stacked rims drawn as
  // soft contour bands of the billow height, fake transmission on the crests against the sun.
  let c = i.cb.x; let b = i.cb.y;
  if (c > 0.002) {
    let vd = normalize(u.cam.xyz - i.wp);
    let tint = 0.5 + 0.5 * sin(p.x * 0.021 + 1.7 * sin(p.y * 0.017));
    let dif = matteDiffuse(n, u.light.xyz, vd, 0.9, 0.35);
    let mid = family(tint);
    var cc = mix(mix(pal.shadow.xyz, mid, 0.25), mid, smoothstep(0.0, 0.55, dif));
    cc = mix(cc, pal.light.xyz, smoothstep(0.55, 1.0, dif));
    cc = mix(cc, pal.cavity.xyz, (1.0 - smoothstep(0.0, 0.45, b)) * 0.6);          // valleys between billows: warm
    let bands = 0.5 + 0.5 * sin(b * 30.0 + 2.0 * sin(p.x * 0.4) * sin(p.y * 0.37));
    let bf = exp(-length(i.wp - u.cam.xyz) / 160.0);
    cc = mix(cc, pal.rim.xyz, smoothstep(0.80, 1.0, bands) * 0.30 * bf);           // stacked rims
    cc = mix(cc, pal.trans.xyz, clamp(-dot(n.xy, normalize(u.light.xy)), 0.0, 1.0) * smoothstep(0.5, 1.0, b) * 0.45);
    col = mix(col, cc, smoothstep(0.02, 0.22, c * (0.25 + b)));
  }
  return vec4f(toSrgb(haze(col, i.wp)), 1.0);
}
`;
'''
rep_block('const GROUND = COMMON + /* wgsl */`', 'const CONTACT = COMMON', GROUND)

# long soft shadows away from the low sun (still instanced quads; colour = shadowed sand, never grey)
rep('''  let xy = I.a.xy + q * R;
  var o: VO; o.wp = vec3f(xy, dune(xy) + 0.012);''',
    '''  let ld = normalize(u.light.xy);
  let xy = I.a.xy + (-ld * (q.x * 2.0 + 1.0) + vec2f(-ld.y, ld.x) * q.y) * R;
  var o: VO; o.wp = vec3f(xy, ground(xy) + 0.02 + 0.004 * length(xy - u.cam.xy));''')
rep('''* 0.85 * i.k;''', '''* 0.62 * i.k;''')
rep('return vec4f(toSrgb(mix(pal.shadow.xyz, pal.sandDark.xyz, 0.35)), clamp(a * fog, 0.0, 1.0));',
    'return vec4f(toSrgb(mix(pal.shadow.xyz, pal.sandDark.xyz, 0.7) * 0.97), clamp(a * fog, 0.0, 1.0));')

rep('''  let e = clamp(dir.z, 0.0, 1.0);
  return vec4f(toSrgb(mix(pal.skyHor.xyz, pal.skyTop.xyz, pow(e, 0.55))), 1.0);''',
    '''  let e = clamp(dir.z, 0.0, 1.0);
  var c = mix(hazeCol(dir), pal.skyTop.xyz, pow(e, 0.62));
  let g = pow(clamp(dot(dir, normalize(vec3f(u.light.xy, 0.10))), 0.0, 1.0), 4.0);     // wide glow of the low sun, no disc
  c = mix(c, pal.glow.xyz, g * 0.9);
  return vec4f(toSrgb(c), 1.0);''')

# palette measured on the reference: high key, coral / mauve shadows
rep_block("  peach: {", "  blue: {", '''  peach: { shadow: [172, 98, 108], mid: [232, 150, 120], light: [248, 200, 170], term: [226, 140, 124], rim: [255, 232, 212],
           ambTop: [246, 214, 200], ambBot: [204, 146, 156], alt: [228, 140, 150],
           skyTop: [178, 158, 188], skyHor: [246, 205, 184], sand: [242, 202, 182], sandDark: [182, 148, 166],
           cavity: [190, 86, 70], trans: [252, 164, 98], cream: [244, 212, 186],
           hazeWarm: [247, 200, 172], hazeCool: [214, 178, 188], glow: [255, 228, 200] },
''')
rep("const palBuf = device.createBuffer({ size: 12 * 16,", "const palBuf = device.createBuffer({ size: 18 * 16,")
rep("'skyTop', 'skyHor', 'sand', 'sandDark'];\n  const a = new Float32Array(48); keys.forEach((k, i) => a.set([...lin(p[k]), 1], i * 4));",
    "'skyTop', 'skyHor', 'sand', 'sandDark',\n    'cavity', 'trans', 'cream', 'hazeWarm', 'hazeCool', 'glow'];\n  const a = new Float32Array(72); keys.forEach((k, i) => a.set([...lin(p[k] ?? PALS.peach[k]), 1], i * 4));")

# ground mesh: more rings, further
rep("const GR = 90, GT = 128, gv = [], gi = [];", "const Q = new URLSearchParams(location.search);\nconst CARPET = +(Q.get('carpet') ?? 0);\nconst GR = CARPET ? 230 : 120, GT = CARPET ? 400 : 256, gv = [], gi = [];")
rep("const r = 160 * (k / (GR - 1)) ** 2;", "const r = 520 * (k / (GR - 1)) ** 1.6;")
rep_block("const dune = (x, y) => {", "// ---------------------------------------------------------------- the field",
'''const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const dune = (x, y) => { const r = Math.hypot(x, y); const m = sstep(6, 34, r); const amp = 1.4 + 0.065 * Math.min(r, 300);
  const az = Math.atan2(y, x);
  const rise = sstep(35, 320, r) * Math.min(r, 420) * 0.075 * (0.5 + 0.5 * Math.sin(az * 2 + 0.9)) * (0.6 + 0.4 * Math.sin(az * 3 - 1.1));
  return rise + m * amp * (0.50 * Math.sin(0.083 * x + 0.031 * y + 1.0) + 0.40 * Math.sin(0.061 * y - 0.047 * x + 2.0) + 0.22 * Math.sin(0.13 * x - 0.11 * y + 0.5)); };
const coverBand = (x, y) => sstep(-0.25, 0.35, Math.sin(0.050 * x - 0.031 * y + 0.7) + Math.sin(0.027 * x + 0.043 * y + 2.1));
const billow = (x, y) => { const qx = x + 2.2 * Math.sin(0.11 * y + 1.3), qy = y + 2.2 * Math.sin(0.13 * x + 0.4);
  const a = Math.abs(Math.sin(0.17 * qx + 0.5 * Math.sin(0.13 * qy))) * Math.abs(Math.sin(0.15 * qy + 0.5 * Math.sin(0.12 * qx + 1.0)));
  const sx = qx * 2.3 + 3.1, sy = qy * 2.3 + 1.7;
  const b = Math.abs(Math.sin(0.21 * sx + 0.6 * Math.sin(0.17 * sy))) * Math.abs(Math.sin(0.19 * sy + 0.6 * Math.sin(0.15 * sx + 1.0)));
  const fine = 0.30 * Math.exp(-Math.hypot(x, y) / 130);
  return a ** 0.75 * (1 - fine) + b ** 0.8 * fine; };
const groundH = (x, y) => { const r = Math.hypot(x, y); const c = CARPET * sstep(40, 75, r) * Math.max(coverBand(x, y), sstep(110, 190, r));
  return dune(x, y) + c * billow(x, y) * (2.0 + 0.030 * Math.min(r, 300)); };

''')

# scatter: heroes that frame + clusters in bands, half buried, squashed, strong scale hierarchy
rep_block("function scatter(n) {", "function regrow() {", r'''const FAR_R = +(Q.get('far') ?? 210);
function scatter(n) {
  const R = rand(7); bushes = [];
  const wsum = forms.reduce((s, F) => s + F.weight, 0);
  const pickForm = () => { let pick = R() * wsum; for (let k = 0; k < forms.length; k++) { pick -= forms[k].weight; if (pick <= 0) return k; } return 0; };
  const add = (x, y, sc, tint, hero, overlap) => {
    const form = hero ? forms.length - 1 - (bushes.length % 2) : pickForm();
    const ext = forms[form].meta.extent; const rad = 0.5 * Math.max(ext[0], ext[1]) * sc;
    for (const b of bushes) if (Math.hypot(b.x - x, b.y - y) < (b.rad + rad) * overlap) return null;
    const sq = hero ? 0.86 : 0.62 + 0.26 * R(), bury = hero ? 0.40 : 0.30 + 0.20 * R();
    const b = { x, y, z: groundH(x, y) - bury * ext[2] * sc * sq, yaw: R() * 6.283, sc, sq, rad, hero,
                tint: Math.min(1, Math.max(0, tint + (R() - 0.5) * 0.3)), az: Math.atan2(y, x), r: Math.hypot(x, y), form };
    bushes.push(b); return b;
  };
  const cluster = (cx, cy, cs, m, tint) => {
    for (let k = 0, tries = 0; k < m && tries < m * 12; tries++) {
      const a = R() * 6.283, d = cs * 0.75 * Math.sqrt(m) * Math.sqrt(R());
      if (add(cx + d * Math.cos(a), cy + d * Math.sin(a), cs * (0.5 + 0.8 * R() ** 1.3), tint, false, 0.52)) k++;
    }
  };
  // heroes: a few huge forms close to the seat, asymmetrical (no ring), each with small companions at its foot
  const HERO = [[-36, 6.4, 3.5], [41, 8.2, 2.9], [-86, 11.0, 4.2], [118, 9.0, 3.1], [-168, 12.5, 3.8]];
  for (const [azd, r, sc] of HERO) {
    const a = azd * Math.PI / 180; const h = add(r * Math.cos(a), r * Math.sin(a), sc, R(), true, 0.5);
    if (h) for (let k = 0, tries = 0; k < 4 && tries < 40; tries++) {
      const b = R() * 6.283, cs = 0.8 + 1.0 * R(), d = h.rad * 0.9 + 0.45 * cs;
      if (add(h.x + d * Math.cos(b), h.y + d * Math.sin(b), cs, h.tint, false, 0.5)) k++;
    }
  }
  // crumbs: tiny ones on the sand near the seat (the far, cheapest mesh)
  for (let k = 0; k < 70; k++) { const r = 3.2 + 12 * R(), a = R() * 6.283; add(r * Math.cos(a), r * Math.sin(a), 0.22 + 0.35 * R(), R(), false, 0.8); }
  // clusters in bands that follow the dunes; bigger with distance so the far ones still read
  let tries = 0;
  while (bushes.length < n && tries < n * 40) {
    tries++;
    const r = 9 + (FAR_R - 9) * R() ** 1.7, a = R() * Math.PI * 2;
    const x = r * Math.cos(a), y = r * Math.sin(a);
    if (coverBand(x, y) < (0.25 + 0.5 * R()) * sstep(10, 55, r)) continue;
    const cs = (0.8 + 1.5 * R() ** 1.6) * (1 + r / 85);
    cluster(x, y, cs, 3 + Math.floor(R() * 8), R());
  }
  regrow();
}
''')

rep("scatter(150);", "scatter(+(Q.get('n') ?? 900)); $('n').value = bushes.length;")
rep("let yaw = 0, pitch = -0.12, drag = null, autoLook = true;",
    "let yaw = +(Q.get('yaw') ?? 0) * Math.PI / 180, pitch = +(Q.get('pitch') ?? -4) * Math.PI / 180, drag = null, autoLook = !Q.has('yaw');\n"
    "if (Q.has('grown')) $('grown').checked = true;\nif (Q.get('hud') === '0') $('hud').style.display = 'none';\n$('auto').checked = autoLook;")
rep("const SEAT = [0, 0, 1.2];", "const SEAT = [+(Q.get('x') ?? 0), +(Q.get('y') ?? 0), +(Q.get('h') ?? 1.2)];")
rep("camPos[2] = Math.max(camPos[2], dune(camPos[0], camPos[1]) + 0.3);", "camPos[2] = Math.max(camPos[2], groundH(camPos[0], camPos[1]) + 0.3);")
rep("persp(quest ? 1.68 : 1.1, eyeW / eyeH, 0.05, 400)", "persp(quest ? 1.68 : +(Q.get('fov') ?? 1.0), eyeW / eyeH, 0.05, 1200)")
rep("const light = norm([-0.45, -0.55, 0.70]);",
    "const sunAz = +(Q.get('sun') ?? -32) * Math.PI / 180, sunEl = +(Q.get('el') ?? 15) * Math.PI / 180;\n"
    "  const light = [Math.cos(sunAz) * Math.cos(sunEl), Math.sin(sunAz) * Math.cos(sunEl), Math.sin(sunEl)];")
rep("uData.set([$('grown').checked ? 1e6 : t, GROW_DUR, 0.018, 70], b + 20); uData.set([...light, 0], b + 24);",
    "uData.set([$('grown').checked ? 1e6 : t, GROW_DUR, 0.018, +(Q.get('haze') ?? 170)], b + 20); uData.set([...light, CARPET], b + 24);")

# LOD by apparent size (distance / scale); heroes keep the smooth mesh; cull by the real frustum
rep("if (dh > 3 && pitch > -0.6 && (dx * camFwd2[0] + dy * camFwd2[1]) / dh < -0.55) continue;",
    "if (dh > 3 + 2 * bsh.rad && pitch > -0.6 && (dx * camFwd2[0] + dy * camFwd2[1]) / dh < (quest ? 0.42 : 0.5)) continue;")
rep('''    let L = F.lods[dist < d0 ? 0 : dist < d1 ? 1 : 2];
    if (useBaked && grown) L = (dist < d0 ? F.near : dist < d1 ? F.mid : F.far) || L;''',
    '''    const ds = dist / bsh.sc;
    let L = F.lods[ds < d0 ? 0 : ds < d1 ? 1 : 2];
    if (useBaked && grown) L = (bsh.hero && ds < d0 * 1.5 ? F.lods[0] : ds < d0 ? F.near : ds < d1 ? F.mid : F.far) || L;''')
rep("L.cpu.set([bsh.x, bsh.y, bsh.z, bsh.yaw, sk, born, bsh.tint, 0], o); L.count++;",
    "L.cpu.set([bsh.x, bsh.y, bsh.z, bsh.yaw, sk, born, bsh.tint, bsh.sq], o); L.count++;")
rep("  cpuMs = cpuMs * 0.9 + (performance.now() - t0) * 0.1;",
    "  cpuMs = cpuMs * 0.9 + (performance.now() - t0) * 0.1;\n"
    "  window.__stats = { eyeVerts, eyeTris, groundVerts: GR * GT, groundTris: gCount / 3, bushes: bushes.length,\n"
    "    drawn: buckets.reduce((s, l) => s + l.count, 0), fps, gpuMs: ts ? ts.ms : -1 };")


# ------------------------------------------------------------------ far field = the sea baked from the real bushes
# (tools/arbusto_attract/estudio/bake_carpet.py): the terrain is displaced by a tiled height map and shaded with the
# baked normal / AO / rim of the bushes seen from above. Two rotated lookups (max) hide the repetition.
rep("fn ground(p: vec2f) -> f32 { let c = carpetAmt(p); return dune(p) + c * billow(p) * (2.0 + 0.030 * min(length(p), 300.0)); }",
    "fn ground(p: vec2f) -> f32 { return dune(p); }")
rep("const groundH = (x, y) => {", "const groundH = dune; const groundH_old = (x, y) => {")
rep_block('const COMMON = /* wgsl */`', 'struct U {', r'''// ---- study: the baked sea of ruffles (far field)
async function texMips(path) {
  const bmp = await createImageBitmap(await (await fetch(path)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const levels = Math.floor(Math.log2(bmp.width)) + 1;
  const t = device.createTexture({ size: [bmp.width, bmp.height], format: 'rgba8unorm', mipLevelCount: levels,
    usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.RENDER_ATTACHMENT });
  let w = bmp.width, h = bmp.height;
  for (let l = 0; l < levels; l++) {
    const cv = new OffscreenCanvas(w, h); const c2 = cv.getContext('2d'); c2.imageSmoothingQuality = 'high'; c2.drawImage(bmp, 0, 0, w, h);
    device.queue.copyExternalImageToTexture({ source: cv }, { texture: t, mipLevel: l }, [w, h]);
    w = Math.max(1, w >> 1); h = Math.max(1, h >> 1);
  }
  return t;
}
const QS = new URLSearchParams(location.search);
const SEA = await (await fetch('./data/carpet.json')).json();
const SEA0 = +(QS.get('c0') ?? 42), SEA1 = +(QS.get('c1') ?? 78);
const bglG = device.createBindGroupLayout({ entries: [
  { binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, texture: {} },
  { binding: 1, visibility: GPUShaderStage.FRAGMENT, texture: {} },
  { binding: 2, visibility: GPUShaderStage.FRAGMENT, texture: {} },
  { binding: 3, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, sampler: {} }] });
const bgG = device.createBindGroup({ layout: bglG, entries: [
  { binding: 0, resource: (await texMips('./data/carpet_height.png')).createView() },
  { binding: 1, resource: (await texMips('./data/carpet_detail.png')).createView() },
  { binding: 2, resource: (await texMips('./data/carpet_ao.png')).createView() },
  { binding: 3, resource: device.createSampler({ addressModeU: 'repeat', addressModeV: 'repeat', magFilter: 'linear', minFilter: 'linear',
      mipmapFilter: 'linear', maxAnisotropy: 4 }) }] });
const COMMON = /* wgsl */`
''')
rep_block('const GROUND = COMMON + /* wgsl */`', 'const CONTACT = COMMON', r'''const GROUND = COMMON + /* wgsl */`
@group(1) @binding(0) var tH: texture_2d<f32>;     // smooth height of the sea tile (vertex displacement)
@group(1) @binding(1) var tD: texture_2d<f32>;     // normal xy, rim
@group(1) @binding(2) var tA: texture_2d<f32>;     // ao, sharp height, sky visibility
@group(1) @binding(3) var sR: sampler;
const TL = ${SEA.L}; const HM = ${SEA.hmax}; const S2 = 1.43;
const RC = 0.7961; const RS = 0.6052;
fn uv1(p: vec2f) -> vec2f { return p / TL; }
fn uv2(p: vec2f) -> vec2f { return vec2f(RC * p.x - RS * p.y, RS * p.x + RC * p.y) / (TL * S2) + vec2f(0.31, 0.57); }
fn seaAmt(p: vec2f) -> f32 { let r = length(p); let g = clamp(((u.p0.x - 10.0) * 4.0 - (r - ${SEA0}.0)) / 60.0, 0.0, 1.0);
  return u.light.w * smoothstep(${SEA0}.0, ${SEA1}.0, r) * (1.0 - pow(1.0 - g, 3.0)); }
fn seaK(r: f32) -> f32 { return 1.0 + min(r, 330.0) / 110.0; }     // taller with distance, so the far mounds still read
struct VO { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) n: vec3f, @location(2) c: f32 };
@vertex fn vs(@location(0) xy: vec2f) -> VO {
  let e = 0.35; let r = length(xy); let c = seaAmt(xy);
  let n = normalize(vec3f(dune(xy - vec2f(e, 0.0)) - dune(xy + vec2f(e, 0.0)), dune(xy - vec2f(0.0, e)) - dune(xy + vec2f(0.0, e)), 2.0 * e));
  let lod = clamp(log2(max(r, 1.0) * 0.02 / 0.1875) + 0.3, 0.0, 5.0);      // texel ~ vertex spacing: rounded silhouettes
  let h1 = textureSampleLevel(tH, sR, uv1(xy), lod).r * HM;
  let h2 = textureSampleLevel(tH, sR, uv2(xy), max(lod - 0.5, 0.0)).r * HM * S2;
  var o: VO; let wp = vec3f(xy, dune(xy) + c * max(h1, h2) * seaK(r)); o.pos = u.vp * vec4f(wp, 1.0); o.wp = wp; o.n = n; o.c = c;
  return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  let p = i.wp.xy; let r = length(p); let nm = normalize(i.n);
  let tone = 0.96 + 0.04 * sin(p.x * 0.05 + 1.0) * sin(p.y * 0.07 + 2.0);
  var col = sandShade(nm) * tone;
  let a1 = textureSampleBias(tA, sR, uv1(p), 0.7); let a2 = textureSampleBias(tA, sR, uv2(p), 0.7);
  let d1 = textureSampleBias(tD, sR, uv1(p), 0.7); let d2 = textureSampleBias(tD, sR, uv2(p), 0.7);
  let w2 = smoothstep(-0.02, 0.02, a2.y * S2 - a1.y);                     // which of the two layers is on top here
  let ao = mix(1.0, mix(a1.x, a2.x, w2), 0.8); let rimv = mix(d1.z, d2.z, w2); let hh = mix(a1.y, a2.y * S2, w2) * HM;
  let n2 = d2.xy * 2.0 - 1.0;
  let nd = mix(d1.xy * 2.0 - 1.0, vec2f(RC * n2.x + RS * n2.y, -RS * n2.x + RC * n2.y), w2);
  let k = i.c * seaK(r);
  let n = normalize(vec3f(nm.xy + nd * k * mix(1.0, 0.6, smoothstep(70.0, 260.0, r)), sqrt(max(1.0 - dot(nd, nd), 0.03))));
  let vd = normalize(u.cam.xyz - i.wp);
  let tint = 0.5 + 0.5 * sin(p.x * 0.021 + 1.7 * sin(p.y * 0.017));
  let cc = bushShade(n, n, vd, ao, rimv * 0.6, tint, i.wp, 0.0);
  col = mix(col, cc, smoothstep(0.04, 0.30, k * hh));                      // the sand shows between the first mounds
  return vec4f(toSrgb(haze(col, i.wp)), 1.0);
}
`;
''')
rep("ground: mk(GROUND, [bgl0], [{ arrayStride: 8,", "ground: mk(GROUND, [bgl0, bglG], [{ arrayStride: 8,")
rep("pass.setPipeline(pipes.ground); pass.setVertexBuffer(0, gVB);", "pass.setPipeline(pipes.ground); pass.setBindGroup(1, bgG); pass.setVertexBuffer(0, gVB);")
rep("const FAR_R = +(Q.get('far') ?? 210);", "const FAR_R = +(Q.get('far') ?? (CARPET ? 62 : 210));")
rep("+(Q.get('n') ?? 900)", "+(Q.get('n') ?? (CARPET ? 420 : 900))")
rep("const CARPET = +(Q.get('carpet') ?? 0);", "const CARPET = +(Q.get('carpet') ?? 1);")



# ------------------------------------------------------------------ study: fill-rate probe (?od=1)
# Only the bushes are drawn, additive (1/32 per layer), no depth test: the image is the depth complexity of the bushes.
# ?od=2: same with the depth test on and flat output = which pixels the bushes finally cover.
rep("const forms = [];", "const OD = +(new URLSearchParams(location.search).get('od') ?? 0);\nconst forms = [];")
rep("const BUSH = COMMON + /* wgsl */`", "const odFs = (code) => OD ? code.replace('@fragment fn fs(i: VO) -> @location(0) vec4f', 'fn fs_real(i: VO) -> vec4f') + ' @fragment fn fs(i: VO) -> @location(0) vec4f { return vec4f(1.0 / 32.0); } ' : code;" + chr(10) + "const BUSH = COMMON + /* wgsl */`")
rep("    bush: mk(BUSH, [bgl0, bgl1], [], 'none'),",
    "    bush: OD ? null : mk(BUSH, [bgl0, bgl1], [], 'none'),")
rep("  const mb = device.createShaderModule({ code: BAKED });", "  const mb = device.createShaderModule({ code: odFs(BAKED) });")
rep("""    fragment: { module: mb, entryPoint: 'fs', targets: [{ format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' }, multisample: { count: sampleCount } });""",
"""    fragment: { module: mb, entryPoint: 'fs', targets: [OD === 1 ? odTarget : { format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: OD === 1 ? 'always' : 'less' }, multisample: { count: sampleCount } });
  if (OD) {
    const mv = device.createShaderModule({ code: odFs(BUSH) });
    pipes.bush = device.createRenderPipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: [bgl0, bgl1] }),
      vertex: { module: mv, entryPoint: 'vs' }, fragment: { module: mv, entryPoint: 'fs', targets: [OD === 1 ? odTarget : { format }] },
      primitive: { topology: 'triangle-list', cullMode: 'none' },
      depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: OD === 1 ? 'always' : 'less' }, multisample: { count: sampleCount } });
  }""")
rep("function makePipes() {", "const odTarget = { format, blend: { color: { srcFactor: 'one', dstFactor: 'one', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one', operation: 'add' } } };\nfunction makePipes() {")
rep("    pass.setPipeline(pipes.ground); pass.setBindGroup(1, bgG);", "    if (OD) continue;\n    pass.setPipeline(pipes.ground); pass.setBindGroup(1, bgG);")
rep("let pipes = null, sampleCount = 4;", "let pipes = null, sampleCount = OD ? 1 : 4;")
rep("if (Q.has('grown')) $('grown').checked = true;", "if (Q.has('grown')) $('grown').checked = true;\nif (Q.has('quest')) $('quest').checked = true;\nif (Q.has('pd')) $('pd').value = Q.get('pd');")



# ?od=3: additive WITH the depth test in draw order = fragments really shaded with early-z.  ?sort=1: triangles of every
# mesh reordered outside-in (static, free).  ?sort=2: also the instances front to back.
src = src.replace("OD === 1 ? odTarget : { format }", "(OD === 1 || OD === 3) ? odTarget : { format }")
rep("const forms = [];", """const SORT = +(new URLSearchParams(location.search).get('sort') ?? 0);
function sortTris(posF, ixBuf) {
  const ix = new Uint32Array(ixBuf), n = ix.length / 3, key = new Float32Array(n), ord = new Uint32Array(n);
  let zmax = 0; for (let v = 2; v < posF.length; v += 3) zmax = Math.max(zmax, posF[v]);
  const zc = 0.45 * zmax;
  for (let t = 0; t < n; t++) { let d = 0; for (let k = 0; k < 3; k++) { const v = ix[t * 3 + k] * 3; d += Math.hypot(posF[v], posF[v + 1], posF[v + 2] - zc); } key[t] = d; ord[t] = t; }
  ord.sort((a, b) => key[b] - key[a]);
  const out = new Uint32Array(ix.length); for (let t = 0; t < n; t++) out.set(ix.subarray(ord[t] * 3, ord[t] * 3 + 3), t * 3);
  return out.buffer;
}
const forms = [];""")
rep("uv: gpuBuf(uv, GPUBufferUsage.VERTEX), idx: gpuBuf(ix, GPUBufferUsage.INDEX),",
    "uv: gpuBuf(uv, GPUBufferUsage.VERTEX), idx: gpuBuf(SORT ? sortTris(new Float32Array(p), ix) : ix, GPUBufferUsage.INDEX),")
rep("attr: gpuBuf(attr, GPUBufferUsage.STORAGE), idx: gpuBuf(idx, GPUBufferUsage.INDEX),",
    "attr: gpuBuf(attr, GPUBufferUsage.STORAGE), idx: gpuBuf(SORT ? sortTris(new Float32Array(pos, (meta.nk - 1) * L.verts * 12, L.verts * 3), idx) : idx, GPUBufferUsage.INDEX),")
rep("  for (const bsh of bushes) {", "  if (SORT >= 2) bushes.sort((a, b) => Math.hypot(a.x - camPos[0], a.y - camPos[1]) - Math.hypot(b.x - camPos[0], b.y - camPos[1]));\n  for (const bsh of bushes) {")


src += """
// study helper: save the current frame as docs/arbusto-attract/estudio/<name>.png (needs serve_estudio.py)
window.__shot = (name) => new Promise((res) => requestAnimationFrame(() => canvas.toBlob((b) =>
  fetch('/shot/' + name + '.png', { method: 'POST', body: b }).then(() => res($('stats').textContent)))));
"""
out = ROOT / 'web/arbusto-lab-estudio/main.js'
out.write_text(src, encoding='utf-8')
print('written', out, len(src))
