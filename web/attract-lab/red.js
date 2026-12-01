// Attract Web — Attracting stage study #2, built the way it would run on Quest 3:
// · a PRE-BUILT mesh (mesher.js) with BAKED ambient occlusion + key-light shadow in its vertices
// · an UNLIT material: colour by normal (colour-shading), × baked AO/shadow, distance fog
// · growth in the VERTEX shader: a small equirect "growth map" painted by the notes; each chunk grows from its centre (UE: RT + WPO)
// · closing in = uniform scale of the whole shell around the user (UE: actor scale)
// · note spheres = instanced meshes in the natural hollows · beams = camera-facing ribbons (UE: Niagara ribbons)
const MAX_SPH = 16, GW = 128, GH = 64;
const $ = (id) => document.getElementById(id);
const canvas = $('c');
const fail = (m) => { const e = $('err'); e.style.display = 'flex'; e.textContent = m; };
if (!navigator.gpu) { fail('WebGPU not available. Open in Chrome or Edge.'); throw 0; }
const adapter = await navigator.gpu.requestAdapter();
const device = await adapter.requestDevice();
const ctx = canvas.getContext('webgpu');
const fmt = navigator.gpu.getPreferredCanvasFormat();
ctx.configure({ device, format: fmt, alphaMode: 'opaque' });

// bgTop, bgHorizon, albedo, shadow, deep (holes), accent (notes), light
const PAL = [
  ['#5E514B', '#A39083', '#F3EBE0', '#B9A496', '#9C5A40', '#E6BFA6', '#FFE9D2'],
  ['#5F5A55', '#A69D93', '#EEE7DC', '#AFA497', '#6B5E55', '#F4EEE5', '#FFF1DD'],
  ['#4F4B63', '#9A93AD', '#EDE7F0', '#ACA3BF', '#5E5178', '#E8D3E0', '#FFEFF4'],
  ['#46536B', '#9AA6BA', '#D3DCE8', '#97A7BF', '#2F3D58', '#EEF2F8', '#FFF6EC'],
];
const lin = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }); };
const KEY = (() => { const k = [-0.7, 0.6, -0.25], l = Math.hypot(...k); return k.map((x) => x / l); })();  // toward the light: up-left, behind you
const EYE = [0, 1.2, 0], HANG = [0, 0.7, 1.15];
const RIN = 3.8, DEPTH = 3.6, FAR_SCALE = 2.2;

// ---------------- shaders ----------------
const COMMON = /* wgsl */`
struct U {
  eye: vec4f, fwd: vec4f, right: vec4f, up: vec4f,
  a: vec4f,   // time, shellScale, morph, fog
  b: vec4f,   // shadowK, grain, glow, focal
  c: vec4f,   // aspect, nSph, 0, 0
  bgTop: vec4f, bgHor: vec4f, albedo: vec4f, shade: vec4f, deep: vec4f, accent: vec4f, light: vec4f,
  key: vec4f,
  sph: array<vec4f, ${MAX_SPH}>,     // world xyz, pulse
};
@group(0) @binding(0) var<uniform> u: U;
@group(0) @binding(1) var gtex: texture_2d<f32>;
@group(0) @binding(2) var gsamp: sampler;
struct Inst { p: vec4f, s: vec4f };
@group(0) @binding(3) var<storage, read> inst: array<Inst, ${MAX_SPH + 1}>;

fn project(wp: vec3f) -> vec4f {
  let v = wp - u.eye.xyz;
  let x = dot(v, u.right.xyz); let y = dot(v, u.up.xyz); let z = dot(v, u.fwd.xyz);
  let f = u.b.w; let near = 0.05; let far = 200.0;
  return vec4f(x * f / u.c.x, y * f, z * far / (far - near) - far * near / (far - near), z);
}
fn sky(rd: vec3f) -> vec3f { return mix(u.bgHor.rgb, u.bgTop.rgb, smoothstep(-0.25, 0.85, rd.y)); }
fn fogged(c: vec3f, wp: vec3f) -> vec3f {
  let d = length(wp - u.eye.xyz);
  return mix(c, sky(normalize(wp - u.eye.xyz)), clamp(1.0 - exp(-d * u.a.w * 0.07), 0.0, 1.0));
}
// matte colour-shading: the light changes the COLOUR (shadow → albedo), never adds shine
fn shadeMatte(n: vec3f, base: vec3f, sh: f32, ao: f32) -> vec3f {
  let lam = clamp(dot(n, u.key.xyz), 0.0, 1.0) * sh;
  let amb = 0.5 + 0.5 * n.y;
  let l = lam * 0.85 + amb * 0.2;
  var c = mix(u.shade.rgb, base, smoothstep(0.05, 0.9, l));
  let k = u.b.x;
  c = mix(u.deep.rgb, c, smoothstep(0.05, 0.75, mix(1.0, ao, k)));      // only the deep holes take the deep colour
  c *= mix(1.0, mix(0.72, 1.0, ao), k);                                 // and everything recedes a little with occlusion
  return c;
}
`;

