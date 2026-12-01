// Bush Field Lab (WebGPU) - a field of cloth-simulated bushes, to judge cost on the Quest browser.
// Same pieces as the Unreal plan: instanced meshes, 3 LODs by distance, growth = vertex animation (32 keys, the
// smoothed cloth sim), life = material WPO (slow travelling sines, strongest at the rims), own unlit shader
// (virtual light in the material, hemisphere gradient, baked AO toward a light cavity tint), no scene lights/shadows.
// Quest mode renders 2 eyes at the Quest 3 eye-buffer size with MSAA, like the headset.

const $ = (id) => document.getElementById(id);
const errBox = $('err');
function fail(msg) { errBox.style.display = 'flex'; errBox.textContent = msg; throw new Error(msg); }
if (!navigator.gpu) fail('WebGPU is not available in this browser (on the Quest it needs http://localhost via adb reverse).');

const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
if (!adapter) fail('No WebGPU adapter.');
const hasTS = adapter.features.has('timestamp-query');
const device = await adapter.requestDevice({ requiredFeatures: hasTS ? ['timestamp-query'] : [] });
const canvas = $('c');
const ctx = canvas.getContext('webgpu');
const format = navigator.gpu.getPreferredCanvasFormat();
ctx.configure({ device, format, alphaMode: 'opaque' });

// ---------------------------------------------------------------- data
// Each FORM (a different cloth simulation) has: 3 VAT LODs (growth), a baked NEAR low-poly and a baked FAR low-poly.
// Forms that are not exported yet are skipped. Weights = share of the field.
// new forms (low wide mounds of parallel sheets); ?old=1 shows the first three; ?solo=<name> = one plant to orbit
const QS = new URLSearchParams(location.search);
const SOLO = QS.get('solo');
const SECTOR = +(QS.get('sector') || 360), SECTOR_C = -0.30;   // wedge centred on the sun azimuth
const FORMS_WANTED = SOLO ? [[SOLO, 1]] : QS.get('old')
  ? [['flor_chica', 0.40], ['flor14', 0.35], ['flor_grande', 0.25]]
  : [['flor_monticulo', 0.40], ['flor_ola', 0.30], ['flor_abanico', 0.30]];
