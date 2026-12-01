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
const FORMS_WANTED = [['flor_chica', 0.40], ['flor14', 0.35], ['flor_grande', 0.25]];
async function bin(path) { const r = await fetch(path); if (!r.ok) fail('missing ' + path); return r.arrayBuffer(); }
async function exists(path) { try { return (await fetch(path, { method: 'HEAD' })).ok; } catch { return false; } }
function gpuBuf(data, usage) {
  const b = device.createBuffer({ size: Math.max(16, Math.ceil(data.byteLength / 4) * 4), usage: usage | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(b, 0, data); return b;
}
const MAXI = 2048;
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
  if (!(await exists(`../arbusto-lab/data/${name}_${tag}.json`))) return null;
  const bk = await (await fetch(`../arbusto-lab/data/${name}_${tag}.json`)).json();
  const [p, uv, ix] = await Promise.all(['_pos', '_uv', '_idx'].map((s) => bin(`../arbusto-lab/data/${name}_${tag}${s}.bin`)));
  return { tris: bk.tris, verts: bk.verts, baked: true,
    pos: gpuBuf(p, GPUBufferUsage.VERTEX), uv: gpuBuf(uv, GPUBufferUsage.VERTEX), idx: gpuBuf(SORT ? sortTris(new Float32Array(p), ix) : ix, GPUBufferUsage.INDEX),
    nrm: await tex(`../arbusto-lab/data/${name}_${tag}_nrm.png`), maps: await tex(`../arbusto-lab/data/${name}_${tag}_maps.png`), ...mkInst() };
}
async function loadForm(name, weight) {
  const meta = await (await fetch(`../arbusto-lab/data/${name}.json`)).json();
  const lods = [];
  for (let i = 0; i < meta.lods.length; i++) {
    const pre = `../arbusto-lab/data/${name}_lod${i}`;
    const [pos, nrm, attr, idx] = await Promise.all(['_pos', '_nrm', '_attr', '_idx'].map((s) => bin(pre + s + '.bin')));
    const L = meta.lods[i];
    const lodU = new Uint32Array([L.verts, meta.nk, 0, 0]); new Float32Array(lodU.buffer)[2] = meta.key_exp;
    lods.push({ verts: L.verts, tris: L.tris,
      pos: gpuBuf(pos, GPUBufferUsage.STORAGE), nrm: gpuBuf(nrm, GPUBufferUsage.STORAGE),
      attr: gpuBuf(attr, GPUBufferUsage.STORAGE), idx: gpuBuf(SORT ? sortTris(new Float32Array(pos, (meta.nk - 1) * L.verts * 12, L.verts * 3), idx) : idx, GPUBufferUsage.INDEX),
      lodU: gpuBuf(lodU, GPUBufferUsage.UNIFORM), ...mkInst() });
  }
  return { name, weight, meta, lods, near: await loadBaked(name, 'baked'), mid: await loadBaked(name, 'mid'),
           far: await loadBaked(name, 'far') };
}
const OD = +(new URLSearchParams(location.search).get('od') ?? 0);
const SORT = +(new URLSearchParams(location.search).get('sort') ?? 0);
function sortTris(posF, ixBuf) {
  const ix = new Uint32Array(ixBuf), n = ix.length / 3, key = new Float32Array(n), ord = new Uint32Array(n);
  let zmax = 0; for (let v = 2; v < posF.length; v += 3) zmax = Math.max(zmax, posF[v]);
  const zc = 0.45 * zmax;
  for (let t = 0; t < n; t++) { let d = 0; for (let k = 0; k < 3; k++) { const v = ix[t * 3 + k] * 3; d += Math.hypot(posF[v], posF[v + 1], posF[v + 2] - zc); } key[t] = d; ord[t] = t; }
  ord.sort((a, b) => key[b] - key[a]);
  const out = new Uint32Array(ix.length); for (let t = 0; t < n; t++) out.set(ix.subarray(ord[t] * 3, ord[t] * 3 + 3), t * 3);
  return out.buffer;
}
const forms = [];
for (const [n, w] of FORMS_WANTED) if (await exists(`../arbusto-lab/data/${n}.json`)) forms.push(await loadForm(n, w));
if (!forms.length) fail('no bush data in ./data');

// ---------------------------------------------------------------- shaders
// ---- study: the baked sea of ruffles (far field)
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
fn ground(p: vec2f) -> f32 { return dune(p); }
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
const odFs = (code) => OD ? code.replace('@fragment fn fs(i: VO) -> @location(0) vec4f', 'fn fs_real(i: VO) -> vec4f') + ' @fragment fn fs(i: VO) -> @location(0) vec4f { return vec4f(1.0 / 32.0); } ' : code;
const BUSH = COMMON + /* wgsl */`
struct Inst { a: vec4f, b: vec4f };            // a: pos.xyz, yaw   b: scale, birth, tint, squash
struct LodU { nv: u32, nk: u32, keyExp: f32, pad: u32 };
@group(1) @binding(0) var<storage, read> vpos: array<f32>;
@group(1) @binding(1) var<storage, read> vnrm: array<u32>;
@group(1) @binding(2) var<storage, read> vattr: array<vec2f>;
@group(1) @binding(3) var<storage, read> inst: array<Inst>;
@group(1) @binding(4) var<uniform> L: LodU;
fn P(k: u32, v: u32) -> vec3f { let i = (k * L.nv + v) * 3u; return vec3f(vpos[i], vpos[i + 1u], vpos[i + 2u]); }
fn N(k: u32, v: u32) -> vec3f { return unpack4x8snorm(vnrm[k * L.nv + v]).xyz; }
struct VO { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) n: vec3f, @location(2) ar: vec2f, @location(3) tint: f32,
            @location(4) op: vec3f, @location(5) ns: vec3f };
@vertex fn vs(@builtin(vertex_index) vid: u32, @builtin(instance_index) iid: u32) -> VO {
  let I = inst[iid];
  let t = u.p0.x; let gdur = u.p0.y;
  let age = t - I.b.y;
  let g = clamp(age / gdur, 0.0, 1.0);
  // grows from 0, FAST at first and DECELERATING to a stop (zero speed at the end): ease-out on everything.
  // Keys are baked evenly spaced in visual openness, so this curve is what you see.
  let gs = 1.0 - pow(1.0 - g, 3.0);
  let em = 1.0 - pow(1.0 - clamp(g / 0.5, 0.0, 1.0), 3.0);         // emergence from the sand (first half)
  let kf = f32(L.nk - 1u) * gs;
  let k0 = min(u32(floor(kf)), L.nk - 1u); let k1 = min(k0 + 1u, L.nk - 1u); let f = kf - floor(kf);
  var p = mix(P(k0, vid), P(k1, vid), f);
  var n = normalize(mix(N(k0, vid), N(k1, vid), f) + vec3f(1e-5));
  let ar = vattr[vid];
  // life: material WPO along the normal, strongest at the rims, fades in after the growth
  let life = smoothstep(0.55 * gdur, gdur + 1.5, age);   // blends in while the growth is still slowing down
  let rest = P(L.nk - 1u, vid);
  let w = pow(clamp((ar.y - 0.35) / 0.65, 0.0, 1.0), 1.5);
  let s = sin(dot(rest, vec3f(4.0, 2.5, 3.0)) - 0.9 * t + I.b.z * 6.0)
        + 0.6 * sin(dot(rest, vec3f(-2.5, 3.5, -2.0)) - 0.6 * t + 1.3);
  p += n * (u.p0.z * w * s / 1.6 * life);
  let c = cos(I.a.w); let sn = sin(I.a.w);
  // emergence: scale from a point at the base and rise out of the sand
  p = p * (0.015 + 0.985 * em) - vec3f(0.0, 0.0, 0.10 * (1.0 - em));
  var ps = p * I.b.x; ps.z *= I.b.w;
  let wp = I.a.xyz + vec3f(c * ps.x - sn * ps.y, sn * ps.x + c * ps.y, ps.z);
  var o: VO;
  o.pos = u.vp * vec4f(wp, 1.0);
  o.wp = wp; o.n = vec3f(c * n.x - sn * n.y, sn * n.x + c * n.y, n.z); o.ar = ar; o.tint = I.b.z;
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
  let hgt = i.wp.z - ground(i.wp.xy);
  let ao = clamp(i.ar.x, 0.0, 1.0) * mix(0.6, 1.0, smoothstep(0.0, 0.5, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  var col = bushShade(n, ns, vd, ao, clamp(i.ar.y, 0.0, 1.0), i.tint, i.op, gfade);
  col = mix(col, sandShade(vec3f(0.0, 0.0, 1.0)), (1.0 - smoothstep(0.0, 0.28, hgt)) * 0.75);   // sand piles on the base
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
            @location(3) op: vec3f, @location(4) cs: vec2f };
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
  var ps = p * I.b.x; ps.z *= I.b.w;
  let wp = I.a.xyz + vec3f(c * ps.x - sn * ps.y, sn * ps.x + c * ps.y, ps.z);
  var o: VO; o.pos = u.vp * vec4f(wp, 1.0); o.wp = wp; o.uv = uv; o.tint = I.b.z; o.op = p; o.cs = vec2f(c, sn);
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
  let hgt = i.wp.z - ground(i.wp.xy);
  let ao = clamp(mp.x, 0.0, 1.0) * mix(0.6, 1.0, smoothstep(0.0, 0.5, hgt));
  let gp = i.op * 120.0; let gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
  var col = bushShade(n, ns, vd, ao, clamp(mp.y, 0.0, 1.0), i.tint, i.op, gfade);
  col = mix(col, sandShade(vec3f(0.0, 0.0, 1.0)), (1.0 - smoothstep(0.0, 0.28, hgt)) * 0.75);
  return vec4f(toSrgb(haze(col, i.wp)), 1.0);
}
`;
const GROUND = COMMON + /* wgsl */`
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
  let ld = normalize(u.light.xy);
  let xy = I.a.xy + (-ld * (q.x * 2.0 + 1.0) + vec2f(-ld.y, ld.x) * q.y) * R;
  var o: VO; o.wp = vec3f(xy, ground(xy) + 0.02 + 0.004 * length(xy - u.cam.xy)); o.pos = u.vp * vec4f(o.wp, 1.0); o.q = q; o.k = grow; return o;
}
@fragment fn fs(i: VO) -> @location(0) vec4f {
  let r = length(i.q);
  let a = (exp(-r * r * 2.6) - exp(-2.6)) / (1.0 - exp(-2.6)) * 0.62 * i.k;   // soft contact shadow, no light needed
  let fog = exp(-length(i.wp - u.cam.xyz) / u.p0.w);
  return vec4f(toSrgb(mix(pal.shadow.xyz, pal.sandDark.xyz, 0.7) * 0.97), clamp(a * fog, 0.0, 1.0));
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
  var c = mix(hazeCol(dir), pal.skyTop.xyz, pow(e, 0.62));
  let g = pow(clamp(dot(dir, normalize(vec3f(u.light.xy, 0.10))), 0.0, 1.0), 4.0);     // wide glow of the low sun, no disc
  c = mix(c, pal.glow.xyz, g * 0.9);
  return vec4f(toSrgb(c), 1.0);
}
`;

// ---------------------------------------------------------------- palettes (sRGB 0-255 -> linear)
const lin = (c) => c.map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
// matte ramp colours (shadow -> mid -> light, terminator band, rim, sky/ground fill), like Alma's TestAlma preset
const PALS = {
  peach: { shadow: [172, 98, 108], mid: [232, 150, 120], light: [248, 200, 170], term: [226, 140, 124], rim: [255, 232, 212],
           ambTop: [246, 214, 200], ambBot: [204, 146, 156], alt: [228, 140, 150],
           skyTop: [178, 158, 188], skyHor: [246, 205, 184], sand: [242, 202, 182], sandDark: [182, 148, 166],
           cavity: [190, 86, 70], trans: [252, 164, 98], cream: [244, 212, 186],
           hazeWarm: [247, 200, 172], hazeCool: [214, 178, 188], glow: [255, 228, 200] },
  blue: { shadow: [78, 90, 200], mid: [144, 176, 238], light: [214, 228, 255], term: [140, 124, 240], rim: [221, 236, 255],
          ambTop: [213, 228, 255], ambBot: [120, 131, 208], alt: [120, 140, 236],
          skyTop: [14, 18, 30], skyHor: [26, 32, 50], sand: [30, 36, 54], sandDark: [16, 20, 32] },
};
const palBuf = device.createBuffer({ size: 18 * 16, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
function setPalette(name) {
  const p = PALS[name];
  const keys = ['shadow', 'mid', 'light', 'term', 'rim', 'ambTop', 'ambBot', 'alt', 'skyTop', 'skyHor', 'sand', 'sandDark',
    'cavity', 'trans', 'cream', 'hazeWarm', 'hazeCool', 'glow'];
  const a = new Float32Array(72); keys.forEach((k, i) => a.set([...lin(p[k] ?? PALS.peach[k]), 1], i * 4));
  device.queue.writeBuffer(palBuf, 0, a);
}
setPalette('peach');

// ---------------------------------------------------------------- pipelines
const UBO_STRIDE = 256;
const ubo = device.createBuffer({ size: UBO_STRIDE * 2, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
const bgl0 = device.createBindGroupLayout({ entries: [
  { binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform', hasDynamicOffset: true, minBindingSize: 176 } },
  { binding: 1, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
const bg0 = device.createBindGroup({ layout: bgl0, entries: [{ binding: 0, resource: { buffer: ubo, size: 176 } }, { binding: 1, resource: { buffer: palBuf } }] });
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
let pipes = null, sampleCount = OD ? 1 : 4;
const odTarget = { format, blend: { color: { srcFactor: 'one', dstFactor: 'one', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one', operation: 'add' } } };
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
    bush: OD ? null : mk(BUSH, [bgl0, bgl1], [], 'none'),
    ground: mk(GROUND, [bgl0, bglG], [{ arrayStride: 8, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x2' }] }], 'none'),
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
  const mb = device.createShaderModule({ code: odFs(BAKED) });
  pipes.baked = device.createRenderPipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: [bgl0, bglB] }),
    vertex: { module: mb, entryPoint: 'vs', buffers: [
      { arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] },
      { arrayStride: 8, attributes: [{ shaderLocation: 1, offset: 0, format: 'float32x2' }] }] },
    fragment: { module: mb, entryPoint: 'fs', targets: [(OD === 1 || OD === 3) ? odTarget : { format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: OD === 1 ? 'always' : 'less' }, multisample: { count: sampleCount } });
  if (OD) {
    const mv = device.createShaderModule({ code: odFs(BUSH) });
    pipes.bush = device.createRenderPipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: [bgl0, bgl1] }),
      vertex: { module: mv, entryPoint: 'vs' }, fragment: { module: mv, entryPoint: 'fs', targets: [(OD === 1 || OD === 3) ? odTarget : { format }] },
      primitive: { topology: 'triangle-list', cullMode: 'none' },
      depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: OD === 1 ? 'always' : 'less' }, multisample: { count: sampleCount } });
  }
}
makePipes();

// ---------------------------------------------------------------- ground mesh (polar, dense near the seat)
const Q = new URLSearchParams(location.search);
const CARPET = +(Q.get('carpet') ?? 1);
const GR = CARPET ? 230 : 120, GT = CARPET ? 400 : 256, gv = [], gi = [];
for (let k = 0; k < GR; k++) { const r = 520 * (k / (GR - 1)) ** 1.6; for (let j = 0; j < GT; j++) { const a = j / GT * Math.PI * 2; gv.push(r * Math.cos(a), r * Math.sin(a)); } }
for (let k = 0; k < GR - 1; k++) for (let j = 0; j < GT; j++) { const a = k * GT + j, b = k * GT + (j + 1) % GT, c = a + GT, d = b + GT; gi.push(a, b, d, a, d, c); }
const gVB = gpuBuf(new Float32Array(gv), GPUBufferUsage.VERTEX), gIB = gpuBuf(new Uint32Array(gi), GPUBufferUsage.INDEX), gCount = gi.length;
const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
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
const groundH = dune; const groundH_old = (x, y) => { const r = Math.hypot(x, y); const c = CARPET * sstep(40, 75, r) * Math.max(coverBand(x, y), sstep(110, 190, r));
  return dune(x, y) + c * billow(x, y) * (2.0 + 0.030 * Math.min(r, 300)); };

// ---------------------------------------------------------------- the field (scatter + births in comet waves)
let bushes = [], tStart = 0;
const GROW_DUR = 8.0;                             // from 0 to fully open (the sim is 5.8 s, remapped in the shader)
function rand(s) { let x = s; return () => { x = (x * 1664525 + 1013904223) >>> 0; return x / 4294967296; }; }
const FAR_R = +(Q.get('far') ?? (CARPET ? 62 : 210));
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
function regrow() {
  tStart = performance.now() / 1000;
  // comet waves: bushes sorted by azimuth, cut into small groups along a path; each group is a note
  const R = rand(11); const s = [...bushes].sort((p, q) => p.az - q.az); const groups = [];
  for (let i = 0; i < s.length; i += 6) groups.push(s.slice(i, i + 6));
  const order = groups.map((g, i) => [R(), i]).sort((p, q) => p[0] - q[0]).map((p) => p[1]);
  const fill = 45;
  order.forEach((gi_, w) => groups[gi_].forEach((b) => { b.birth = 1.0 + w * fill / groups.length + b.r / 9; }));
}
function growAllNow() {                    // review helper: every bush starts from 0 at the same time
  tStart = performance.now() / 1000; $('grown').checked = false;
  for (const b of bushes) b.birth = 0.5 + b.r / 40;
}
scatter(+(Q.get('n') ?? (CARPET ? 420 : 900))); $('n').value = bushes.length;

// ---------------------------------------------------------------- camera, controls
let yaw = +(Q.get('yaw') ?? 0) * Math.PI / 180, pitch = +(Q.get('pitch') ?? -4) * Math.PI / 180, drag = null, autoLook = !Q.has('yaw');
if (Q.has('grown')) $('grown').checked = true;
if (Q.has('quest')) $('quest').checked = true;
if (Q.has('pd')) $('pd').value = Q.get('pd');
if (Q.get('hud') === '0') $('hud').style.display = 'none';
$('auto').checked = autoLook;
canvas.addEventListener('pointerdown', (e) => { drag = [e.clientX, e.clientY, yaw, pitch]; $('auto').checked = autoLook = false; });
addEventListener('pointerup', () => drag = null);
addEventListener('pointermove', (e) => { if (!drag) return; yaw = drag[2] - (e.clientX - drag[0]) * 0.004; pitch = Math.max(-1.2, Math.min(1.2, drag[3] - (e.clientY - drag[1]) * 0.004)); });
// free camera: WASD move, Q/E down/up, Shift faster, R back to the seat (1.2 m, the seated eye height)
const SEAT = [+(Q.get('x') ?? 0), +(Q.get('y') ?? 0), +(Q.get('h') ?? 1.2)]; let camPos = [...SEAT]; const keys = new Set();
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
  camPos[2] = Math.max(camPos[2], groundH(camPos[0], camPos[1]) + 0.3);
  const proj = persp(quest ? 1.68 : +(Q.get('fov') ?? 1.0), eyeW / eyeH, 0.05, 1200);   // Quest 3 ~96 deg vertical per eye
  const sunAz = +(Q.get('sun') ?? -32) * Math.PI / 180, sunEl = +(Q.get('el') ?? 15) * Math.PI / 180;
  const light = [Math.cos(sunAz) * Math.cos(sunEl), Math.sin(sunAz) * Math.cos(sunEl), Math.sin(sunEl)];
  for (let e = 0; e < eyes; e++) {
    const off = eyes === 2 ? (e === 0 ? -0.032 : 0.032) : 0;
    const eye = [camPos[0] + right[0] * off, camPos[1] + right[1] * off, camPos[2]];
    const vp = mul(proj, lookDir(eye, fw, [0, 0, 1]));
    const b = e * UBO_STRIDE / 4;
    uData.set(vp, b); uData.set([...eye, 1], b + 16); uData.set([$('grown').checked ? 1e6 : t, GROW_DUR, 0.018, +(Q.get('haze') ?? 170)], b + 20); uData.set([...light, CARPET], b + 24);
    uData.set(inv4(vp), b + 28);
  }
  device.queue.writeBuffer(ubo, 0, uData);

  // LOD buckets (only born bushes are drawn: in the engine they are added at birth)
  const d0 = +$('d0').value, d1 = +$('d1').value, dCull = +$('dc').value; const grownAll = $('grown').checked;
  const buckets = allBuckets();
  for (const l of buckets) l.count = 0;
  const useBaked = $('baked').checked;
  const camFwd2 = [Math.cos(yaw), Math.sin(yaw)];
  if (SORT >= 2) bushes.sort((a, b) => Math.hypot(a.x - camPos[0], a.y - camPos[1]) - Math.hypot(b.x - camPos[0], b.y - camPos[1]));
  for (const bsh of bushes) {
    const born = grownAll ? -1e6 : bsh.birth;
    if (!grownAll && t < born) continue;
    // cheap frustum cull on the ground plane (generous: ~120 deg)
    const dx = bsh.x - camPos[0], dy = bsh.y - camPos[1], dist = Math.hypot(dx, dy, bsh.z - camPos[2]);
    const dh = Math.hypot(dx, dy);
    if (dh > 3 + 2 * bsh.rad && pitch > -0.6 && (dx * camFwd2[0] + dy * camFwd2[1]) / dh < (quest ? 0.42 : 0.5)) continue;
    // grown and not far: the baked low-poly (static + material WPO). Growing, or far: the VAT LODs.
    const grown = grownAll || t - born >= GROW_DUR;
    if (dist > dCull) continue;                         // beyond the haze: not drawn
    const F = forms[bsh.form];
    const ds = dist / bsh.sc;
    let L = F.lods[ds < d0 ? 0 : ds < d1 ? 1 : 2];
    if (useBaked && grown) L = (bsh.hero && ds < d0 * 1.5 ? F.lods[0] : ds < d0 ? F.near : ds < d1 ? F.mid : F.far) || L;
    const o = L.count * 8;
    // near the cut they sink into the sand (opaque, no alpha) so nothing pops at the cull distance
    const fadeOut = Math.min(1, Math.max(0, (dCull - dist) / (0.2 * dCull)));
    const sk = bsh.sc * (fadeOut * fadeOut * (3 - 2 * fadeOut));
    L.cpu.set([bsh.x, bsh.y, bsh.z, bsh.yaw, sk, born, bsh.tint, bsh.sq], o); L.count++;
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
    if (OD) continue;
    pass.setPipeline(pipes.ground); pass.setBindGroup(1, bgG); pass.setVertexBuffer(0, gVB); pass.setIndexBuffer(gIB, 'uint32'); pass.drawIndexed(gCount);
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
  window.__stats = { eyeVerts, eyeTris, groundVerts: GR * GT, groundTris: gCount / 3, bushes: bushes.length,
    drawn: buckets.reduce((s, l) => s + l.count, 0), fps, gpuMs: ts ? ts.ms : -1 };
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

// study helper: save the current frame as docs/arbusto-attract/estudio/<name>.png (needs serve_estudio.py)
window.__shot = (name) => new Promise((res) => requestAnimationFrame(() => canvas.toBlob((b) =>
  fetch('/shot/' + name + '.png', { method: 'POST', body: b }).then(() => res($('stats').textContent)))));