const WGSL = COMMON + /* wgsl */`
// ---- sky ----
struct SkyOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f };
@vertex fn vsSky(@builtin(vertex_index) i: u32) -> SkyOut {
  let p = array(vec2f(-1.0, -3.0), vec2f(-1.0, 1.0), vec2f(3.0, 1.0));
  var o: SkyOut; o.pos = vec4f(p[i], 1.0, 1.0); o.uv = p[i]; return o;
}
@fragment fn fsSky(i: SkyOut) -> @location(0) vec4f {
  let rd = normalize(u.fwd.xyz * u.b.w + u.right.xyz * i.uv.x * u.c.x + u.up.xyz * i.uv.y);
  return vec4f(sky(rd), 1.0);
}

// ---- the structure ----
struct MOut { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) n: vec3f, @location(2) bake: vec4f };
fn equirect(d: vec3f) -> vec2f { return vec2f(atan2(d.x, d.z) / 6.2831853 + 0.5, acos(clamp(d.y, -1.0, 1.0)) / 3.14159265); }
fn growthAt(d: vec3f) -> f32 { return textureSampleLevel(gtex, gsamp, equirect(d), 0.0).r; }

@vertex fn vsMesh(@location(0) pos: vec3f, @location(1) nrm: vec3f, @location(2) ctr: vec3f, @location(3) bake: vec4f) -> MOut {
  let g = growthAt(normalize(ctr));                                   // the whole chunk grows as one piece: no stretched shards
  let x = clamp(g * 1.4 - bake.z * 0.4, 0.0, 1.0);
  let y = x - 1.0;
  let s = 1.0 + 2.2 * y * y * y + 1.2 * y * y;   // easeOutBack (pow() of a negative base is NaN on the GPU)   // each chunk swells from 0 around its centre, with a soft overshoot
  var mp = ctr + (pos - ctr) * s;
  mp += nrm * u.a.z * 0.14 * sin(dot(pos, vec3f(0.71, 0.53, 0.61)) + u.a.x * 0.55) * s;   // continuous field: no cracks between chunks  // slow breathing
  var wp = u.eye.xyz + mp * u.a.y;
  for (var k = 0; k < i32(u.c.y); k++) {                             // a sounding note swells the web around it
    let sp = u.sph[k];
    if (sp.w > 0.01) { let dd = wp - sp.xyz; wp += nrm * sp.w * 0.22 * exp(-dot(dd, dd) * 0.35); }
  }
  var o: MOut; o.pos = project(wp); o.wp = wp; o.n = nrm; o.bake = bake; return o;
}
@fragment fn fsMesh(i: MOut) -> @location(0) vec4f {
  var n = normalize(i.n);
  let p = i.wp;
  let gr = vec3f(sin(p.y * 23.0 + p.z * 7.0) * sin(p.x * 19.0), sin(p.z * 21.0 + p.x * 9.0) * sin(p.y * 17.0), sin(p.x * 25.0 + p.y * 5.0) * sin(p.z * 15.0));
  n = normalize(n + gr * u.b.y * 0.07);
  let sh = mix(1.0, i.bake.y, u.b.x);
  var c = shadeMatte(n, u.albedo.rgb, sh, i.bake.x);
  for (var k = 0; k < i32(u.c.y); k++) {
    let sp = u.sph[k];
    if (sp.w > 0.01) { let dd = sp.xyz - p; c = mix(c, u.accent.rgb, sp.w * 0.35 * u.b.z / (1.0 + dot(dd, dd) * 0.9)); }
  }
  return vec4f(fogged(c, p), 1.0);
}

// ---- note spheres + the instrument ----
struct SOut { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) n: vec3f, @location(2) @interpolate(flat) id: u32 };
@vertex fn vsSph(@location(0) pos: vec3f, @builtin(instance_index) id: u32) -> SOut {
  let it = inst[id];
  let wp = it.p.xyz + pos * it.s.xyz;
  var o: SOut; o.pos = project(wp); o.wp = wp; o.n = normalize(pos / max(it.s.xyz, vec3f(1e-4))); o.id = id; return o;
}
@fragment fn fsSph(i: SOut) -> @location(0) vec4f {
  let it = inst[i.id];
  let n = normalize(i.n);
  let ao = 0.55 + 0.45 * smoothstep(-0.9, 0.4, n.y);
  if (it.s.w < 0.0) { return vec4f(fogged(shadeMatte(n, mix(u.albedo.rgb, u.shade.rgb, 0.25), 1.0, ao), i.wp), 1.0); }
  var c = shadeMatte(n, u.accent.rgb, 1.0, ao);
  let core = pow(clamp(dot(n, normalize(u.eye.xyz - i.wp)), 0.0, 1.0), 1.5);
  c = mix(c, u.light.rgb, it.p.w * 0.55 * core * u.b.z);            // it lights from inside only while it sounds
  return vec4f(fogged(c, i.wp), 1.0);
}

// ---- beams: camera-facing ribbons, additive, soft ----
struct BOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) a: f32, @location(2) wp: vec3f };
@vertex fn vsBeam(@location(0) pos: vec3f, @location(1) uv: vec2f, @location(2) a: f32) -> BOut {
  var o: BOut; o.pos = project(pos); o.uv = uv; o.a = a; o.wp = pos; return o;
}
@fragment fn fsBeam(i: BOut) -> @location(0) vec4f {
  let fall = exp(-dot(i.uv, i.uv) * 4.0);
  let d = length(i.wp - u.eye.xyz);
  return vec4f(u.light.rgb * fall * i.a * u.b.z * 0.55 * exp(-d * u.a.w * 0.03), 1.0);
}
`;