async function bin(path) { const r = await fetch(path); if (!r.ok) fail('missing ' + path); return r.arrayBuffer(); }
async function exists(path) { try { return (await fetch(path, { method: 'HEAD' })).ok; } catch { return false; } }
function gpuBuf(data, usage) {
  const b = device.createBuffer({ size: Math.max(16, Math.ceil(data.byteLength / 4) * 4), usage: usage | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(b, 0, data); return b;
}
// petal grid of each sim (discs, layers per disc, rows centre->rim, columns): a petal = one cloth disc (2026-11-24)
const GRID = { flor_monticulo: [9, 4, 16, 56], flor_ola: [6, 4, 16, 56], flor_abanico: [12, 3, 16, 56] };
const lodGrid = (g, i) => { const [nd, nl, nr, nt] = g;          // export_web sub_grid: LOD1 every 2nd column, LOD2 every 2nd row (+rim), 1 layer
  return i === 0 ? [nd, nl, nr, nt] : i === 1 ? [nd, nl, nr, nt / 2] : [nd, 1, Math.ceil(nr / 2) + ((nr - 1) % 2 ? 1 : 0), nt / 4]; };
// review: ?loop=1 -> every bush cycles entry / hold / exit / rest like the Unreal test level (no baked swap)
const LOOP = QS.get('loop') === '1';
const PET = { st: +(QS.get('stagger') || 0.65), birth: +(QS.get('birth') || 0.55), hold: +(QS.get('hold') || 6),
              exit: +(QS.get('exit') || 12), rest: +(QS.get('rest') || 3), droop: +(QS.get('droop') || 0.10) };
const MAXI = 8192;
const mkInst = () => ({ inst: device.createBuffer({ size: MAXI * 32, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST }),
                        cpu: new Float32Array(MAXI * 8), count: 0 });
async function tex(path) {
  const bmp = await createImageBitmap(await (await fetch(path)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const t = device.createTexture({ size: [bmp.width, bmp.height], format: 'rgba8unorm',
    usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.RENDER_ATTACHMENT });
  device.queue.copyExternalImageToTexture({ source: bmp }, { texture: t }, [bmp.width, bmp.height]);
  return t;
}
async function loadBaked(name, tag) {
  if (!(await exists(`./data/${name}_${tag}.json`))) return null;
  const bk = await (await fetch(`./data/${name}_${tag}.json`)).json();
  const [p, uv, ix] = await Promise.all(['_pos', '_uv', '_idx'].map((s) => bin(`./data/${name}_${tag}${s}.bin`)));
  return { tris: bk.tris, verts: bk.verts, baked: true,
    pos: gpuBuf(p, GPUBufferUsage.VERTEX), uv: gpuBuf(uv, GPUBufferUsage.VERTEX), idx: gpuBuf(ix, GPUBufferUsage.INDEX),
    nrm: await tex(`./data/${name}_${tag}_nrm.png`), maps: await tex(`./data/${name}_${tag}_maps.png`), ...mkInst() };
}
async function loadForm(name, weight) {
  const meta = await (await fetch(`./data/${name}.json`)).json();
  const lods = [];
  for (let i = 0; i < meta.lods.length; i++) {
    const pre = `./data/${name}_lod${i}`;
    const [pos, nrm, attr, idx] = await Promise.all(['_pos', '_nrm', '_attr', '_idx'].map((s) => bin(pre + s + '.bin')));
    const L = meta.lods[i];
    const g = lodGrid(GRID[name] || [1, 1, 1, L.verts], i);
    if (g[0] * g[1] * g[2] * g[3] !== L.verts) console.warn('grid mismatch', name, i, g, L.verts);
    const lodU = new Uint32Array([L.verts, meta.nk, 0, 0, g[0], g[1], g[2], g[3]]); new Float32Array(lodU.buffer)[2] = meta.key_exp;
    lods.push({ verts: L.verts, tris: L.tris,
      pos: gpuBuf(pos, GPUBufferUsage.STORAGE), nrm: gpuBuf(nrm, GPUBufferUsage.STORAGE),
      attr: gpuBuf(attr, GPUBufferUsage.STORAGE), idx: gpuBuf(idx, GPUBufferUsage.INDEX),
      lodU: gpuBuf(lodU, GPUBufferUsage.UNIFORM), ...mkInst() });
  }
  return { name, weight, meta, lods, near: await loadBaked(name, 'baked'), mid: await loadBaked(name, 'mid'),
           far: await loadBaked(name, 'far') };
}
const forms = [];
for (const [n, w] of FORMS_WANTED) if (await exists(`./data/${n}.json`)) forms.push(await loadForm(n, w));
if (!forms.length) fail('no bush data in ./data');

// ---------------------------------------------------------------- shaders
const COMMON = /* wgsl */`
struct U { vp: mat4x4f, cam: vec4f, p0: vec4f, light: vec4f, ivp: mat4x4f, sh: vec4f, sh2: vec4f };   // p0: time, growDur, wpoAmp, haze
struct Pal { shadow: vec4f, mid: vec4f, light: vec4f, term: vec4f, rim: vec4f, ambTop: vec4f, ambBot: vec4f, alt: vec4f,
             skyTop: vec4f, skyHor: vec4f, sand: vec4f, sandDark: vec4f };
@group(0) @binding(0) var<uniform> u: U;
@group(0) @binding(1) var<uniform> pal: Pal;
fn dune(p: vec2f) -> f32 {
  let r = length(p); let m = smoothstep(6.0, 30.0, r);
  return m * (0.9 * sin(0.045 * p.x + 0.03 * p.y + 1.0) + 0.5 * sin(0.09 * p.y - 0.04 * p.x + 2.0)
            + 0.25 * sin(0.17 * p.x + 0.11 * p.y));
}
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
// N: shading normal (already two-sided), Nsoft: radial from the bush centre, ao: baked, op: object position
// SOFT MATTE, after the references: the light is almost sky-like (very wrapped, no terminator band, no rim
// highlight), and what changes across the form is COLOUR, not value: away from the sun pink-lilac (nearly as
// light), toward it peach then cream; folds warm coral (never dark); thin rims cream, warming to orange against
// the low sun (fake transmission). The shading normal is pulled toward the big form so small folds do not make
// fine light/dark streaks (that is what read as metal).
fn shade0(Nin: vec3f, Nsoft: vec3f, V: vec3f, ao: f32, tint: f32, op: vec3f, gfade: f32, rr: f32) -> vec3f {
  // LUMINOUS MATTE (fake translucency, still opaque): values stay high and the colour gets MORE saturated toward
  // the shadow (like a petal or skin), never darker-grey; thin sheets light up in peach when the low sun is behind
  // them; folds are lively coral, not brown.
  let N = normalize(mix(Nin, Nsoft, 0.55));
  let L = u.light.xyz;
  let ndl = dot(N, L);
  let w = clamp((ndl + 0.9) / 1.9, 0.0, 1.0);
  let d = w * w * (3.0 - 2.0 * w);
  let mid = mix(pal.mid.xyz, pal.alt.xyz, tint * 0.5);
  var c = mix(pal.shadow.xyz, mid, smoothstep(0.0, 0.6, d));
  c = mix(c, pal.light.xyz, smoothstep(0.55, 1.0, d));
  // light through the sheets: strongest looking toward the sun, on the faces turned away from it, more at the rims
  let edge = smoothstep(0.7, 1.0, rr);
  let thin = 0.45 + 0.55 * edge;
  let toward = pow(clamp(dot(-V, L) * 0.5 + 0.5, 0.0, 1.0), 2.5);
  let through = clamp(0.35 - ndl * 0.65, 0.0, 1.0) * thin * toward;
  c = mix(c, pal.rim.xyz, clamp(through * 0.8, 0.0, 0.85));
  c = mix(c, pal.term.xyz, (1.0 - ao) * 0.6);                      // folds: lively coral
  c = mix(c, pal.light.xyz, edge * 0.18);                           // rims a touch creamier
  c *= 1.0 + 0.012 * grain3(op * 120.0) * gfade;
  return c;
}
// ================= shading study (web/arbusto-lab-sombreado) =================
// E: position inside the plant, normalised by its size (unit ellipsoid, centre of the plant = 0, yaw applied).
// model A: the plant as ONE ball (radial normal only) + coloured folds
fn shadeA(E: vec3f, ao: f32) -> vec3f {
  let Nb = normalize(E + vec3f(0.0, 0.0, 0.15));
  let t = smoothstep(-0.85, 0.85, dot(Nb, u.light.xyz) + 0.2 * Nb.z);
  var c = mix(pal.shadow.xyz, pal.mid.xyz, smoothstep(0.0, 0.55, t));
  c = mix(c, pal.light.xyz, smoothstep(0.45, 1.0, t));
  return c * mix(vec3f(1.0), pal.term.xyz, (1.0 - ao) * 0.8);
}
// model B: "physical" sky hemisphere + wrapped sun on a half-smoothed normal + transmission
fn shadeB(Nin: vec3f, E: vec3f, V: vec3f, ao: f32, rr: f32) -> vec3f {
  let L = u.light.xyz;
  let Nb = normalize(E + vec3f(0.0, 0.0, 0.15));
  let N = normalize(mix(Nin, Nb, 0.5));
  let sun = clamp((dot(N, L) + 0.5) / 1.5, 0.0, 1.0);
  let sky = mix(vec3f(0.62, 0.36, 0.36), vec3f(0.60, 0.50, 0.62), N.z * 0.5 + 0.5);
  let alb = vec3f(1.0, 0.62, 0.50);
  var c = alb * (sky * 0.95 + vec3f(1.0, 0.72, 0.42) * sun * sun * 0.85);
  let toward = pow(clamp(dot(-V, L) * 0.5 + 0.5, 0.0, 1.0), 2.0);
  c += vec3f(0.9, 0.35, 0.16) * clamp(-dot(Nin, L), 0.0, 1.0) * (0.3 + 0.7 * smoothstep(0.7, 1.0, rr)) * toward * 0.5;
  return c * mix(vec3f(1.0), pal.term.xyz, (1.0 - ao) * 0.8);
}
// model C (chosen): LIGHT AT THE SCALE OF THE PLANT + soft lamina detail on top.
fn shadeC(Nin: vec3f, E: vec3f, V: vec3f, ao: f32, tint: f32, rr: f32) -> vec3f {
  let L = u.light.xyz;
  // 1. the plant as a volume: a ball (radial normal) + a plane that sweeps the plant along the light, so the laminae
  //    INSIDE the far half are in shade too, whatever their own normal says
  let Nb = normalize(E + vec3f(0.0, 0.0, 0.15));
  let kBall = dot(Nb, L);
  let kSweep = clamp(dot(E, L), -1.0, 1.0);
  // 2. the lamina itself (small scale): a minority vote, so folds model the light without streaking
  let kLam = dot(Nin, L);
  // 3. the sky: tops get more light than undersides
  let k = u.sh.x * kBall + u.sh.y * kSweep + u.sh.z * kLam + u.sh.w * Nb.z;
  let t = smoothstep(-0.8, 0.8, k);                    // very wide terminator: no band
  if (u.sh2.w > 0.5) { return vec3f(t * t); }
  // colour ramp: shadow (rose below, lilac-pink on top: the sky fills it) -> saturated coral-peach body -> peach-cream
  let sh = mix(pal.ambBot.xyz, pal.ambTop.xyz, smoothstep(-0.5, 0.8, E.z));
  let mid = mix(pal.mid.xyz, pal.alt.xyz, tint * 0.35);
  var c = mix(sh, mid, smoothstep(0.0, 0.55, t));
  c = mix(c, pal.light.xyz, smoothstep(0.45, 1.0, t));
  // folds: multiply by a warm tint -> darker AND more saturated (glowing coral), never grey
  c *= mix(vec3f(1.0), pal.term.xyz, (1.0 - ao) * u.sh2.x);
  // thin rims: light through the sheet on the shade side when looking toward the sun; a cream edge on the lit side
  let edge = smoothstep(0.7, 1.0, rr);
  let toward = pow(clamp(dot(-V, L) * 0.5 + 0.5, 0.0, 1.0), 2.0);
  let through = clamp(0.2 - kLam, 0.0, 1.0) * (0.12 + 0.88 * edge) * toward * smoothstep(-0.85, 0.05, kSweep);
  c = mix(c, pal.rim.xyz, through * u.sh2.y);
  c = mix(c, pal.light.xyz, edge * t * u.sh2.z);
  return c;
}
fn bushShade(Nin: vec3f, Nsoft: vec3f, V: vec3f, ao: f32, tint: f32, op: vec3f, gfade: f32, rr: f32, E: vec3f) -> vec3f {
  let m = u.light.w;
  if (m < 0.5) { return shade0(Nin, Nsoft, V, ao, tint, op, gfade, rr); }
  var c: vec3f;
  if (m < 1.5) { c = shadeA(E, ao); } else if (m < 2.5) { c = shadeB(Nin, E, V, ao, rr); } else { c = shadeC(Nin, E, V, ao, tint, rr); }
  return c * (1.0 + 0.012 * grain3(op * 120.0) * gfade);
}
fn toSrgb(c: vec3f) -> vec3f { let x = c / (vec3f(1.0) + 0.04 * c); return pow(clamp(x, vec3f(0.0), vec3f(1.0)), vec3f(1.0 / 2.2)); }
fn haze(col: vec3f, wp: vec3f) -> vec3f {
  let d = length(wp - u.cam.xyz);
  let v = normalize(wp - u.cam.xyz);
  let hz = mix(pal.skyHor.xyz, pal.light.xyz, pow(clamp(dot(v, u.light.xyz), 0.0, 1.0), 5.0) * 0.55);
  return mix(col, hz, 1.0 - exp(-d / u.p0.w));
}
`;
const BUSH = COMMON + /* wgsl */`
struct Inst { a: vec4f, b: vec4f };            // a: pos.xyz, yaw   b: scale, birth, tint, -
struct LodU { nv: u32, nk: u32, keyExp: f32, pad: u32, nd: u32, nl: u32, nr: u32, nt: u32 };
@group(1) @binding(0) var<storage, read> vpos: array<f32>;
@group(1) @binding(1) var<storage, read> vnrm: array<u32>;
@group(1) @binding(2) var<storage, read> vattr: array<vec2f>;
@group(1) @binding(3) var<storage, read> inst: array<Inst>;
@group(1) @binding(4) var<uniform> L: LodU;
fn P(k: u32, v: u32) -> vec3f { let i = (k * L.nv + v) * 3u; return vec3f(vpos[i], vpos[i + 1u], vpos[i + 2u]); }
fn N(k: u32, v: u32) -> vec3f { return unpack4x8snorm(vnrm[k * L.nv + v]).xyz; }
fn CR(kp: f32, v: u32) -> vec3f {                       // Catmull-Rom over the keys (keys evenly spaced along the motion)
  let kf = f32(L.nk - 1u) * kp;
  let k1 = min(u32(floor(kf)), L.nk - 2u); let f = clamp(kf - f32(k1), 0.0, 1.0);
  let k0 = select(k1 - 1u, 0u, k1 == 0u); let k2 = k1 + 1u; let k3 = min(k1 + 2u, L.nk - 1u);
  let P0 = P(k0, v); let P1 = P(k1, v); let P2 = P(k2, v); let P3 = P(k3, v); let f2 = f * f;
  return 0.5 * (2.0 * P1 + (P2 - P0) * f + (2.0 * P0 - 5.0 * P1 + 4.0 * P2 - P3) * f2 + (3.0 * P1 - P0 - 3.0 * P2 + P3) * f2 * f);
}
fn NK(kp: f32, v: u32) -> vec3f { let kf = f32(L.nk - 1u) * kp; let k1 = min(u32(floor(kf)), L.nk - 2u);
  return mix(N(k1, v), N(k1 + 1u, v), clamp(kf - f32(k1), 0.0, 1.0)); }
fn ease(x: f32) -> f32 { return x * x * (6.0 - 8.0 * x + 3.0 * x * x); }
fn sst(x: f32) -> f32 { return x * x * x * (x * (x * 6.0 - 15.0) + 10.0); }
struct VO { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) n: vec3f, @location(2) ar: vec2f, @location(3) tint: f32,
            @location(4) op: vec3f, @location(5) ns: vec3f, @location(6) e: vec3f };
@vertex fn vs(@builtin(vertex_index) vid: u32, @builtin(instance_index) iid: u32) -> VO {
  let I = inst[iid];
  let t = u.p0.x; let gdur = u.p0.y;
  let age = t - I.b.y;
  // 2026-11-24 v3 (Beltran: "it is just a change of scale; it should grow from 0 forming its petals"): every PETAL (one
  // cloth disc of the sim) is born on its own, centre/top first, and grows FROM ITS BASE: its visible length goes 0 -> 1 by
  // reading the vertex nearer the centre of the same petal (row * Lp), so new cloth appears at the rim, while it ruffles
  // along the baked sim (same petal time). Exit = the inverse, outer petals first, sagging a little on the way in.
  var tg = clamp(age / gdur, 0.0, 1.0); var te = 0.0;
  if (${LOOP ? 1 : 0} == 1) {
    let cyc = gdur + ${PET.hold.toFixed(3)} + ${PET.exit.toFixed(3)} + ${PET.rest.toFixed(3)};
    let a = age - floor(age / cyc) * cyc;
    tg = clamp(a / gdur, 0.0, 1.0); te = clamp((a - gdur - ${PET.hold.toFixed(3)}) / ${PET.exit.toFixed(3)}, 0.0, 1.0);
  }
  let ST = ${PET.st.toFixed(3)};
  let lf = f32(vid / (L.nr * L.nt * L.nl)) / max(f32(L.nd) - 1.0, 1.0);
  let sp = ease(clamp((tg - ST * lf) / (1.0 - ST), 0.0, 1.0));
  let ep = sst(clamp((te - ST * (1.0 - lf)) / (1.0 - ST), 0.0, 1.0));
  let sg = sp * (1.0 - ep);
  let Lp = smoothstep(0.0, ${PET.birth.toFixed(3)}, sg);
  let row = (vid / L.nt) % L.nr;
  let reff = f32(row) * Lp; let ra = u32(floor(reff)); let fr = reff - f32(ra); let rb = min(ra + 1u, L.nr - 1u);
  let base = vid - row * L.nt;
  var p = mix(CR(sg, base + ra * L.nt), CR(sg, base + rb * L.nt), fr);
  var n = normalize(mix(NK(sg, base + ra * L.nt), NK(sg, base + rb * L.nt), fr) + vec3f(1e-5));
  let em = 0.25 + 0.75 * smoothstep(0.0, 0.4, tg) * (1.0 - smoothstep(0.75, 1.0, te));
  let ar = vattr[vid];
  // life: material WPO along the normal, strongest at the rims, fades in after the growth
  let life = smoothstep(0.55, 1.0, tg) * (1.0 - smoothstep(0.0, 0.5, te));   // after the entry, gone in the exit
  p.z -= ${PET.droop.toFixed(3)} * pow(ar.y, 1.5) * 4.0 * ep * (1.0 - ep);
  let rest = P(L.nk - 1u, vid);
  let w = pow(clamp((ar.y - 0.35) / 0.65, 0.0, 1.0), 1.5);
  let s = sin(dot(rest, vec3f(4.0, 2.5, 3.0)) - 0.9 * t + I.b.z * 6.0)
        + 0.6 * sin(dot(rest, vec3f(-2.5, 3.5, -2.0)) - 0.6 * t + 1.3);
  p += n * (u.p0.z * w * s / 1.6 * life);
  let c = cos(I.a.w); let sn = sin(I.a.w);
  // emergence: grow from its BASE on the sand. The pivot is where the instance meets the ground
  // (the origin is sunk SINK * height below it; height/2 travels in fract(b.w)), so the bud is born sitting on the sand,
  // not under it, and the plant spreads out from there while its lower part settles into the ground.
  let pivot = vec3f(0.0, 0.0, 2.0 * 0.40 * fract(I.b.w));
  p = pivot + (p - pivot) * (0.01 + 0.99 * em);
  let ps = p * I.b.x;
  let wp = I.a.xyz + vec3f(c * ps.x - sn * ps.y, sn * ps.x + c * ps.y, ps.z);
  var o: VO;
  o.pos = u.vp * vec4f(wp, 1.0);
  o.wp = wp; o.n = vec3f(c * n.x - sn * n.y, sn * n.x + c * n.y, n.z); o.ar = ar; o.tint = I.b.z; let fx = vec2f(floor(I.b.w) / 100.0, fract(I.b.w)); let q0 = p - vec3f(0.0, 0.0, fx.y); o.e = vec3f(c * q0.x - sn * q0.y, sn * q0.x + c * q0.y, q0.z) / vec3f(fx.x, fx.x, fx.y);
  o.op = p; let r0 = p - vec3f(0.0, 0.0, 0.32); o.ns = vec3f(c * r0.x - sn * r0.y, sn * r0.x + c * r0.y, r0.z);
  return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  var n = normalize(i.n);
  let vd = normalize(u.cam.xyz - i.wp);
  var ns = normalize(i.ns);
  if (dot(n, vd) < 0.0) { n = -n; }                      // two-sided
  if (dot(ns, n) < 0.0) { ns = -ns; }
  // contact with the sand: the lowest part of the bush is occluded by the ground (reads as resting on it)
  let hgt = i.wp.z - dune(i.wp.xy);
  let ao = clamp(i.ar.x, 0.0, 1.0) * mix(0.45, 1.0, smoothstep(0.0, 0.35, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let col = bushShade(n, ns, vd, ao, i.tint, i.op, gfade, i.ar.y, i.e);
  return vec4f(toSrgb(haze(col, i.wp)), 1.0);
}
`;
// the grown bush: decimated low-poly + baked object-space normals + baked (AO, rim) maps; only the WPO life moves
const BAKED = COMMON + /* wgsl */`
struct Inst { a: vec4f, b: vec4f };
@group(1) @binding(0) var<storage, read> inst: array<Inst>;
@group(1) @binding(1) var tNrm: texture_2d<f32>;
@group(1) @binding(2) var tMaps: texture_2d<f32>;
@group(1) @binding(3) var smp: sampler;
struct VO { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) uv: vec2f, @location(2) tint: f32,
            @location(3) op: vec3f, @location(4) cs: vec2f, @location(5) @interpolate(flat) fx: vec2f };
@vertex fn vs(@location(0) pos: vec3f, @location(1) uv: vec2f, @builtin(instance_index) iid: u32) -> VO {
  let I = inst[iid];
  let t = u.p0.x;
  let n = textureSampleLevel(tNrm, smp, uv, 0.0).xyz * 2.0 - 1.0;
  let rr = textureSampleLevel(tMaps, smp, uv, 0.0).y;
  let w = pow(clamp((rr - 0.35) / 0.65, 0.0, 1.0), 1.5);
  let s = sin(dot(pos, vec3f(4.0, 2.5, 3.0)) - 0.9 * t + I.b.z * 6.0)
        + 0.6 * sin(dot(pos, vec3f(-2.5, 3.5, -2.0)) - 0.6 * t + 1.3);
  let p = pos + n * (u.p0.z * w * s / 1.6);
  let c = cos(I.a.w); let sn = sin(I.a.w);
  let ps = p * I.b.x;
  let wp = I.a.xyz + vec3f(c * ps.x - sn * ps.y, sn * ps.x + c * ps.y, ps.z);
  var o: VO; o.pos = u.vp * vec4f(wp, 1.0); o.wp = wp; o.uv = uv; o.tint = I.b.z; o.op = p; o.cs = vec2f(c, sn); o.fx = vec2f(floor(I.b.w) / 100.0, fract(I.b.w));
  return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  let no = textureSample(tNrm, smp, i.uv).xyz * 2.0 - 1.0;
  let mp = textureSample(tMaps, smp, i.uv);
  let c = i.cs.x; let sn = i.cs.y;
  var n = normalize(vec3f(c * no.x - sn * no.y, sn * no.x + c * no.y, no.z));
  let vd = normalize(u.cam.xyz - i.wp);
  if (dot(n, vd) < 0.0) { n = -n; }
  let r0 = i.op - vec3f(0.0, 0.0, 0.32);
  var ns = normalize(vec3f(c * r0.x - sn * r0.y, sn * r0.x + c * r0.y, r0.z));
  if (dot(ns, n) < 0.0) { ns = -ns; }
  let hgt = i.wp.z - dune(i.wp.xy);
  let ao = clamp(mp.x, 0.0, 1.0) * mix(0.45, 1.0, smoothstep(0.0, 0.35, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  let q0 = i.op - vec3f(0.0, 0.0, i.fx.y);
  let E = vec3f(c * q0.x - sn * q0.y, sn * q0.x + c * q0.y, q0.z) / vec3f(i.fx.x, i.fx.x, i.fx.y);
  let col = bushShade(n, ns, vd, ao, i.tint, i.op, gfade, mp.y, E);
  return vec4f(toSrgb(haze(col, i.wp)), 1.0);
}
`;
const GROUND = COMMON + /* wgsl */`
struct VO { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) n: vec3f };
@vertex fn vs(@location(0) xy: vec2f) -> VO {
  let h = dune(xy); let e = 0.25;
  let n = normalize(vec3f(dune(xy - vec2f(e, 0.0)) - dune(xy + vec2f(e, 0.0)), dune(xy - vec2f(0.0, e)) - dune(xy + vec2f(0.0, e)), 2.0 * e));
  var o: VO; let wp = vec3f(xy, h); o.pos = u.vp * vec4f(wp, 1.0); o.wp = wp; o.n = n; return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  // wind ripples in the sand: a texture that shrinks with distance gives the eye the perspective
  let p = i.wp.xy;
  let d1 = normalize(vec2f(0.8, 0.6)); let d2 = normalize(vec2f(-0.3, 1.0));
  let w = sin(p.x * 0.31 + p.y * 0.17) * 1.2;
  let ph = dot(p, d1) * 7.5 + w + 0.8 * sin(dot(p, d2) * 1.3);
  let fade = exp(-length(i.wp - u.cam.xyz) / 22.0);
  let grad = d1 * 7.5 * cos(ph) * 0.010 * fade;
  let n = normalize(normalize(i.n) + vec3f(-grad, 0.0) * 4.0);
  let keyT = clamp((dot(n, u.light.xyz) + 0.6) / 1.6, 0.0, 1.0);
  let tone = 0.93 + 0.07 * sin(p.x * 0.05 + 1.0) * sin(p.y * 0.07 + 2.0);
  let col = mix(pal.sandDark.xyz, pal.sand.xyz, keyT) * tone;
  return vec4f(toSrgb(haze(col, i.wp)), 1.0);
}
`;
const CONTACT = COMMON + /* wgsl */`
struct Inst { a: vec4f, b: vec4f };
@group(1) @binding(3) var<storage, read> inst: array<Inst>;
struct VO { @builtin(position) pos: vec4f, @location(0) q: vec2f, @location(1) wp: vec3f, @location(2) k: f32 };
@vertex fn vs(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> VO {
  let I = inst[ii];
  let corners = array<vec2f, 6>(vec2f(-1, -1), vec2f(1, -1), vec2f(1, 1), vec2f(-1, -1), vec2f(1, 1), vec2f(-1, 1));
  let q = corners[vi];
  let age = u.p0.x - I.b.y; let g = clamp(age / u.p0.y, 0.0, 1.0);
  let grow = 1.0 - pow(1.0 - g, 3.0);
  let R = 0.62 * I.b.x * (0.25 + 0.75 * grow);
  let xy = I.a.xy + q * R;
  var o: VO; o.wp = vec3f(xy, dune(xy) + 0.012); o.pos = u.vp * vec4f(o.wp, 1.0); o.q = q; o.k = grow; return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  let r = length(i.q);
  let a = (exp(-r * r * 2.6) - exp(-2.6)) / (1.0 - exp(-2.6)) * 0.85 * i.k;   // soft contact shadow, no light needed
  let fog = exp(-length(i.wp - u.cam.xyz) / u.p0.w);
  return vec4f(toSrgb(mix(pal.shadow.xyz, pal.sandDark.xyz, 0.35)), clamp(a * fog, 0.0, 1.0));
}
`;
const SKY = COMMON + /* wgsl */`
struct VO { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs(@builtin(vertex_index) i: u32) -> VO {
  let x = f32((i << 1u) & 2u) * 2.0 - 1.0; let y = f32(i & 2u) * 2.0 - 1.0;
  var o: VO; o.pos = vec4f(x, y, 1.0, 1.0); o.ndc = vec2f(x, y); return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  // sky by VIEW DIRECTION (stays put when you look up/down or fly)
  let pw = u.ivp * vec4f(i.ndc, 1.0, 1.0);
  let dir = normalize(pw.xyz / pw.w - u.cam.xyz);
  let e = clamp(dir.z, 0.0, 1.0);
  // a wide, luminous horizon band (the haze colour) and a warm glow toward the low sun: the sea dissolves into it
  var c = mix(pal.skyHor.xyz, pal.skyTop.xyz, smoothstep(0.0, 0.55, e));
  let sunGlow = pow(clamp(dot(dir, u.light.xyz), 0.0, 1.0), 5.0);
  c = mix(c, pal.light.xyz, sunGlow * 0.55 * (1.0 - smoothstep(0.0, 0.6, e)));
  return vec4f(toSrgb(c), 1.0);
}
`;

// ---------------------------------------------------------------- palettes (sRGB 0-255 -> linear)
const lin = (c) => c.map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
// matte ramp colours (shadow -> mid -> light, terminator band, rim, sky/ground fill), like Alma's TestAlma preset
const PALS = {
  // measured on the references: peach #f4b398, coral #e29886 / #cb8176 in the folds, cream #f6cbb8, lilac #b698a4
  // calibrated against the references in CIELAB (tools/arbusto_attract/color_match.py): fold L50 C30 h30,
  // body L64 C30 h35, lit side L76 C30 h48; sky lilac on top, glowing peach at the horizon
  peach: { shadow: [236, 146, 150], mid: [248, 164, 130], light: [255, 222, 196], term: [216, 110, 98], rim: [255, 188, 140],
           ambTop: [240, 196, 184], ambBot: [214, 150, 160], alt: [242, 148, 162],
           skyTop: [186, 156, 178], skyHor: [252, 198, 166], sand: [214, 150, 156], sandDark: [186, 120, 132] },
  // shading study: shadow rose / body coral-peach / lit peach-cream, measured on the reference (ESTUDIO-SOMBREADO.md)
  peach2: { shadow: [198, 124, 126], mid: [241, 156, 124], light: [255, 214, 174], term: [226, 178, 170], rim: [255, 186, 136],
            ambTop: [198, 134, 160], ambBot: [204, 118, 116], alt: [232, 136, 132],
            skyTop: [186, 156, 178], skyHor: [252, 198, 166], sand: [214, 150, 156], sandDark: [186, 120, 132] },
  blue: { shadow: [78, 90, 200], mid: [144, 176, 238], light: [214, 228, 255], term: [140, 124, 240], rim: [221, 236, 255],
          ambTop: [213, 228, 255], ambBot: [120, 131, 208], alt: [120, 140, 236],
          skyTop: [14, 18, 30], skyHor: [26, 32, 50], sand: [30, 36, 54], sandDark: [16, 20, 32] },
};
const palBuf = device.createBuffer({ size: 12 * 16, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
function setPalette(name) {
  const p = PALS[name];
  const keys = ['shadow', 'mid', 'light', 'term', 'rim', 'ambTop', 'ambBot', 'alt', 'skyTop', 'skyHor', 'sand', 'sandDark'];
  const a = new Float32Array(48); keys.forEach((k, i) => a.set([...lin(p[k]), 1], i * 4));
  device.queue.writeBuffer(palBuf, 0, a);
}
setPalette('peach2');

// ---------------------------------------------------------------- pipelines
const UBO_STRIDE = 256;
const ubo = device.createBuffer({ size: UBO_STRIDE * 2, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
const bgl0 = device.createBindGroupLayout({ entries: [
  { binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform', hasDynamicOffset: true, minBindingSize: 208 } },
  { binding: 1, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
const bg0 = device.createBindGroup({ layout: bgl0, entries: [{ binding: 0, resource: { buffer: ubo, size: 208 } }, { binding: 1, resource: { buffer: palBuf } }] });
const ro = { type: 'read-only-storage' };
const bgl1 = device.createBindGroupLayout({ entries: [0, 1, 2, 3].map((b) => ({ binding: b, visibility: GPUShaderStage.VERTEX, buffer: ro }))
  .concat([{ binding: 4, visibility: GPUShaderStage.VERTEX, buffer: { type: 'uniform' } }]) });
const bglB = device.createBindGroupLayout({ entries: [
  { binding: 0, visibility: GPUShaderStage.VERTEX, buffer: ro },
  { binding: 1, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, texture: {} },
  { binding: 2, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, texture: {} },
  { binding: 3, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, sampler: {} }] });
const smp = device.createSampler({ magFilter: 'linear', minFilter: 'linear' });
for (const F of forms) {
  for (const l of F.lods) {
    l.bg = device.createBindGroup({ layout: bgl1, entries: [
      { binding: 0, resource: { buffer: l.pos } }, { binding: 1, resource: { buffer: l.nrm } }, { binding: 2, resource: { buffer: l.attr } },
      { binding: 3, resource: { buffer: l.inst } }, { binding: 4, resource: { buffer: l.lodU } }] });
  }
  const l2 = F.lods[2];
  for (const b of [F.near, F.mid, F.far]) {
    if (!b) continue;
    b.bg = device.createBindGroup({ layout: bglB, entries: [
      { binding: 0, resource: { buffer: b.inst } }, { binding: 1, resource: b.nrm.createView() },
      { binding: 2, resource: b.maps.createView() }, { binding: 3, resource: smp }] });
    // contact shadows of the baked instances reuse the VAT layout (only binding 3 = instances is read)
    b.contactBg = device.createBindGroup({ layout: bgl1, entries: [
      { binding: 0, resource: { buffer: l2.pos } }, { binding: 1, resource: { buffer: l2.nrm } }, { binding: 2, resource: { buffer: l2.attr } },
      { binding: 3, resource: { buffer: b.inst } }, { binding: 4, resource: { buffer: l2.lodU } }] });
  }
}
const allBuckets = () => forms.flatMap((F) => [...F.lods, F.near, F.mid, F.far].filter(Boolean));
let pipes = null, sampleCount = 4;
function makePipes() {
  const ms = { count: sampleCount };
  const ds = { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' };
  const mk = (code, layouts, buffers, cull, depth = ds) => {
    const m = device.createShaderModule({ code });
    return device.createRenderPipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: layouts }),
      vertex: { module: m, entryPoint: 'vs', buffers }, fragment: { module: m, entryPoint: 'fs', targets: [{ format }] },
      primitive: { topology: 'triangle-list', cullMode: cull }, depthStencil: depth, multisample: ms });
  };
  pipes = {
    bush: mk(BUSH, [bgl0, bgl1], [], 'none'),
    ground: mk(GROUND, [bgl0], [{ arrayStride: 8, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x2' }] }], 'none'),
    sky: mk(SKY, [bgl0], [], 'none', { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'less-equal' }),
  };
  // contact shadows: instanced soft discs on the sand, alpha blended, after the ground
  const mc = device.createShaderModule({ code: CONTACT });
  pipes.contact = device.createRenderPipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: [bgl0, bgl1] }),
    vertex: { module: mc, entryPoint: 'vs' },
    fragment: { module: mc, entryPoint: 'fs', targets: [{ format, blend: {
      color: { srcFactor: 'src-alpha', dstFactor: 'one-minus-src-alpha', operation: 'add' },
      alpha: { srcFactor: 'zero', dstFactor: 'one', operation: 'add' } } }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'less' }, multisample: { count: sampleCount } });
  // grown bushes: baked low-poly
  const mb = device.createShaderModule({ code: BAKED });
  pipes.baked = device.createRenderPipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: [bgl0, bglB] }),
    vertex: { module: mb, entryPoint: 'vs', buffers: [
      { arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] },
      { arrayStride: 8, attributes: [{ shaderLocation: 1, offset: 0, format: 'float32x2' }] }] },
    fragment: { module: mb, entryPoint: 'fs', targets: [{ format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' }, multisample: { count: sampleCount } });
}
makePipes();

// ---------------------------------------------------------------- ground mesh (polar, dense near the seat)
const GR = 90, GT = 128, gv = [], gi = [];
for (let k = 0; k < GR; k++) { const r = 160 * (k / (GR - 1)) ** 2; for (let j = 0; j < GT; j++) { const a = j / GT * Math.PI * 2; gv.push(r * Math.cos(a), r * Math.sin(a)); } }
for (let k = 0; k < GR - 1; k++) for (let j = 0; j < GT; j++) { const a = k * GT + j, b = k * GT + (j + 1) % GT, c = a + GT, d = b + GT; gi.push(a, b, d, a, d, c); }
const gVB = gpuBuf(new Float32Array(gv), GPUBufferUsage.VERTEX), gIB = gpuBuf(new Uint32Array(gi), GPUBufferUsage.INDEX), gCount = gi.length;
const dune = (x, y) => { const r = Math.hypot(x, y); const t = Math.min(1, Math.max(0, (r - 6) / 24)); const m = t * t * (3 - 2 * t);
  return m * (0.9 * Math.sin(0.045 * x + 0.03 * y + 1.0) + 0.5 * Math.sin(0.09 * y - 0.04 * x + 2.0) + 0.25 * Math.sin(0.17 * x + 0.11 * y)); };

// ---------------------------------------------------------------- the field (scatter + births in comet waves)
let bushes = [], tStart = 0;
const GROW_DUR = 10.0;                            // from 0 to fully open (the sim is 5.8 s, remapped in the shader)
function rand(s) { let x = s; return () => { x = (x * 1664525 + 1013904223) >>> 0; return x / 4294967296; }; }
// A FLOWERED FIELD (after the references): heroes that frame the view, then dense clusters of 4-10 plants
// (one big, smaller ones around, interleaved) laid in wavy bands (never a ring around the seat), every plant sunk
// about a third into the sand. A comet grows a whole cluster.
const SINK = 0.40;
// A SEA OF MOUNDS (after the reference): no visible ground. Plants on a jittered grid whose spacing is SMALLER than
// the plants (they overlap and interleave), sunk into the sand. Size grows with distance (about 1 m near, 2 m in the
// middle, 3-4 m far) so the sea reaches the horizon with few instances and reads as a texture of mounds out there.
// A few heroes frame the view. n = density factor (600 = default).
function scatter(n) {
  const R = rand(7); bushes = [];
  if (SOLO) {           // one plant, for the views of a form
    const ext = forms[0].meta.extent;
    bushes.push({ x: 0, y: 0, z: -SINK * ext[2] * 1.0, yaw: 0.6, sc: 1.0, rad: 0.5 * Math.max(ext[0], ext[1]), tint: 0.3, az: 0, r: 0,
                  form: 0, cluster: 0, fxw: Math.round(50 * Math.max(ext[0], ext[1])) + Math.min(0.5 * ext[2], 0.99) });
    regrow(); return;
  }
  const dens = n / 600;
  const pickForm = () => {
    const wsum = forms.reduce((s, F) => s + F.weight, 0); let pick = R() * wsum;
    for (let k = 0; k < forms.length; k++) { pick -= forms[k].weight; if (pick <= 0) return k; }
    return 0;
  };
  const add = (x, y, sc, cluster) => {
    const form = pickForm(); const ext = forms[form].meta.extent; const rad = 0.5 * Math.max(ext[0], ext[1]) * sc;
    const r = Math.hypot(x, y); if (r < 2.6 + rad * 0.6) return;            // the seat stays in a small clearing
    if (SECTOR < 360) {                     // ?sector=120: only a wedge in front of the seat (towards the sun) is planted
      const da = Math.atan2(Math.sin(Math.atan2(y, x) - SECTOR_C), Math.cos(Math.atan2(y, x) - SECTOR_C));
      if (Math.abs(da) > SECTOR * Math.PI / 360 + Math.atan2(rad, r)) return;
    }
    bushes.push({ x, y, z: dune(x, y) - SINK * ext[2] * sc, yaw: R() * 6.283, sc, rad, tint: R(), az: Math.atan2(y, x), r,
                  form, cluster, fxw: Math.round(50 * Math.max(ext[0], ext[1])) + Math.min(0.5 * ext[2], 0.99) });
  };
  // heroes
  [-0.55, 0.45, 2.55, 3.9].forEach((a, i) => add(Math.cos(a) * (7 + 4 * R()), Math.sin(a) * (7 + 4 * R()), 2.4 + 0.7 * R(), -1 - i));
  // rings of a jittered grid: [r0, r1, spacing (m), scale]
  const rings = [[3.0, 12, 0.95, 1.0], [12, 26, 1.9, 1.9], [26, 70, 3.6, 3.4]];
  let cl = 0;
  for (const [r0, r1, sp0, sc0] of rings) {
    const sp = sp0 / Math.sqrt(dens);
    for (let x = -r1; x <= r1; x += sp) for (let y = -r1; y <= r1; y += sp) {
      const jx = x + (R() - 0.5) * sp * 0.9, jy = y + (R() - 0.5) * sp * 0.9, r = Math.hypot(jx, jy);
      if (r < r0 || r >= r1) continue;
      add(jx, jy, sc0 * (0.7 + 0.6 * R()), cl + Math.floor(R() * 1e9) % 1);
    }
  }
  // a comet grows a patch: group plants by coarse cells
  for (const b of bushes) if (b.cluster >= 0) b.cluster = Math.floor(b.x / 6) * 1000 + Math.floor(b.y / 6);
  regrow();
}
function regrow() {
  tStart = performance.now() / 1000;
  // comet waves: one note grows one cluster (heroes are clusters of their own)
  const R = rand(11); const byC = new Map();
  for (const b of bushes) { if (!byC.has(b.cluster)) byC.set(b.cluster, []); byC.get(b.cluster).push(b); }
  const groups = [...byC.values()].map((g) => g.sort((p, q) => q.sc - p.sc));
  groups.forEach((g) => g.forEach((b, i) => { b.r = Math.hypot(b.x, b.y) + i * 1.5; }));   // the biggest first
  const order = groups.map((g, i) => [R(), i]).sort((p, q) => p[0] - q[0]).map((p) => p[1]);
  const fill = 45;
  order.forEach((gi_, w) => groups[gi_].forEach((b) => { b.birth = 1.0 + w * fill / groups.length + b.r / 9; }));
}
function growAllNow() {                    // review helper: every bush starts from 0 at the same time
  tStart = performance.now() / 1000; $('grown').checked = false;
  for (const b of bushes) b.birth = 0.5 + b.r / 40;
}
scatter(600);

// ---------------------------------------------------------------- camera, controls
let yaw = 0, pitch = -0.12, drag = null, autoLook = true;
const LAB = window.LAB = { model: 3, sh: [0.45, 0.35, 0.20, 0.30], sh2: [0.8, 0.6, 0.15, 0], light: [0.95, -0.30, 0.20],
  set(o) { if ('yaw' in o) yaw = o.yaw; if ('pitch' in o) pitch = o.pitch; if (o.pos) camPos = [...o.pos]; if ('model' in o) { LAB.model = o.model; setPalette(o.model === 0 ? 'peach' : 'peach2'); }
           if (o.light) LAB.light = o.light; if (o.sh) LAB.sh = o.sh; if (o.sh2) LAB.sh2 = o.sh2; if (o.pal) Object.assign(PALS.peach2, o.pal), setPalette('peach2'); },
  get() { return { yaw, pitch, camPos, bushes: bushes.slice(0, 400).map((b) => [b.x, b.y, b.sc, b.form]) }; } };
canvas.addEventListener('pointerdown', (e) => { drag = [e.clientX, e.clientY, yaw, pitch]; $('auto').checked = autoLook = false; });
addEventListener('pointerup', () => drag = null);
addEventListener('pointermove', (e) => { if (!drag) return; yaw = drag[2] - (e.clientX - drag[0]) * 0.004; pitch = Math.max(-1.2, Math.min(1.2, drag[3] - (e.clientY - drag[1]) * 0.004)); });
// free camera: WASD move, Q/E down/up, Shift faster, R back to the seat (1.2 m, the seated eye height)
const SEAT = [0, 0, 1.2]; let camPos = [...SEAT]; const keys = new Set();
addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  const k = e.key.toLowerCase(); keys.add(k); if (e.shiftKey) keys.add('shift');
  if (k === 'g') regrow();
  if (k === 'r') { camPos = [...SEAT]; pitch = -0.12; }
});
addEventListener('keyup', (e) => { keys.delete(e.key.toLowerCase()); if (!e.shiftKey) keys.delete('shift'); });
addEventListener('blur', () => keys.clear());
$('regrow').onclick = regrow;
$('growall').onclick = growAllNow;
$('n').onchange = () => scatter(Math.min(MAXI, +$('n').value));
$('pal').onchange = () => setPalette($('pal').value);
$('auto').onchange = () => autoLook = $('auto').checked;
$('msaa').onchange = () => { sampleCount = +$('msaa').value; makePipes(); targets = null; };

function persp(fovy, asp, n, f) { const t = 1 / Math.tan(fovy / 2); return [t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, f / (n - f), -1, 0, 0, n * f / (n - f), 0]; }
function mul(a, b) { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; }
function lookDir(eye, fw, up) {
  const z = fw.map((v) => -v); const x = norm(cross(up, z)); const y = cross(z, x);
  return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1];
}
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = (a) => { const l = Math.hypot(...a); return a.map((v) => v / l); };
function inv4(m) {   // column-major 4x4 inverse
  const a = m, o = new Array(16);
  o[0] = a[5]*a[10]*a[15]-a[5]*a[11]*a[14]-a[9]*a[6]*a[15]+a[9]*a[7]*a[14]+a[13]*a[6]*a[11]-a[13]*a[7]*a[10];
  o[4] = -a[4]*a[10]*a[15]+a[4]*a[11]*a[14]+a[8]*a[6]*a[15]-a[8]*a[7]*a[14]-a[12]*a[6]*a[11]+a[12]*a[7]*a[10];
  o[8] = a[4]*a[9]*a[15]-a[4]*a[11]*a[13]-a[8]*a[5]*a[15]+a[8]*a[7]*a[13]+a[12]*a[5]*a[11]-a[12]*a[7]*a[9];
  o[12] = -a[4]*a[9]*a[14]+a[4]*a[10]*a[13]+a[8]*a[5]*a[14]-a[8]*a[6]*a[13]-a[12]*a[5]*a[10]+a[12]*a[6]*a[9];
  o[1] = -a[1]*a[10]*a[15]+a[1]*a[11]*a[14]+a[9]*a[2]*a[15]-a[9]*a[3]*a[14]-a[13]*a[2]*a[11]+a[13]*a[3]*a[10];
  o[5] = a[0]*a[10]*a[15]-a[0]*a[11]*a[14]-a[8]*a[2]*a[15]+a[8]*a[3]*a[14]+a[12]*a[2]*a[11]-a[12]*a[3]*a[10];
  o[9] = -a[0]*a[9]*a[15]+a[0]*a[11]*a[13]+a[8]*a[1]*a[15]-a[8]*a[3]*a[13]-a[12]*a[1]*a[11]+a[12]*a[3]*a[9];
  o[13] = a[0]*a[9]*a[14]-a[0]*a[10]*a[13]-a[8]*a[1]*a[14]+a[8]*a[2]*a[13]+a[12]*a[1]*a[10]-a[12]*a[2]*a[9];
  o[2] = a[1]*a[6]*a[15]-a[1]*a[7]*a[14]-a[5]*a[2]*a[15]+a[5]*a[3]*a[14]+a[13]*a[2]*a[7]-a[13]*a[3]*a[6];
  o[6] = -a[0]*a[6]*a[15]+a[0]*a[7]*a[14]+a[4]*a[2]*a[15]-a[4]*a[3]*a[14]-a[12]*a[2]*a[7]+a[12]*a[3]*a[6];
  o[10] = a[0]*a[5]*a[15]-a[0]*a[7]*a[13]-a[4]*a[1]*a[15]+a[4]*a[3]*a[13]+a[12]*a[1]*a[7]-a[12]*a[3]*a[5];
  o[14] = -a[0]*a[5]*a[14]+a[0]*a[6]*a[13]+a[4]*a[1]*a[14]-a[4]*a[2]*a[13]-a[12]*a[1]*a[6]+a[12]*a[2]*a[5];
  o[3] = -a[1]*a[6]*a[11]+a[1]*a[7]*a[10]+a[5]*a[2]*a[11]-a[5]*a[3]*a[10]-a[9]*a[2]*a[7]+a[9]*a[3]*a[6];
  o[7] = a[0]*a[6]*a[11]-a[0]*a[7]*a[10]-a[4]*a[2]*a[11]+a[4]*a[3]*a[10]+a[8]*a[2]*a[7]-a[8]*a[3]*a[6];
  o[11] = -a[0]*a[5]*a[11]+a[0]*a[7]*a[9]+a[4]*a[1]*a[11]-a[4]*a[3]*a[9]-a[8]*a[1]*a[7]+a[8]*a[3]*a[5];
  o[15] = a[0]*a[5]*a[10]-a[0]*a[6]*a[9]-a[4]*a[1]*a[10]+a[4]*a[2]*a[9]+a[8]*a[1]*a[6]-a[8]*a[2]*a[5];
  const det = a[0]*o[0]+a[1]*o[4]+a[2]*o[8]+a[3]*o[12];
  return o.map((v) => v / det);
}

// ---------------------------------------------------------------- targets
let targets = null;
function ensureTargets(w, h) {
  if (targets && targets.w === w && targets.h === h && targets.s === sampleCount) return;
  canvas.width = w; canvas.height = h;
  const color = sampleCount > 1 ? device.createTexture({ size: [w, h], format, sampleCount, usage: GPUTextureUsage.RENDER_ATTACHMENT }) : null;
  const depth = device.createTexture({ size: [w, h], format: 'depth24plus', sampleCount, usage: GPUTextureUsage.RENDER_ATTACHMENT });
  targets = { w, h, s: sampleCount, color, depth };
}

// ---------------------------------------------------------------- timestamps (GPU time) when available
let ts = null;
if (hasTS) {
  ts = { q: device.createQuerySet({ type: 'timestamp', count: 2 }),
         res: device.createBuffer({ size: 16, usage: GPUBufferUsage.QUERY_RESOLVE | GPUBufferUsage.COPY_SRC }),
         read: device.createBuffer({ size: 16, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ }), busy: false, ms: 0 };
}

// ---------------------------------------------------------------- frame
let last = performance.now(), acc = 0, frames = 0, fps = 0, cpuMs = 0;
const uData = new Float32Array(UBO_STRIDE / 4 * 2);
function frame() {
  const now = performance.now(); const dt = (now - last) / 1000; last = now;
  acc += dt; frames++; if (acc > 0.5) { fps = frames / acc; acc = 0; frames = 0; }
  const t0 = performance.now();
  const t = now / 1000 - tStart;
  if (autoLook) yaw += dt * 0.06;
  const quest = $('quest').checked; const pd = +$('pd').value;
  const eyeW = quest ? Math.round(1680 * pd) : Math.round(innerWidth * devicePixelRatio);
  const eyeH = quest ? Math.round(1760 * pd) : Math.round(innerHeight * devicePixelRatio);
  const eyes = quest ? 2 : 1;
  ensureTargets(eyeW * eyes, eyeH);
  const fw = [Math.cos(pitch) * Math.cos(yaw), Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch)];
  const right = norm(cross(fw, [0, 0, 1]));
  // fly
  const spd = (keys.has('shift') ? 9 : 2.5) * Math.min(dt, 0.1);
  const flat = [Math.cos(yaw), Math.sin(yaw)];
  if (keys.has('w')) { camPos[0] += flat[0] * spd; camPos[1] += flat[1] * spd; }
  if (keys.has('s')) { camPos[0] -= flat[0] * spd; camPos[1] -= flat[1] * spd; }
  if (keys.has('d')) { camPos[0] += right[0] * spd; camPos[1] += right[1] * spd; }
  if (keys.has('a')) { camPos[0] -= right[0] * spd; camPos[1] -= right[1] * spd; }
  if (keys.has('e')) camPos[2] += spd;
  if (keys.has('q')) camPos[2] -= spd;
  camPos[2] = Math.max(camPos[2], dune(camPos[0], camPos[1]) + 0.3);
  const fovy = quest ? 1.68 : 1.1;
  const proj = persp(fovy, eyeW / eyeH, 0.05, 400);   // Quest 3 ~96 deg vertical per eye
  const hHalf = Math.atan(Math.tan(fovy / 2) * eyeW / eyeH);
  const light = norm(LAB.light);   // low sun ahead of the seat (backlit, like the references)
  for (let e = 0; e < eyes; e++) {
    const off = eyes === 2 ? (e === 0 ? -0.032 : 0.032) : 0;
    const eye = [camPos[0] + right[0] * off, camPos[1] + right[1] * off, camPos[2]];
    const vp = mul(proj, lookDir(eye, fw, [0, 0, 1]));
    const b = e * UBO_STRIDE / 4;
    uData.set(vp, b); uData.set([...eye, 1], b + 16); uData.set([$('grown').checked ? 1e6 : t, GROW_DUR, 0.018, 55], b + 20); uData.set([...light, LAB.model], b + 24);
    uData.set(inv4(vp), b + 28); uData.set(LAB.sh, b + 44); uData.set(LAB.sh2, b + 48);
  }
  device.queue.writeBuffer(ubo, 0, uData);

  // LOD buckets (only born bushes are drawn: in the engine they are added at birth)
  const d0 = +$('d0').value, d1 = +$('d1').value, dCull = +$('dc').value; const grownAll = $('grown').checked;
  const buckets = allBuckets();
  for (const l of buckets) l.count = 0;
  const useBaked = $('baked').checked;
  const camFwd2 = [Math.cos(yaw), Math.sin(yaw)];
  for (const bsh of bushes) {
    const born = grownAll ? -1e6 : bsh.birth;
    if (!grownAll && t < born) continue;
    // cheap frustum cull on the ground plane (generous: ~120 deg)
    const dx = bsh.x - camPos[0], dy = bsh.y - camPos[1], dist = Math.hypot(dx, dy, bsh.z - camPos[2]);
    const dh = Math.hypot(dx, dy);
    // horizontal frustum like the engine does per instance: half the horizontal FOV + 8 deg (stereo) + the plant's own radius
    if (dh > 3 && pitch > -0.6) {
      const a = Math.acos(Math.max(-1, Math.min(1, (dx * camFwd2[0] + dy * camFwd2[1]) / dh)));
      if (a > hHalf + 0.14 + Math.atan2(bsh.rad, dh)) continue;
    }
    // grown and not far: the baked low-poly (static + material WPO). Growing, or far: the VAT LODs.
    const grown = !LOOP && (grownAll || t - born >= GROW_DUR);
    if (dist > dCull) continue;                         // beyond the haze: not drawn
    const F = forms[bsh.form];
    let L = F.lods[dist < d0 ? 0 : dist < d1 ? 1 : 2];
    if (useBaked && grown) L = (dist < d0 ? F.near : dist < d1 ? F.mid : F.far) || L;
    const o = L.count * 8;
    // near the cut they sink into the sand (opaque, no alpha) so nothing pops at the cull distance
    const fadeOut = Math.min(1, Math.max(0, (dCull - dist) / (0.2 * dCull)));
    const sk = bsh.sc * (fadeOut * fadeOut * (3 - 2 * fadeOut));
    L.cpu.set([bsh.x, bsh.y, bsh.z, bsh.yaw, sk, born, bsh.tint, bsh.fxw], o); L.count++;
  }
  let tris = 0, draws = 0, eyeVerts = 0, eyeTris = 0;
  for (const l of buckets) if (l.count) {
    device.queue.writeBuffer(l.inst, 0, l.cpu, 0, l.count * 8); tris += l.count * l.tris * eyes; draws += eyes;
    eyeVerts += l.count * l.verts; eyeTris += l.count * l.tris;
  }

  const enc = device.createCommandEncoder();
  const view = ctx.getCurrentTexture().createView();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: targets.color ? targets.color.createView() : view, resolveTarget: targets.color ? view : undefined,
      clearValue: { r: 0, g: 0, b: 0, a: 1 }, loadOp: 'clear', storeOp: targets.color ? 'discard' : 'store' }],
    depthStencilAttachment: { view: targets.depth.createView(), depthClearValue: 1, depthLoadOp: 'clear', depthStoreOp: 'discard' },
    timestampWrites: ts && !ts.busy ? { querySet: ts.q, beginningOfPassWriteIndex: 0, endOfPassWriteIndex: 1 } : undefined,
  });
  for (let e = 0; e < eyes; e++) {
    pass.setViewport(e * eyeW, 0, eyeW, eyeH, 0, 1);
    pass.setBindGroup(0, bg0, [e * UBO_STRIDE]);
    pass.setPipeline(pipes.bush);
    for (const l of buckets) if (l.count && !l.baked) { pass.setBindGroup(1, l.bg); pass.setIndexBuffer(l.idx, 'uint32'); pass.drawIndexed(l.tris * 3, l.count); }
    pass.setPipeline(pipes.baked);
    for (const b of buckets) if (b.count && b.baked) {
      pass.setBindGroup(1, b.bg); pass.setVertexBuffer(0, b.pos); pass.setVertexBuffer(1, b.uv); pass.setIndexBuffer(b.idx, 'uint32');
      pass.drawIndexed(b.tris * 3, b.count);
    }
    pass.setPipeline(pipes.ground); pass.setVertexBuffer(0, gVB); pass.setIndexBuffer(gIB, 'uint32'); pass.drawIndexed(gCount);
    pass.setPipeline(pipes.contact);
    for (const l of buckets) if (l.count) { pass.setBindGroup(1, l.baked ? l.contactBg : l.bg); pass.draw(6, l.count); }
    pass.setPipeline(pipes.sky); pass.draw(3);
  }
  pass.end();
  let doTS = false;
  if (ts && !ts.busy) { enc.resolveQuerySet(ts.q, 0, 2, ts.res, 0); enc.copyBufferToBuffer(ts.res, 0, ts.read, 0, 16); doTS = true; }
  device.queue.submit([enc.finish()]);
  if (doTS) {
    ts.busy = true;
    ts.read.mapAsync(GPUMapMode.READ).then(() => {
      const v = new BigUint64Array(ts.read.getMappedRange()); const ms = Number(v[1] - v[0]) / 1e6;
      if (ms > 0 && ms < 1000) ts.ms = ts.ms * 0.9 + ms * 0.1;
      ts.read.unmap(); ts.busy = false;
    });
  }
  cpuMs = cpuMs * 0.9 + (performance.now() - t0) * 0.1;
  const sum = (f) => forms.reduce((s, F) => s + f(F), 0);
  const nNear = sum((F) => F.near ? F.near.count : 0), nMid = sum((F) => F.mid ? F.mid.count : 0), nFar = sum((F) => F.far ? F.far.count : 0);
  const kv = (v) => (v / 1000).toFixed(0) + 'k';
  const over = eyeVerts > 250000 || eyeTris > 250000;
  const c = [0, 1, 2].map((i) => sum((F) => F.lods[i].count));
  $('stats').innerHTML =
    `<b>${fps.toFixed(0)} fps</b>   GPU ${ts ? ts.ms.toFixed(2) + ' ms' : '<span class="warn">n/a</span>'}   CPU ${cpuMs.toFixed(2)} ms\n` +
    `${eyes === 2 ? 'Quest mode: 2 eyes ' : 'window '}${eyeW}×${eyeH}, MSAA ${sampleCount}×\n` +
    `forms ${forms.map((F) => F.name).join(', ')}\n` +
    `drawn: near ${nNear} · mid ${nMid} · far ${nFar} · growing (VAT) ${c[0]} / ${c[1]} / ${c[2]}\n` +
    `<span class="${over ? 'warn' : ''}">per eye: ${kv(eyeVerts)} verts · ${kv(eyeTris)} tris  (Breath measured: 139k / 275k)</span>\n` +
    `triangles ${(tris / 1000).toFixed(0)}k / frame   draws ${draws + 2 * eyes}\n` +
    `growth ${GROW_DUR.toFixed(1)} s · ${bushes.length} bushes in the field`;
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