const module = device.createShaderModule({ code: WGSL });
const info = await module.getCompilationInfo();
if (info.messages.some((m) => m.type === 'error')) { fail('Shader error:\n' + info.messages.filter((m) => m.type === 'error').map((m) => m.lineNum + ': ' + m.message).join('\n')); throw 0; }

const UFLOATS = 4 * (4 + 3 + 7 + 1 + MAX_SPH);
const ubuf = device.createBuffer({ size: UFLOATS * 4, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
const ibuf = device.createBuffer({ size: (MAX_SPH + 1) * 32, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
const gtex = device.createTexture({ size: [GW, GH], format: 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
const gsamp = device.createSampler({ magFilter: 'linear', minFilter: 'linear', addressModeU: 'repeat', addressModeV: 'clamp-to-edge' });
const VF = GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT;
const bgl = device.createBindGroupLayout({ entries: [
  { binding: 0, visibility: VF, buffer: { type: 'uniform' } },
  { binding: 1, visibility: VF, texture: { sampleType: 'float' } },
  { binding: 2, visibility: VF, sampler: { type: 'filtering' } },
  { binding: 3, visibility: VF, buffer: { type: 'read-only-storage' } }] });
const layout = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
const bind = device.createBindGroup({ layout: bgl, entries: [
  { binding: 0, resource: { buffer: ubuf } }, { binding: 1, resource: gtex.createView() },
  { binding: 2, resource: gsamp }, { binding: 3, resource: { buffer: ibuf } }] });
const MS = { count: 4 };
const depthOn = { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' };
const pSky = device.createRenderPipeline({ layout, vertex: { module, entryPoint: 'vsSky' }, fragment: { module, entryPoint: 'fsSky', targets: [{ format: fmt }] },
  depthStencil: { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'always' }, multisample: MS });
const pMesh = device.createRenderPipeline({ layout, multisample: MS, depthStencil: depthOn, primitive: { cullMode: 'none' },
  vertex: { module, entryPoint: 'vsMesh', buffers: [{ arrayStride: 52, attributes: [
    { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
    { shaderLocation: 2, offset: 24, format: 'float32x3' }, { shaderLocation: 3, offset: 36, format: 'float32x4' }] }] },
  fragment: { module, entryPoint: 'fsMesh', targets: [{ format: fmt }] } });
const pSph = device.createRenderPipeline({ layout, multisample: MS, depthStencil: depthOn,
  vertex: { module, entryPoint: 'vsSph', buffers: [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }] },
  fragment: { module, entryPoint: 'fsSph', targets: [{ format: fmt }] } });
const pBeam = device.createRenderPipeline({ layout, multisample: MS, depthStencil: { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'less' },
  vertex: { module, entryPoint: 'vsBeam', buffers: [{ arrayStride: 24, attributes: [
    { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x2' }, { shaderLocation: 2, offset: 20, format: 'float32' }] }] },
  fragment: { module, entryPoint: 'fsBeam', targets: [{ format: fmt, blend: { color: { srcFactor: 'one', dstFactor: 'one' }, alpha: { srcFactor: 'one', dstFactor: 'one' } } }] } });

// icosphere for the notes
function icosphere(sub) {
  const t = (1 + Math.sqrt(5)) / 2;
  const V0 = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map((v) => { const l = Math.hypot(...v); return v.map((x) => x / l); });
  let Fc = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let s = 0; s < sub; s++) {
    const cache = new Map(), nf = [];
    const midp = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; if (cache.has(k)) return cache.get(k); const m = V0[a].map((x, i) => (x + V0[b][i]) / 2), l = Math.hypot(...m); V0.push(m.map((x) => x / l)); cache.set(k, V0.length - 1); return V0.length - 1; };
    for (const [a, b, c] of Fc) { const ab = midp(a, b), bc = midp(b, c), ca = midp(c, a); nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); }
    Fc = nf;
  }
  const out = new Float32Array(Fc.length * 9); let o = 0;
  for (const f of Fc) for (const i of f) { out.set(V0[i], o); o += 3; }
  return out;
}
const SPH = icosphere(3);
const sphBuf = device.createBuffer({ size: SPH.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
device.queue.writeBuffer(sphBuf, 0, SPH);
const MAXQ = 240;
const beamBuf = device.createBuffer({ size: MAXQ * 6 * 24, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
const BEAM = new Float32Array(MAXQ * 6 * 6);

// ---------------- controls ----------------
const P = {};
for (const id of ['fog', 'morph', 'cell', 'thick', 'grain', 'shadow', 'size', 'close', 'speed', 'glow', 'loop', 'scale']) {
  const el = $(id), sp = el.nextElementSibling;
  const upd = () => { P[id] = parseFloat(el.value); sp.textContent = (+el.value).toFixed(2); };
  el.addEventListener('input', upd); upd();
}
P.pal = 0; $('pal').addEventListener('change', (e) => (P.pal = +e.target.value));
P.form = 1; P.res = 0.15;
$('form').addEventListener('change', (e) => { P.form = +e.target.value; rebuildSoon(); });
$('res').addEventListener('change', (e) => { P.res = +e.target.value; rebuildSoon(); });
$('cell').addEventListener('change', () => rebuildSoon()); $('thick').addEventListener('change', () => rebuildSoon());

// ---------------- the pre-built structure ----------------
let mesh = null, pockets = [], building = false, rebuildT = null;
let nodes = [], spheres = [], beams = [];
const worker = new Worker('./mesher.js');
function rebuildSoon() { clearTimeout(rebuildT); rebuildT = setTimeout(build, 300); }
function build() {
  if (building) { rebuildSoon(); return; }
  building = true; $('stats').textContent = 'Building structure…';
  worker.postMessage({ res: P.res, cell: P.cell, thick: P.thick, form: P.form, rin: RIN, depth: DEPTH, key: KEY });
}
worker.onerror = (e) => fail('Mesher error: ' + e.message);
worker.onmessage = (e) => {
  if (e.data.log) { console.log(e.data.log); window.__bakeLog = e.data.log; return; }
  const { verts, idx, pockets: pk, ms } = e.data;
  const vb = device.createBuffer({ size: verts.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(vb, 0, verts);
  const ib = device.createBuffer({ size: idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(ib, 0, idx);
  if (mesh) { mesh.vb.destroy(); mesh.ib.destroy(); }
  mesh = { vb, ib, count: idx.length, tris: idx.length / 3, verts: verts.length / 13, ms, data: verts };
  pockets = []; for (let i = 0; i < pk.length; i += 4) pockets.push({ p: [pk[i], pk[i + 1], pk[i + 2]], r: pk[i + 3], used: false });
  for (const s of spheres) { s.pocket = nearestPocket(s.dir); if (s.pocket) s.pocket.used = true; }   // re-seat the notes
  building = false;
};

// ---------------- audio ----------------
let AC = null, bus = null;
const SCALE = [146.83, 174.61, 196.0, 220.0, 261.63, 293.66, 349.23, 392.0];
function audio() {
  if (AC) return;
  AC = new AudioContext();
  bus = AC.createGain(); bus.gain.value = 0.9; bus.connect(AC.destination);
  const rev = AC.createConvolver(), len = AC.sampleRate * 3.5, ir = AC.createBuffer(2, len, AC.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3); }
  rev.buffer = ir; const wet = AC.createGain(); wet.gain.value = 0.35; bus.connect(rev); rev.connect(wet); wet.connect(AC.destination);
}
function note(i, gain) {
  audio();
  const f = SCALE[i], now = AC.currentTime;
  const out = AC.createGain(); out.gain.value = 0; out.connect(bus);
  out.gain.linearRampToValueAtTime(gain, now + 0.01);
  out.gain.exponentialRampToValueAtTime(0.0008, now + 3.4);
  [[1, 1], [2.0, 0.32], [2.98, 0.1], [4.1, 0.04]].forEach(([m, a]) => {
    const o = AC.createOscillator(); o.type = 'sine'; o.frequency.value = f * m;
    const g = AC.createGain(); g.gain.value = a; o.connect(g); g.connect(out); o.start(now); o.stop(now + 3.5);
  });
}

// ---------------- world ----------------
let shellScale = FAR_SCALE, demo = false, demoT = 0, lastStep = -1;
const rnd = (a, b) => a + Math.random() * (b - a);
const now_ = () => performance.now() / 1000;
const norm = (v) => { const l = Math.hypot(...v) || 1; return v.map((x) => x / l); };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const angle = (a, b) => Math.acos(Math.max(-1, Math.min(1, dot(a, b))));
const pocketWorld = (pk) => pk.p.map((x, i) => EYE[i] + x * shellScale);

function nearestPocket(dir) {
  let best = null, ba = 9;
  for (const pk of pockets) { if (pk.used) continue; const a = angle(norm(pk.p), dir); if (a < ba) { ba = a; best = pk; } }
  return best;
}
function frontDir() {
  // the world chooses, always inside the view in front (the visitor does not need to turn), far from what already grew
  let best = null, bs = -1;
  for (let k = 0; k < 16; k++) {
    const az = rnd(-1.05, 1.05), el = rnd(-0.55, 0.75);
    const d = [Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)];
    let m = 3; for (const n of nodes) m = Math.min(m, angle(n.dir, d));
    const sc = m + Math.random() * 0.15;
    if (sc > bs) { bs = sc; best = d; }
  }
  return best;
}
function send(noteIdx, dir) {
  const pk = nearestPocket(dir);
  if (!pk) return;
  pk.used = true;
  note(noteIdx, 0.22);
  const a = HANG, b = pocketWorld(pk), L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.5 + 0.1 * L, (a[2] + b[2]) / 2];
  const pts = [], N = Math.max(16, Math.ceil(L * 3));
  for (let i = 0; i <= N; i++) { const s = i / N, o = 1 - s; pts.push([0, 1, 2].map((k) => o * o * a[k] + 2 * o * s * c[k] + s * s * b[k])); }
  const acc = [0]; let len = 0;
  for (let i = 1; i < pts.length; i++) { len += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]); acc.push(len); }
  beams.push({ pts, acc, len, born: now_(), note: noteIdx, pk, arrived: false });
}
function arrive(bm, t = now_()) {
  note(bm.note, 0.07);
  const dir = norm(bm.pk.p);
  for (const n of nodes) if (angle(n.dir, dir) < n.A + 0.9) n.Amax = Math.min(n.Amax + 0.025, 0.6 * P.size);
  nodes.push({ dir, A: 0, Amax: rnd(0.15, 0.21) * P.size, born: t });
  const live = spheres.filter((s) => !s.dying);
  if (live.length >= 12) { live[0].dying = true; if (live[0].pocket) live[0].pocket.used = false; }
  const stepDur = P.loop / 16;
  spheres.push({ pocket: bm.pk, dir, r: 0, note: bm.note, hue: bm.note / 8, step: Math.round(t / stepDur) % 16, pulse: 1, born: t, dying: false });
}

// ---------------- growth map (equirect around the user) ----------------
const GDIR = new Float32Array(GW * GH * 3), GPIX = new Uint8Array(GW * GH * 4);
for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
  const az = ((x + 0.5) / GW - 0.5) * Math.PI * 2, po = ((y + 0.5) / GH) * Math.PI, i = (y * GW + x) * 3;
  GDIR[i] = Math.sin(po) * Math.sin(az); GDIR[i + 1] = Math.cos(po); GDIR[i + 2] = Math.sin(po) * Math.cos(az);
}
let forceG = null;
function paintGrowth(global) {
  if (forceG !== null) { for (let t = 0; t < GW * GH; t++) GPIX[t * 4] = forceG; device.queue.writeTexture({ texture: gtex }, GPIX, { bytesPerRow: GW * 4 }, [GW, GH]); return; }
  for (let t = 0; t < GW * GH; t++) {
    const dx = GDIR[t * 3], dy = GDIR[t * 3 + 1], dz = GDIR[t * 3 + 2];
    let g = Math.max(0, Math.min(1, (global - Math.acos(Math.max(-1, Math.min(1, dz)))) / 0.5));
    for (const n of nodes) {
      const a = Math.acos(Math.max(-1, Math.min(1, dx * n.dir[0] + dy * n.dir[1] + dz * n.dir[2])));
      const v = (n.A - a) / 0.1;
      if (v > g) g = Math.min(1, v);
    }
    GPIX[t * 4] = g * 255;
  }
  device.queue.writeTexture({ texture: gtex }, GPIX, { bytesPerRow: GW * 4 }, [GW, GH]);
}

// ---------------- input / camera ----------------
let yaw = 0, pitch = 0.05, drag = null;
const V = { fwd: [0, 0, 1], right: [1, 0, 0], up: [0, 1, 0], focal: 1 / Math.tan((75 * Math.PI) / 360) };
canvas.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, yaw, pitch, moved: false }; });
window.addEventListener('pointermove', (e) => {
  if (!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if (Math.abs(dx) + Math.abs(dy) > 4) drag.moved = true;
  yaw = drag.yaw + dx * 0.004; pitch = Math.max(-1.0, Math.min(1.1, drag.pitch - dy * 0.004));
});
window.addEventListener('pointerup', (e) => {
  if (drag && !drag.moved && mesh) {
    const asp = innerWidth / innerHeight, ux = (e.clientX / innerWidth * 2 - 1) * asp, uy = 1 - e.clientY / innerHeight * 2;
    const d = norm([0, 1, 2].map((k) => V.fwd[k] * V.focal + V.right[k] * ux + V.up[k] * uy));
    send(Math.max(0, Math.min(7, Math.floor((1 - e.clientY / innerHeight) * 8))), d);
  }
  drag = null;
});
window.addEventListener('keydown', (e) => {
  if (e.key >= '1' && e.key <= '8' && mesh) send(+e.key - 1, frontDir());
  if (e.key === 'd' || e.key === 'D') toggleDemo();
  if (e.key === 'r' || e.key === 'R') reset();
});
function toggleDemo() { demo = !demo; $('demo').textContent = 'Demo: ' + (demo ? 'on' : 'off'); }
function reset() { nodes = []; spheres = []; beams = []; shellScale = FAR_SCALE; for (const pk of pockets) pk.used = false; }
$('demo').onclick = toggleDemo; $('reset').onclick = reset;

// ---------------- frame ----------------
const U = new Float32Array(UFLOATS), IB = new Float32Array((MAX_SPH + 1) * 8);
let colorTex = null, depthTex = null, snapName = null;
let last = now_(), fpsAcc = 0, fpsN = 0, fps = 0;
const easeOut = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

function frame() {
  const now = now_(), dt = Math.min(0.05, now - last); last = now;
  fpsAcc += dt; fpsN++; if (fpsAcc > 0.5) { fps = fpsN / fpsAcc; fpsAcc = 0; fpsN = 0; }
  if (demo && mesh) { demoT -= dt; if (demoT <= 0) { send(Math.floor(Math.random() * 8), frontDir()); demoT = rnd(2.5, 4.5); } }

  // the loop: every nested note sounds again at its step
  const stepDur = P.loop / 16, step = Math.floor(now / stepDur);
  if (step !== lastStep) {
    lastStep = step;
    for (const s of spheres) if (!s.dying && s.step === step % 16 && now - s.born > stepDur * 3) {
      note(s.note, 0.12); s.pulse = 1;
      for (const n of nodes) if (angle(n.dir, s.dir) < n.A) n.Amax = Math.min(n.Amax + 0.006, 0.6 * P.size);
    }
  }
  // closing in: the shell comes toward you as the music accumulates
  const closure = Math.min(1, nodes.length / P.close);
  const targetScale = FAR_SCALE + (1 - FAR_SCALE) * ss(0, 1, closure);
  shellScale += (targetScale - shellScale) * Math.min(1, dt * 0.35);
  const globalA = ss(0.5, 1.0, closure) * 3.4;
  for (const n of nodes) { const k = easeOut((now - n.born) / 6); n.A += (n.Amax * k - n.A) * Math.min(1, dt * 1.5); }
  if (mesh) paintGrowth(globalA);

  // beams (ribbons) — they fly from the instrument to a hollow of the structure
  let q = 0;
  const quad = (a, b, c, d, ua, ub, uc, ud, al) => {
    if (q >= MAXQ) return;
    let o = q * 36;
    for (const [p, uv] of [[a, ua], [b, ub], [c, uc], [a, ua], [c, uc], [d, ud]]) { BEAM.set([p[0], p[1], p[2], uv[0], uv[1], al], o); o += 6; }
    q++;
  };
  beams = beams.filter((bm) => {
    const s = (now - bm.born) * P.speed, tail = 3.5;
    if (s >= bm.len && !bm.arrived) { bm.arrived = true; arrive(bm, now); }
    if (s - tail > bm.len) return false;
    const head = Math.min(s, bm.len);
    let hi = 0; while (hi < bm.acc.length - 1 && bm.acc[hi + 1] < head) hi++;
    const fade = s > bm.len ? Math.max(0, 1 - (s - bm.len) / tail) : 1;
    for (let i = 0; i <= hi && i < bm.pts.length - 1; i++) {
      const from = head - bm.acc[i]; if (from > tail) continue;
      const a = bm.pts[i], b = bm.pts[i + 1];
      const side = mul(norm(cross(sub(b, a), sub(a, EYE))), 0.07);
      const al = fade * Math.pow(1 - from / tail, 1.6);
      quad(sub(a, side), sub(b, side), add(b, side), add(a, side), [0, -1], [0, -1], [0, 1], [0, 1], al);
    }
    const hp = bm.pts[Math.min(hi + 1, bm.pts.length - 1)], R = mul(V.right, 0.22), Up = mul(V.up, 0.22);
    quad(sub(sub(hp, R), Up), sub(add(hp, R), Up), add(add(hp, R), Up), add(sub(hp, R), Up), [-1, -1], [1, -1], [1, 1], [-1, 1], fade * 1.4);
    return true;
  });

  // notes
  spheres = spheres.filter((s) => {
    s.pulse *= Math.exp(-dt * 2.6);
    const base = s.pocket ? s.pocket.r * Math.sqrt(shellScale) : 0;
    const goal = s.dying ? 0 : base * (1 + 0.15 * s.pulse) * easeOut((now - s.born) / 2);
    s.r += (goal - s.r) * Math.min(1, dt * 4);
    return !(s.dying && s.r < 0.01);
  });

  // camera
  const cw = Math.max(320, Math.floor(innerWidth * P.scale)), chh = Math.max(180, Math.floor(innerHeight * P.scale));
  if (canvas.width !== cw || canvas.height !== chh || !colorTex) {
    canvas.width = cw; canvas.height = chh;
    colorTex?.destroy(); depthTex?.destroy();
    colorTex = device.createTexture({ size: [cw, chh], format: fmt, sampleCount: 4, usage: GPUTextureUsage.RENDER_ATTACHMENT });
    depthTex = device.createTexture({ size: [cw, chh], format: 'depth24plus', sampleCount: 4, usage: GPUTextureUsage.RENDER_ATTACHMENT });
  }
  V.fwd = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
  V.right = [Math.cos(yaw), 0, -Math.sin(yaw)];
  V.up = cross(V.fwd, V.right);

  const pal = PAL[P.pal];
  let o = 0; const put = (a) => { U.set(a, o); o += 4; };
  put([...EYE, 0]); put([...V.fwd, 0]); put([...V.right, 0]); put([...V.up, 0]);
  put([now % 1000, shellScale, P.morph, P.fog]); put([P.shadow, P.grain, P.glow, V.focal]); put([cw / chh, Math.min(spheres.length, MAX_SPH), 0, 0]);
  for (const h of pal) put([...lin(h), 1]);
  put([...KEY, 0]);
  for (let i = 0; i < MAX_SPH; i++) { const s = spheres[i]; put(s && s.pocket ? [...pocketWorld(s.pocket), s.pulse] : [0, 0, 0, 0]); }
  // instances: 0 = the instrument, then the notes
  IB.fill(0);
  IB.set([...HANG, 0, 0.28, 0.08, 0.28, -1], 0);
  spheres.slice(0, MAX_SPH).forEach((s, i) => { if (s.pocket) IB.set([...pocketWorld(s.pocket), s.pulse, s.r, s.r, s.r, s.hue], (i + 1) * 8); });
  device.queue.writeBuffer(ubuf, 0, U);
  device.queue.writeBuffer(ibuf, 0, IB);
  if (q) device.queue.writeBuffer(beamBuf, 0, BEAM, 0, q * 36);

  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: colorTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: { r: 0, g: 0, b: 0, a: 1 } }],
    depthStencilAttachment: { view: depthTex.createView(), depthClearValue: 1, depthLoadOp: 'clear', depthStoreOp: 'discard' } });
  pass.setBindGroup(0, bind);
  pass.setPipeline(pSky); pass.draw(3);
  if (mesh) { pass.setPipeline(pMesh); pass.setVertexBuffer(0, mesh.vb); pass.setIndexBuffer(mesh.ib, 'uint32'); pass.drawIndexed(mesh.count); }
  pass.setPipeline(pSph); pass.setVertexBuffer(0, sphBuf); pass.draw(SPH.length / 3, 1 + Math.min(spheres.length, MAX_SPH));
  if (q) { pass.setPipeline(pBeam); pass.setVertexBuffer(0, beamBuf); pass.draw(q * 6); }
  pass.end();
  device.queue.submit([enc.finish()]);
  if (snapName) { const nm = snapName; snapName = null; canvas.toBlob((b) => fetch('http://127.0.0.1:8796/' + nm, { method: 'POST', body: b }).catch(() => {}), 'image/png'); }
  if (!building) $('stats').textContent = mesh
    ? `${fps.toFixed(0)} fps · ${(mesh.tris / 1000).toFixed(0)}k tris (built in ${(mesh.ms / 1000).toFixed(1)} s) · growth ${nodes.length} · notes ${spheres.filter((s) => !s.dying).length} · shell ${(RIN * shellScale).toFixed(1)} m`
    : 'Building structure…';
  requestAnimationFrame(frame);
}
build();
window.__lab = { force: (v) => (forceG = v), revealDbg() {
    const d = mesh.data; let n = 0, sx = 0, sy = 0, sz = 0;
    for (let q = 0; q < d.length; q += 13) {
      const c = norm([d[q + 6], d[q + 7], d[q + 8]]);
      const u = Math.atan2(c[0], c[2]) / (2 * Math.PI) + 0.5, v = Math.acos(Math.max(-1, Math.min(1, c[1]))) / Math.PI;
      const tx = Math.min(GW - 1, Math.floor(u * GW)), ty = Math.min(GH - 1, Math.floor(v * GH));
      if (GPIX[(ty * GW + tx) * 4] > 127) { n++; sx += d[q]; sy += d[q + 1]; sz += d[q + 2]; }
    }
    return { n, mean: [sx / n, sy / n, sz / n].map((x) => +x.toFixed(2)) };
  }, GPIX, get nodesDbg() { return nodes.map((n) => ({ dir: n.dir.map((x) => +x.toFixed(2)), A: +n.A.toFixed(3) })); }, get scaleDbg() { return shellScale; }, snap: (n) => (snapName = n), send, frontDir, reset, P, toggleDemo, setView: (y, p) => { yaw = y; pitch = p; },
  get ready() { return !!mesh && !building; },
  // fast-forward for screenshots: n notes planted at once, already grown
  seed(n) { const t = now_(); for (let i = 0; i < n; i++) { const pk = nearestPocket(frontDir()); if (!pk) break; pk.used = true; arrive({ note: i % 8, pk }, t - 8); } shellScale = FAR_SCALE + (1 - FAR_SCALE) * ss(0, 1, Math.min(1, nodes.length / P.close)); },
  get state() { return { nodes: nodes.length, spheres: spheres.length, pockets: pockets.length, tris: mesh?.tris }; } };
requestAnimationFrame(frame);
