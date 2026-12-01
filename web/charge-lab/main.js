// main.js — Charge Lab: the whole charge, stage after stage, with the approved HUD and container (web/hud-lab) and the
// proto soul with Alma's shader. Everything is a function of ONE clock t (scrub it): the HUD is born, the background
// grades to Entering's colour, the container leaves the HUD, comes to the front, charges with the real charge sound (the
// soul reacts to it and takes the stage's colours), goes back, the background grades to the next stage's colour... up
// to the final charge, where the soul and its container burst into particles and the colour turns to black.
import { GROUPS, defaults, STAGES } from './schema.js';
import { uniformLayout, shaderCode, TITLE_UNIFORMS, titleShaderCode } from './shaders.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';
import { defaults as hudDefaults, ALMA, ALMA_WARM } from '../hud-lab/schema.js';
import * as SCAN from './scan.js';     // the hands platform (web/scan-lab), the scan and the visor's sweep

const STORE = 'chargeLab.v15';  // v15: scene 1 starts with the hands platform; the charges: a plain background, particles at the end
const $ = id => document.getElementById(id);
let store = { P: defaults(), presets: {}, scene: 'charge' };
try { const s = JSON.parse(localStorage.getItem(STORE) || 'null'); if (s) store = { ...store, ...s, P: { ...defaults(), ...(s.P || {}) } }; } catch (e) { }
const P = store.P;
let saveH = 0;
const save = () => { clearTimeout(saveH); saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(store)); } catch (e) { } }, 300); };
let HP = hudDefaults();          // the approved HUD material values (replaced by Beltrán's preset at start)

// ---------------------------------------------------------------- math
const V3 = {
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  scale: (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  lerp: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t],
};
function mul4(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; }
  return o;
}
function perspective(fovy, aspect, near, far) {
  const f = 1 / Math.tan(fovy / 2), m = new Float32Array(16);
  m[0] = f / aspect; m[5] = f; m[10] = far / (near - far); m[11] = -1; m[14] = near * far / (near - far);
  return m;
}
function lookDir(eye, f, up = [0, 1, 0]) {
  const r = V3.norm(V3.cross(f, up)), u = V3.cross(r, f), m = new Float32Array(16);
  m[0] = r[0]; m[4] = r[1]; m[8] = r[2]; m[12] = -V3.dot(r, eye);
  m[1] = u[0]; m[5] = u[1]; m[9] = u[2]; m[13] = -V3.dot(u, eye);
  m[2] = -f[0]; m[6] = -f[1]; m[10] = -f[2]; m[14] = V3.dot(f, eye); m[15] = 1;
  return m;
}
function invert4(m) {
  const a = m, o = new Float32Array(16);
  const b00 = a[0] * a[5] - a[1] * a[4], b01 = a[0] * a[6] - a[2] * a[4], b02 = a[0] * a[7] - a[3] * a[4];
  const b03 = a[1] * a[6] - a[2] * a[5], b04 = a[1] * a[7] - a[3] * a[5], b05 = a[2] * a[7] - a[3] * a[6];
  const b06 = a[8] * a[13] - a[9] * a[12], b07 = a[8] * a[14] - a[10] * a[12], b08 = a[8] * a[15] - a[11] * a[12];
  const b09 = a[9] * a[14] - a[10] * a[13], b10 = a[9] * a[15] - a[11] * a[13], b11 = a[10] * a[15] - a[11] * a[14];
  let det = b00 * b11 - b01 * b10 + b02 * b09 + b03 * b08 - b04 * b07 + b05 * b06; det = det ? 1 / det : 0;
  o[0] = (a[5] * b11 - a[6] * b10 + a[7] * b09) * det; o[1] = (a[2] * b10 - a[1] * b11 - a[3] * b09) * det;
  o[2] = (a[13] * b05 - a[14] * b04 + a[15] * b03) * det; o[3] = (a[10] * b04 - a[9] * b05 - a[11] * b03) * det;
  o[4] = (a[6] * b08 - a[4] * b11 - a[7] * b07) * det; o[5] = (a[0] * b11 - a[2] * b08 + a[3] * b07) * det;
  o[6] = (a[14] * b02 - a[12] * b05 - a[15] * b01) * det; o[7] = (a[8] * b05 - a[10] * b02 + a[11] * b01) * det;
  o[8] = (a[4] * b10 - a[5] * b08 + a[7] * b06) * det; o[9] = (a[1] * b08 - a[0] * b10 - a[3] * b06) * det;
  o[10] = (a[12] * b04 - a[13] * b02 + a[15] * b00) * det; o[11] = (a[9] * b02 - a[8] * b04 - a[11] * b00) * det;
  o[12] = (a[5] * b07 - a[4] * b09 - a[6] * b06) * det; o[13] = (a[0] * b09 - a[1] * b07 + a[2] * b06) * det;
  o[14] = (a[13] * b01 - a[12] * b03 - a[14] * b00) * det; o[15] = (a[8] * b03 - a[9] * b01 + a[10] * b00) * det;
  return o;
}
const Q = {
  axis: (ax, ang) => { const s = Math.sin(ang / 2), n = V3.norm(ax); return [n[0] * s, n[1] * s, n[2] * s, Math.cos(ang / 2)]; },
  mul: (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
    a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]],
  rot: (q, v) => { const t = V3.scale(V3.cross(q, v), 2); return V3.add(V3.add(v, V3.scale(t, q[3])), V3.cross(q, t)); },
  basis: (x, y, z) => {                                  // rotation whose local axes are x, y, z (columns)
    const m00 = x[0], m11 = y[1], m22 = z[2], tr = m00 + m11 + m22; let q;
    if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; q = [(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, 0.25 * s]; }
    else if (m00 > m11 && m00 > m22) { const s = Math.sqrt(1 + m00 - m11 - m22) * 2; q = [0.25 * s, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s]; }
    else if (m11 > m22) { const s = Math.sqrt(1 + m11 - m00 - m22) * 2; q = [(y[0] + x[1]) / s, 0.25 * s, (z[1] + y[2]) / s, (z[0] - x[2]) / s]; }
    else { const s = Math.sqrt(1 + m22 - m00 - m11) * 2; q = [(z[0] + x[2]) / s, (z[1] + y[2]) / s, 0.25 * s, (x[1] - y[0]) / s]; }
    const l = Math.hypot(...q); return q.map(c => c / l);
  },
  slerp: (a, b, t) => {
    let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; let bb = b;
    if (d < 0) { d = -d; bb = b.map(c => -c); }
    if (d > 0.9995) { const r = a.map((c, i) => c + (bb[i] - c) * t); const l = Math.hypot(...r); return r.map(c => c / l); }
    const th = Math.acos(d), s = Math.sin(th), wa = Math.sin((1 - t) * th) / s, wb = Math.sin(t * th) / s;
    return a.map((c, i) => c * wa + bb[i] * wb);
  },
};
function trs(pos, q, s) {
  const [x, y, z, w] = q, m = new Float32Array(16);
  m[0] = (1 - 2 * (y * y + z * z)) * s; m[1] = 2 * (x * y + z * w) * s; m[2] = 2 * (x * z - y * w) * s;
  m[4] = 2 * (x * y - z * w) * s; m[5] = (1 - 2 * (x * x + z * z)) * s; m[6] = 2 * (y * z + x * w) * s;
  m[8] = 2 * (x * z + y * w) * s; m[9] = 2 * (y * z - x * w) * s; m[10] = (1 - 2 * (x * x + y * y)) * s;
  m[12] = pos[0]; m[13] = pos[1]; m[14] = pos[2]; m[15] = 1;
  return m;
}
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const smoother = x => { x = clamp01(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const back = (p, k) => p <= 0 ? 0 : (p >= 1 ? 1 : 1 + (k + 1) * Math.pow(p - 1, 3) + k * Math.pow(p - 1, 2));
const easeOut = x => 1 - Math.pow(1 - clamp01(x), 3);
const mix = (a, b, t) => a + (b - a) * t;
const mixC = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];

// ---------------------------------------------------------------- GPU
const canvas = $('c');
let device, ctx, format, pipes, layout, msaaTex, depthTex, sph = null, bgl;
const MESHES = {};
const SAMPLES = 4;
const OBJ = {};            // hud, cont: { data, buf, bind }
function fail(msg) { const e = $('err'); e.style.display = 'block'; e.textContent = msg; }
async function initGPU() {
  if (!navigator.gpu) throw new Error('This browser has no WebGPU. Use a recent Chrome or Edge.');
  const adapter = await navigator.gpu.requestAdapter();
  device = await adapter.requestDevice();
  device.addEventListener('uncapturederror', e => { console.error(e.error); fail('GPU: ' + e.error.message); });
  ctx = canvas.getContext('webgpu'); format = navigator.gpu.getPreferredCanvasFormat();
  ctx.configure({ device, format, alphaMode: 'opaque' });
  layout = uniformLayout();
  const code = shaderCode(layout.wgsl);
  const module = device.createShaderModule({ code });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('WGSL:\n' + errs.map(m => `line ${m.lineNum}:${m.linePos} ${m.message}\n  ${code.split('\n')[m.lineNum - 1]}`).join('\n'));
  bgl = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
  const blend = { color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  const body = [{ arrayStride: 48, attributes: [
    { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
    { shaderLocation: 2, offset: 24, format: 'float32x4' }, { shaderLocation: 3, offset: 40, format: 'float32x2' }] },
    { arrayStride: 4, attributes: [{ shaderLocation: 4, offset: 0, format: 'float32' }] }];
  const mk = (vs, fs, buffers, o = {}) => device.createRenderPipeline({
    layout: pl, multisample: { count: SAMPLES },
    vertex: { module, entryPoint: vs, buffers },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend ? blend : undefined }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.nodw, depthCompare: o.bg ? 'always' : 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', [], { bg: true, nodw: true }),
    body: mk('vs_body', 'fs_body', body),
    sheet: mk('vs_body', 'fs_sheet', body, { blend: true, nodw: true }),
    alma: mk('vs_alma', 'fs_alma', [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }]),
    halo: mk('vs_halo', 'fs_halo', [], { blend: true, nodw: true }),
    part: mk('vs_part', 'fs_part', [], { blend: true, nodw: true }),
  };
  for (const k of ['hud', 'cont']) {
    const data = new Float32Array(layout.floats);
    const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    OBJ[k] = { data, buf, bind: device.createBindGroup({ layout: bgl, entries: [{ binding: 0, resource: { buffer: buf } }] }) };
  }
  const pos = [], idx = [], NU = 128, NV = 64;
  for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) {
    const t = Math.PI * j / NV, p = 2 * Math.PI * i / NU; pos.push(Math.sin(t) * Math.cos(p), Math.cos(t), Math.sin(t) * Math.sin(p));
  }
  for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) { const a = j * (NU + 1) + i, b = a + 1, c = a + NU + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
  const vb = device.createBuffer({ size: pos.length * 4, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, new Float32Array(pos));
  const ib = device.createBuffer({ size: idx.length * 4, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, new Uint32Array(idx));
  sph = { vb, ib, count: idx.length };
  await SCAN.init(device, format, SAMPLES);
}
function groupOf(name) {
  const g = name.replace(/^pod_/, 'espalda_');
  const m = g.match(/_seg(\d)$/); if (m) return 'seg' + m[1];
  return g;
}
async function getMesh(name) {
  if (MESHES[name]) return MESHES[name];
  const info = await (await fetch(`../hud-lab/${name}.json`)).json();
  const bin = await (await fetch(`../hud-lab/${name}.bin`)).arrayBuffer();
  const V = new Float32Array(bin, 0, info.nv * info.stride), I = new Uint32Array(bin, info.nv * info.stride * 4, info.ni);
  const opq = [], sh = [];
  for (const isl of info.islands) { const dst = isl.piece === 'lamina' ? sh : opq; for (let k = 0; k < isl.ni; k++) dst.push(I[isl.i0 + k]); }
  const vb = device.createBuffer({ size: V.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, V);
  const names = [], piv = [], gv = new Float32Array(info.nv);
  for (const isl of info.islands) {
    const gname = groupOf(isl.name);
    let gi = names.indexOf(gname);
    if (gi < 0) { gi = names.length; names.push(gname); piv.push([1e9, 1e9, 1e9, -1e9, -1e9, -1e9]); }
    const b = piv[gi];
    for (let v = isl.v0; v < isl.v0 + isl.nv; v++) {
      gv[v] = gi;
      for (let c = 0; c < 3; c++) { const x = V[v * info.stride + c]; b[c] = Math.min(b[c], x); b[c + 3] = Math.max(b[c + 3], x); }
    }
  }
  // where each stage's segment is (its direction from the cradle's center): the colour comes in from there
  const segDir = [0, 1, 2, 3, 4].map(() => [0, 0]);
  const cx = name.startsWith('hud') ? info.ameba.center_cm[0] : 0;
  for (let v = 0; v < info.nv; v++) {
    const o = v * info.stride;
    if (Math.round(V[o + 7]) === 8 && V[o + 9] >= 0 && V[o] > cx - 6 && V[o] < cx + 6) {
      const k = Math.min(4, Math.floor(V[o + 9])); segDir[k][0] += V[o] - cx; segDir[k][1] += V[o + 1];
    }
  }
  const gb = device.createBuffer({ size: gv.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(gb, 0, gv);
  const groups = names.map((n, i) => ({ name: n, pivot: [0, 1, 2].map(c => 0.5 * (piv[i][c] + piv[i][c + 3])) }));
  const mkI = a => { if (!a.length) return null; const x = new Uint32Array(a); const ib = device.createBuffer({ size: x.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, x); return { ib, count: x.length }; };
  return (MESHES[name] = { info, vb, gb, groups, opq: mkI(opq), sheet: mkI(sh), segDir: segDir.map(d => { const l = Math.hypot(d[0], d[1]) || 1; return [d[0] / l, d[1] / l, 0]; }) });
}
function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.max(2, Math.floor(canvas.clientWidth * dpr)), h = Math.max(2, Math.floor(canvas.clientHeight * dpr));
  if (canvas.width === w && canvas.height === h && msaaTex) return;
  canvas.width = w; canvas.height = h;
  msaaTex?.destroy(); depthTex?.destroy();
  msaaTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format, usage: GPUTextureUsage.RENDER_ATTACHMENT });
  depthTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format: 'depth24plus', usage: GPUTextureUsage.RENDER_ATTACHMENT });
}

// ---------------------------------------------------------------- SOUNDS: the real ones of the Obra + their envelope
const SND = {
  hover: '/Recursos/Music/Export/FX/ProtoHover.wav',
  out: '/Recursos/Music/Export/FX/SBubbleHoverOut.wav',
  on: '/Recursos/Music/Export/FX/SBubbleHoverOn.wav',
  select: '/Recursos/Music/Export/FX/ProtoSelect.wav',
  charge: '/VR_Test/Plugins/SC_Base/Content/Audio/Charge1.wav',
  final: '/VR_Test/Plugins/SC_Base/Content/Audio/ChargeFinal.wav',
  // Alma's voice in the Hall (the final mix): "This is your soul…", one line per stage, "Each stage will charge…"
  vo05: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_05.wav', vo06b: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_06b.wav',
  vo06c: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_06c.wav', vo06d: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_06d.wav',
  vo06e: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_06e.wav', vo06f: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_06f.wav',
  vo06g: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_06g.wav',
  // the scan (new, 24-11): drafts in Alma's voice, ElevenLabs straight (web/charge-lab/audio/vo_scan.json has the texts)
  voScanA: '/web/charge-lab/audio/VO_SCAN_A.wav', voScanB: '/web/charge-lab/audio/VO_SCAN_B.wav',
};
const AU = { ctx: null, buf: {}, env: {}, live: [], gain: null };
const ENV_HZ = 100;
// The same analysis Alma does to her voice (alma-lab audio.js), run once over the charge sound so it stays in sync when
// you scrub: the BP curve 1-e^(-g·√rms) with attack/release (the envelope), the highs (2-8 kHz) and the "syllables"
// (a fast follower rising over a slow one) — each syllable becomes a ring over the skin.
const ALMA_G = { attack: 0.05, release: 0.28, onsetThresh: 0.06, onsetGap: 0.14, highGain: 1.2 };
function analyse(buf, gain) {
  const sr = buf.sampleRate, n = buf.length, ch = [...Array(buf.numberOfChannels).keys()].map(c => buf.getChannelData(c));
  const mono = new Float32Array(n); for (const c of ch) for (let i = 0; i < n; i++) mono[i] += c[i] / ch.length;
  const hop = Math.round(sr / ENV_HZ), F = Math.ceil(n / hop), win = 2048;
  const aH = 1 - Math.exp(-2 * Math.PI * 2000 / sr);
  const hiSig = new Float32Array(n); let lp = 0;
  for (let i = 0; i < n; i++) { lp += aH * (mono[i] - lp); hiSig[i] = mono[i] - lp; }
  const env = new Float32Array(F), high = new Float32Array(F), onsets = [];
  const dt = 1 / ENV_HZ, fol = (cur, tgt, a, r) => cur + (tgt - cur) * (1 - Math.exp(-dt / (tgt > cur ? a : r)));
  let e = 0, fast = 0, slow = 0, h = 0, lastOn = -1;
  for (let f = 0; f < F; f++) {
    const end = Math.min(n, (f + 1) * hop), st = Math.max(0, end - win);
    let s2 = 0, h2 = 0; for (let i = st; i < end; i++) { s2 += mono[i] * mono[i]; h2 += hiSig[i] * hiSig[i]; }
    const rms = Math.sqrt(s2 / Math.max(1, end - st)), rmsH = Math.sqrt(h2 / Math.max(1, end - st));
    const target = 1 - Math.exp(-gain * Math.sqrt(rms));
    e = fol(e, target, ALMA_G.attack, ALMA_G.release);
    fast = fol(fast, target, 0.008, 0.06); slow = fol(slow, target, 0.16, 0.3);
    const tt = f * dt, rise = fast - slow;
    if (rise > ALMA_G.onsetThresh && tt - lastOn > ALMA_G.onsetGap && fast > 0.12) { lastOn = tt; onsets.push({ t: tt, s: Math.min(1, 0.35 + rise * 3) }); }
    const db = 20 * Math.log10(rmsH + 1e-9) - 36;           // ≈ Alma's per-bin dB of a 2048 FFT (−30 dB of bins, −6 of window)
    h = fol(h, Math.min(1, Math.max(0, (db + 78) / 46)) * ALMA_G.highGain * (rms > 1e-4 ? 1 : 0), 0.02, 0.15);
    env[f] = e; high[f] = h;
  }
  const cum = new Float32Array(F + 1); for (let i = 0; i < F; i++) cum[i + 1] = cum[i] + env[i] / ENV_HZ;
  onsets.forEach((o, i) => { const a = (Math.sin(i * 12.9898 + 4.1) * 43758.5453 % 1 + 1) % 1 * Math.PI * 2, r = 0.12 + ((Math.sin(i * 78.233) * 9631.7 % 1 + 1) % 1) * 0.3; o.ox = Math.cos(a) * r; o.oy = Math.sin(a) * r * 0.7; });
  return { env, high, cum, onsets, dur: buf.duration, gain };
}
function featAt(name, tl) {                                  // Alma's features of a sound, tl seconds after it started
  const e = AU.env[name]; if (!e || tl < 0) return { env: 0, high: 0, cum: 0 };
  if (tl > e.dur) return { env: 0, high: 0, cum: e.cum[e.cum.length - 1] };
  const f = Math.min(e.env.length - 1, Math.floor(tl * ENV_HZ));
  return { env: e.env[f], high: e.high[f], cum: e.cum[f] };
}
function ripplesAt(name, tl) {                               // the newest 8 rings still alive (5 s)
  const e = AU.env[name]; if (!e || tl < 0) return [];
  const out = [];
  for (let i = e.onsets.length - 1; i >= 0 && out.length < 8; i--) { const o = e.onsets[i], age = tl - o.t; if (age < 0) continue; if (age > 5) break; out.push({ age, str: o.s, ox: o.ox, oy: o.oy }); }
  return out;
}
function reanalyse() { for (const k of ['charge', 'final']) if (AU.buf[k] && (!AU.env[k] || AU.env[k].gain !== P.vGain)) AU.env[k] = analyse(AU.buf[k], P.vGain); }
async function loadSounds() {
  AU.ctx = new (window.AudioContext || window.webkitAudioContext)();
  AU.gain = AU.ctx.createGain(); AU.gain.connect(AU.ctx.destination);
  await Promise.all(Object.entries(SND).map(async ([k, url]) => {
    try {
      const ab = await (await fetch(url)).arrayBuffer();
      AU.buf[k] = await AU.ctx.decodeAudioData(ab);
      if (k === 'charge' || k === 'final') AU.env[k] = analyse(AU.buf[k], P.vGain);
    } catch (e) { console.warn('sound', k, e); }
  }));
  try { Object.assign(AU.buf, await SCAN.sounds(AU.ctx)); } catch (e) { console.warn('scan sounds', e); }   // the scan lab's synthesis
  const nS = Object.keys(SND).length, nL = Object.keys(SND).filter(k => AU.buf[k]).length;
  $('sndInfo').textContent = nL === nS ? 'sounds: the Obra\'s' : `sounds: ${nL}/${nS}`;
  if (store.scene === 'intro') buildTimeline();            // the voices' real lengths
}
function stopSounds() { for (const s of AU.live) { try { s.stop(); } catch (e) { } } AU.live = []; }
function scheduleSounds(t0) {                               // play every event of the timeline from t0 on, in sync
  stopSounds();
  if (!AU.ctx || speed !== 1 || muted) return;
  const now = AU.ctx.currentTime + 0.03;
  for (const ev of TL.events) {
    const b = AU.buf[ev.s]; if (!b) continue;
    if (ev.t + b.duration < t0) continue;
    const src = AU.ctx.createBufferSource(); src.buffer = b;
    const g = AU.ctx.createGain(); g.gain.value = (ev.s === 'charge' || ev.s === 'final') ? P.volCharge : ev.s.startsWith('vo') ? P.volVoice : ev.s.startsWith('sc') ? P.volScan : P.volFx;
    src.connect(g); g.connect(AU.gain);
    if (ev.t >= t0) src.start(now + (ev.t - t0)); else src.start(now, t0 - ev.t);
    AU.live.push(src);
  }
}

// ---------------------------------------------------------------- THE TIMELINE (pure function of P)
const ASM_END = 1.5;
let TL = null;
function buildTimeline() {
  if (store.scene === 'intro') return buildIntro();
  const ev = [], st = [];
  const asm0 = 0.4, asm1 = asm0 + HP.asmTime;
  // (Beltrán 24-11) no stand-in world and no veil: a plain background in the stage's colour, that grades from one
  // stage's colour to the next (from the white of the Hall to Entering first), while the stage's name shows
  let gr0 = Math.max(asm1 + 1.0, 2.6);
  for (let k = 0; k < 5; k++) {
    const fin = k === 4;
    const s = { k, gr0, gr1: gr0 + P.gradeT };
    s.c0 = s.gr1 + P.gapT;                                   // the charge cycle starts (τ = 0)
    const C = fin ? P.finalT : P.chargeT, H = fin ? P.holdT + 0.5 : P.holdT;
    const pop = P.mode === 'pop';
    s.w = P.warn; s.arr = P.warn + P.outT; s.cs = s.arr + 0.17; s.ce = s.cs + C; s.he = s.ce + H;
    s.popIn0 = s.arr - Math.min(1.1, P.outT * 0.7);          // today: silence after the pop, then born in front (1,37 → 2,47)
    ev.push({ t: s.c0, s: 'hover' });
    ev.push({ t: s.c0 + s.w, s: 'out' });
    ev.push({ t: s.c0 + (pop ? s.popIn0 : s.arr), s: 'on' });
    if (!fin) {
      s.rw1 = s.he + P.warn; s.rb1 = s.rw1 + P.backT; s.end = s.rb1 + 0.45;
      s.popBack0 = s.rb1 - Math.min(0.6, P.backT * 0.5);     // today: born again in the HUD with a bounce
      ev.push({ t: s.c0 + s.cs, s: 'charge' });
      ev.push({ t: s.c0 + s.he, s: 'hover' });
      ev.push({ t: s.c0 + s.rw1, s: 'out' });
      ev.push({ t: s.c0 + (pop ? s.popBack0 : s.rb1), s: 'on' });
      ev.push({ t: s.c0 + s.rb1 + 0.05, s: 'select' });
      gr0 = s.c0 + s.end + P.tailT;                          // the next stage's colour comes in
      s.segEnd = gr0 + P.gradeT;
    } else {
      ev.push({ t: s.c0, s: 'final' });                     // the Obra plays ChargeFinal at the start of the last charge
      // "well done, you charged them all — here they are again, fast": the five charges once more, each one a turn of
      // the container that stops with its segment on top, in its colour
      if (P.recapOn) {
        s.rc0 = s.ce + 0.6; s.rcStep = P.recapStep; s.rc1 = s.rc0 + 5 * P.recapStep;
        if (P.recapClick) for (let j = 0; j < 5; j++) ev.push({ t: s.c0 + s.rc0 + (j + 0.85) * P.recapStep, s: 'select' });
        s.he = s.rc1 + (P.finalAll ? 1.2 : 0.6);
      }
      // the end (Beltrán 24-11): the soul and its container tremble more and more (as before a teleport), then PLOP:
      // they vanish in a blink, and fine particles are left that drift away and fade, very organic; meanwhile the
      // stage's colour turns slowly to black, and the HUD comes apart
      s.burst = s.he + P.endTremble;                         // τ of the plop
      s.goT = s.burst + P.endPlop;                           // the soul and the container are gone (τ)
      s.pSpread = P.endPlop * 1.1;                           // the dust leaves over this time (the strands, over 0,45 s)
      s.dis0 = s.c0 + s.burst + 0.4;                         // the HUD comes apart (global time)
      s.bk0 = s.c0 + s.burst + 0.3; s.bk1 = s.bk0 + P.endBlack;   // the colour goes to black (global time)
      s.end = Math.max(s.bk1 - s.c0, s.burst + 0.5 + P.pLife * 1.2, s.goT + HP.asmTime * 0.8) + 1.2;
      s.segEnd = s.bk1;
      ev.push({ t: s.c0 + s.he, s: 'hover' }, { t: s.c0 + s.burst, s: 'out' });   // the teleport's sounds: the notice, the plop
    }
    st.push(s);
  }
  const T = st[4].c0 + st[4].end;
  TL = { scene: 'charge', asm0, asm1, st, events: ev.sort((a, b) => a.t - b.t), T };
  const sc = $('scrub'); sc.max = T.toFixed(2);
  paintTicks();
  return TL;
}

// ---------------------------------------------------------------- places (world, m): the eye at the origin, looking −Z
const EYE = [0, 0, 0];
function hudPose() {
  const H = [0, -P.hudDrop / 100, -P.hudDist / 100];
  const z = V3.norm(V3.sub(EYE, H)), x = V3.norm(V3.cross([0, 1, 0], z)), y = V3.cross(z, x);
  return { pos: H, q: Q.basis(x, y, z), s: P.hudScale };
}
function bendPt(p) { const R = P.bend; if (R < 1) return p; const th = p[0] / R, d = R - p[2]; return [d * Math.sin(th), p[1], R - d * Math.cos(th)]; }
function cradlePose(hud, xcm) {                             // a container of the HUD, bent with the HUD
  const c = bendPt([xcm, 0, 0]);
  const th = P.bend >= 1 ? xcm / P.bend : 0;
  return { pos: V3.add(hud.pos, Q.rot(hud.q, V3.scale(c, 0.01 * hud.s))), q: Q.mul(hud.q, Q.axis([0, 1, 0], -th)), s: hud.s };
}
function frontPose() {
  const intro = store.scene === 'intro';
  const F = [0, P.frontUp / 100, -(intro ? P.introDist : P.frontDist)];
  const z = V3.norm(V3.sub(EYE, F)), x = V3.norm(V3.cross([0, 1, 0], z)), y = V3.cross(z, x);
  return { pos: F, q: Q.basis(x, y, z), s: (intro ? P.introSize : P.frontSize) / 6.83 };   // the container is 6.83 cm across
}
const local = (pose, v) => V3.add(pose.pos, Q.rot(pose.q, V3.scale(v, 0.01 * pose.s)));   // container cm → world
function bez(a, b, c, d, t) { const u = 1 - t; return V3.add(V3.add(V3.scale(a, u * u * u), V3.scale(b, 3 * u * u * t)), V3.add(V3.scale(c, 3 * u * t * t), V3.scale(d, t * t * t))); }
function flight(from, to, x, spin, up) {                    // the container's path between two poses
  const e = smoother(x);
  const lift = [0, P.arc / 100 * up, 0];
  const p1 = V3.add(V3.add(from.pos, lift), V3.scale(V3.sub(to.pos, from.pos), 0.22));
  const p2 = V3.add(V3.add(to.pos, V3.scale(lift, 0.55)), V3.scale(V3.sub(from.pos, to.pos), 0.3));
  const pos = bez(from.pos, p1, p2, to.pos, e);
  // its SIZE IN YOUR VIEW changes smoothly (in log), with the family's bounce at the end; the real scale follows
  // the distance (scaling by the clock alone made it huge half-way, or a dot on the horizon on the way back)
  const dist = p => Math.hypot(...V3.sub(p, EYE));
  const A0 = from.s / dist(from.pos), A1 = to.s / dist(to.pos);
  const g = A1 > A0 ? back(clamp01(x), 0.45) : smoother(x);   // going out it grows ahead and bounces; coming back it shrinks with the approach
  const s = A0 * Math.pow(A1 / A0, g) * dist(pos);
  let q = Q.slerp(from.q, to.q, e);
  if (spin) q = Q.mul(q, Q.axis([0, 0, 1], -2 * Math.PI * spin * easeOut(x)));  // clockwise, braking; whole turns
  return { pos, q, s };
}

// ---------------------------------------------------------------- the state at time t
const AMEBA_C = [0, 0, 0.3413], AMEBA_R = 2.4576;
const HUD_C = [9.3867, 0, 0];                                 // the right cradle's centre (HUD cm)
const shake = (t, a, f1, f2, f3, f4) => [a * (0.6 * Math.sin(t * f1) + 0.4 * Math.sin(t * f2 + 1.7)), a * (0.6 * Math.sin(t * f3 + 0.6) + 0.4 * Math.sin(t * f4 + 2.9)), 0];
// the notice before a teleport (as today): it trembles more and more, shrinks a little, swells x1.25 and goes
function noticeScale(p) { return p < 0.55 ? 1 - 0.08 * Math.sin(Math.PI * p / 0.55) : 1 + 0.25 * smooth(0.55, 1, p); }
function chargeGate(s, tau) { return smoother((tau - s.cs) / (s.ce - s.cs)); }   // how far the colour has come
// big in front: from the moment it is born there (and starts trembling) until it goes
function frontWindow(s) {
  const fin = s.k === 4;
  return { bornAt: P.mode === 'pop' ? s.popIn0 : s.arr - 0.3, leaveAt: fin ? s.he + 0.2 : s.rw1 + 0.12 };
}
// the soul reacts AS SOON AS it is born in front (Beltrán 24-11): a floor while it is there, the charge sound on top,
// and a ring on its skin when it is born and when the charge starts
function reactAt(s, tau) {
  const fw = frontWindow(s), fin = s.k === 4, nm = fin ? 'final' : 'charge', t0 = fin ? 0 : s.cs;
  const fe = featAt(nm, tau - t0);
  // Beltrán 24-11: "that it doesn't rise and fall with the sound; intense all the time" -> an even reaction while it
  // is big in front (Alma's voice shape, driven by a constant instead of the sound), calm back in the HUD
  const w = smooth(fw.bornAt, fw.bornAt + 0.2, tau) * (1 - smooth(fw.leaveAt, fw.leaveAt + 0.4, tau));
  return { env: P.reactLevel * w, high: 0.7 * w, raw: fe.env, gate: smooth(fw.bornAt, fw.bornAt + 0.2, tau), w, fw, nm, t0 };
}
// rings over the skin at an even pace while it is in front (instead of the sound's "syllables")
function evenRings(fw, tau, w) {
  const out = [], dt = 1 / Math.max(0.2, P.ringRate);
  const last = Math.floor((Math.min(tau, fw.leaveAt) - fw.bornAt) / dt);
  for (let i = last; i >= 1 && out.length < 8; i--) {     // (none at the very birth: the container is still growing)
    const ts = fw.bornAt + i * dt, age = tau - ts; if (age < 0) continue; if (age > 5) break;
    const a = (Math.sin(i * 12.9898 + 4.1) * 43758.5453 % 1 + 1) % 1 * Math.PI * 2, r = 0.1 + 0.25 * ((Math.sin(i * 78.233) * 9631.7 % 1 + 1) % 1);
    out.push({ age, str: 0.42 * w, ox: Math.cos(a) * r, oy: Math.sin(a) * r * 0.7 });   // (0,75 folded the skin over itself: a hard edge)
  }
  return out;
}
function stateAt(t) { return store.scene === 'intro' ? stateIntro(t) : stateCharge(t); }
function stateCharge(t) {
  const S = { t, phase: '', stage: -1 };
  const hud = hudPose();
  S.hud = hud;
  // the HUD is born (its own assembly), and in the final it comes apart
  const f4 = TL.st[4];
  if (t < f4.dis0) S.asmT = clamp01((t - TL.asm0) / (TL.asm1 - TL.asm0)) * ASM_END;
  else S.asmT = ASM_END * (1 - clamp01((t - f4.dis0) / (HP.asmTime * 0.8)));
  const nest = cradlePose(hud, 9.3867), sis = cradlePose(hud, -9.3867);
  const front = frontPose();
  // charges, colours: what has already happened
  S.chg = [0, 0, 0, 0, 0];
  S.col = { from: -1, to: -1, fill: 1, vivid: 0, glow: 0, all: 0 };
  S.hudCont = { jit: [0, 0, 0], pulse: 1 };                  // the HUD's own container (cradle, ring, segments)
  S.halos = [];
  let k = -1;
  for (const s of TL.st) if (t >= s.c0) k = s.k;
  for (let j = 0; j < k; j++) S.chg[j] = 1;
  if (k >= 0) S.col = { from: k - 1, to: k - 1, fill: 1, vivid: 0, glow: 0, all: 0 };
  S.cont = null;                                          // the loose container (null = not out)
  S.contAsmT = ASM_END;                                   // its own assembly clock (it comes apart at the end)
  let ameba = { ...nest };                                // where the proto soul is
  let aScale = back(clamp01((S.asmT - 1.05) / 0.35), 1.1);  // it arrives with the HUD (hud-lab _soul window)
  let jit = [0, 0, 0];
  // the voice (Alma's reaction): the charge sound that is playing, and the body's clock (it runs faster with the sound)
  S.voice = { env: 0, high: 0, gate: 0, rips: [], raw: 0 };
  let cumV = 0;
  for (const s of TL.st) {
    const tau = t - s.c0, b = frontWindow(s).bornAt;
    if (tau <= b) continue;
    const t1 = Math.min(tau, b + 22);
    for (let x = b; x < t1; x += 0.05) { const r = reactAt(s, x); cumV += r.env * r.gate * Math.min(0.05, t1 - x); }
  }
  S.soulTime = P.aSpeed * (t + P.speedBoost * P.vReact * cumV);
  if (k >= 0) {
    const s = TL.st[k], tau = t - s.c0, fin = k === 4;
    const nm = fin ? 'final' : 'charge', t0 = fin ? 0 : s.cs;
    const fe = featAt(nm, tau - t0), ra = reactAt(s, tau);
    S.voice = { env: Math.min(P.vCap, ra.env * P.vReact), high: Math.min(1.5, ra.high * P.vReact), gate: ra.gate,
      rips: evenRings(ra.fw, tau, ra.w), raw: fe.env, untinted: P.reactUntinted };
    S.stage = k;
    S.chg[k] = smooth(s.cs, s.ce, tau);
    const ending = !fin && tau > s.end;
    if (ending) { S.chg[k] = 1; S.col = { from: k, to: k, fill: 1, vivid: 0, glow: 0, all: 0 }; }
    else {
      const fill = smoother((tau - s.cs) / (s.ce - s.cs));
      const relax = smooth(s.ce + 0.3, s.ce + 0.3 + P.relaxT, tau);
      const vivid = P.vivid * smooth(s.cs, s.cs + 0.8, tau) * (1 - relax);
      S.col = { from: k - 1, to: k, fill, vivid, glow: 0, all: 0 };
    }
    // ---- the notice in the HUD (both modes): the container and its soul tremble more and more
    if (tau < s.w) {
      const p = tau / s.w, a = 0.3 * P.warnShake * smooth(0, 1, p);           // today: 0,3 cm in the HUD
      S.hudCont.jit = shake(tau, a, 41, 67, 53, 79);
      jit = S.hudCont.jit;
      S.phase = 'Notice: the container trembles in the HUD';
      S.col.glow = 0.25 * smooth(0, 1, p);
      if (P.mode === 'pop') { const sc = noticeScale(p); aScale = sc; S.hudCont.pulse = 1 + (sc - 1) * 0.35; }
    }
    // while it is big in front it trembles, strong and even, from the moment it is born there to the moment it goes
    // (not with the sound: always the same). Back in the HUD it is still.
    const rec = fin && P.recapOn && s.rc0 !== undefined;
    const bornAt = P.mode === 'pop' ? s.popIn0 : s.arr - 0.3;
    const leaveAt = fin ? s.he + 0.2 : s.rw1 + 0.12;
    const soulShakes = fin && tau >= s.ce;                   // charging: only the container; after Surrounding: both
    const chargeShakeAt = () => {
      const r = smooth(bornAt, bornAt + 0.25, tau) * (1 - smooth(leaveAt, leaveAt + 0.5, tau));
      return shake(tau, P.chargeShake / 10 * r / front.s, 83, 109, 97, 127);                 // mm in the world -> container cm
    };
    // the recap's turns: each charge turns the container (whole turns) and stops with that stage's segment on top
    let recAng = 0;
    if (rec && tau >= s.rc0) {
      const deg = Math.PI / 180, step = s.rcStep, xr = (tau - s.rc0) / step;
      const j = Math.max(0, Math.min(4, Math.floor(xr))), x = tau >= s.rc1 ? 1 + (tau - s.rc1) / step : xr - j;
      const Aend = i => i < 0 ? 0 : i * 72 + (i + 1) * P.recapTurns * 360;
      const e = smoother(x / 0.85), after = Math.max(0, x - 0.85) * step;
      recAng = (Aend(j - 1) + (Aend(j) - Aend(j - 1)) * e + 3.5 * Math.sin(after * 17) * Math.exp(-after * 5) * (x > 0.85 ? 1 : 0)) * deg;
    }
    // the notice before going back: the big one trembles (today: 1,2 cm), shrinks and swells
    const backNotice = () => {
      const p = clamp01((tau - s.he) / (s.rw1 - s.he));
      return { jit: shake(tau, 1.2 * P.warnShake * smooth(0, 1, p) / front.s, 47, 61, 53, 71), sc: noticeScale(p) };
    };
    // ---- the halo (light in the air) when the container goes and when it is born, in the soul's colour of that moment
    const haloCol = idx => idx < 0 ? [0.9, 0.93, 1.0] : mixC(mixC(P[`s${idx}P`], P[`s${idx}D`], 0.3), [1, 1, 1], 0.2);
    const cOut = haloCol(k - 1), cBack = haloCol(k);
    const RH = 3.415 * 0.01 * nest.s, RF = 3.415 * 0.01 * front.s;
    const born = (pos, R, t0h, dur, col, core = 1) => {     // a glow in the centre, the ring opens outward
      const x = (tau - t0h) / dur; if (x < 0 || x > 1) return;
      S.halos.push({ pos, R, ringR: mix(0.7, P.haloSize, easeOut(x)), ringW: mix(0.1, 0.32, x),
        ringA: 0.85 * smooth(0, 0.12, x) * Math.pow(1 - x, 1.6), coreA: core * 0.9 * smooth(0, 0.15, x) * (1 - smooth(0.25, 0.8, x)), col });
    };
    const goes = (pos, R, tSpark, col) => {                 // the ring closes onto it and ends in a soft spark
      const dur = P.haloGoTime, t0h = tSpark - 0.88 * dur, x = (tau - t0h) / dur; if (x < 0 || x > 1) return;
      S.halos.push({ pos, R, ringR: mix(P.haloSize * 0.85, 0.3, smoother(x)), ringW: mix(0.28, 0.08, x),
        ringA: 0.8 * smooth(0, 0.3, x) * (1 - smooth(0.85, 1, x)), coreA: smooth(0.7, 0.88, x) * (1 - smooth(0.88, 1, x)), col });
    };
    const hide = 1e-4;
    if (P.mode === 'pop') {
      // ---- TELEPORT (as today): pop in the HUD (the container goes with its soul), silence, born big in front
      // spinning, charges, pop, both born again in the HUD
      goes(nest.pos, RH, s.w + 0.06, cOut);
      born(front.pos, RF, s.popIn0 - 0.05, P.haloTime, cOut);
      if (!fin) { goes(front.pos, RF, s.rw1 + 0.06, cBack); born(nest.pos, RH * 1.15, s.popBack0 - 0.05, P.haloTime * 0.8, cBack); }
      if (tau < s.w) { /* the notice, above */ }
      else if (tau < s.w + 0.12) {
        S.phase = 'Pop: it leaves the HUD';
        const x = smooth(s.w, s.w + 0.12, tau);
        aScale = 1.25 * (1 - x);
        S.hudCont.pulse = mix(1.0875, hide, x);
      } else if (tau < s.popIn0) { S.phase = '...'; aScale = 0; S.hudCont.pulse = hide; }
      else if (fin || tau < s.rw1) {
        S.phase = tau < s.arr ? 'Pop: born in front' : tau < s.cs ? 'Arrives' : tau < s.ce ? (fin ? 'The final charge' : 'Charges') : tau < s.he ? (fin ? 'Charged' : 'Charged: stays lit') : (fin ? 'The world goes to black' : 'Notice: it is going back');
        const x = clamp01((tau - s.popIn0) / (s.arr - s.popIn0));
        const g = mix(0.55, 1, back(clamp01(x / 0.3), 0.6));
        let q = Q.mul(front.q, Q.axis([0, 0, 1], -2 * Math.PI * Math.max(P.spinOut, 1) * easeOut(x)));   // as today: spins braking
        if (fin) q = Q.mul(q, Q.axis([0, 0, 1], recAng));
        let jc = chargeShakeAt(), sc = 1;
        if (!fin && tau >= s.he) { const bn = backNotice(); jc = V3.add(jc, bn.jit); sc = bn.sc; }
        S.cont = { pos: local(front, jc), rest: front.pos, q, s: front.s * g * sc };
        ameba = { ...S.cont, pos: soulShakes ? S.cont.pos : S.cont.rest }; aScale = 1; S.hudCont.pulse = hide;
      } else if (tau < s.rw1 + 0.12) {
        S.phase = 'Pop: it leaves the front';
        S.cont = { ...front, s: front.s * 1.25 * (1 - smooth(s.rw1, s.rw1 + 0.12, tau)) }; ameba = { ...S.cont }; aScale = 1; S.hudCont.pulse = hide;
      } else if (tau < s.popBack0) { S.phase = '...'; aScale = 0; S.hudCont.pulse = hide; }
      else {
        const x = clamp01((tau - s.popBack0) / (s.rb1 - s.popBack0));
        S.phase = tau < s.rb1 ? 'Pop: back in the HUD' : 'Settles';
        aScale = back(x, 1.1);                                                  // as today: 1,1 -> 1
        S.hudCont.pulse = Math.max(hide, back(clamp01(x * 1.15), 0.9));         // the container is born again with it
      }
    } else {
      // ---- GLIDE: the HUD's container itself lifts out and flies (the HUD keeps its empty nest)
      const out = clamp01((tau - s.w) / P.outT);
      const emerge = smooth(0, Math.min(0.3, P.outT * 0.25), tau - s.w);
      born(nest.pos, RH, s.w - 0.05, P.haloTime * 0.7, cOut);
      born(front.pos, RF, s.arr - 0.15, P.haloTime, cOut);
      if (!fin) { born(front.pos, RF * 0.9, s.rw1 - 0.05, P.haloTime * 0.7, cBack); born(nest.pos, RH * 1.15, s.rb1 + 0.3, P.haloTime * 0.8, cBack); }
      if (tau >= s.w) S.hudCont.pulse = hide;                                    // the one that flies IS the HUD's
      if (tau < s.w) { /* the notice, above */ }
      else if (tau < s.arr) {
        S.phase = 'Leaves the HUD and flies to the front';
        const start = { pos: local(nest, [0, 0, mix(0, 0.3, emerge)]), q: nest.q, s: nest.s };
        S.cont = flight(start, front, out, P.spinOut, 1);
      } else if (fin || tau < s.he) {
        S.phase = tau < s.cs ? 'Arrives in front' : tau < s.ce ? (fin ? 'The final charge' : 'Charges') : (fin ? (tau < s.he ? 'Charged' : 'The world goes to black') : 'Charged: stays lit');
        S.cont = { ...front, pos: local(front, chargeShakeAt()), rest: front.pos, q: fin ? Q.mul(front.q, Q.axis([0, 0, 1], recAng)) : front.q };
      } else if (tau < s.rw1) {
        S.phase = 'Notice: it is going back';
        const bn = backNotice();
        S.cont = { ...front, pos: local(front, V3.add(chargeShakeAt(), bn.jit)), rest: front.pos, s: front.s * (1 + (bn.sc - 1) * 0.3) };
      } else if (tau < s.rb1) {
        S.phase = 'Flies back to the HUD';
        S.cont = flight(front, { pos: local(nest, [0, 0, 0.3]), q: nest.q, s: nest.s }, (tau - s.rw1) / P.backT, P.spinBack, 0.6);
      } else {
        const land = smooth(s.rb1, s.rb1 + 0.45, tau);
        S.phase = 'Settles in the HUD';
        if (land < 1) S.cont = { pos: local(nest, [0, 0, mix(0.3, 0, land)]), q: nest.q, s: nest.s };
        else S.hudCont.pulse = 1;                                                // landed: it is the HUD's again
      }
      if (S.cont && !(tau >= s.rb1)) { ameba = { ...S.cont, pos: S.cont.rest && !soulShakes ? S.cont.rest : S.cont.pos }; aScale = 1; }   // out of the HUD it no longer follows the HUD's assembly
    }
    // ---- the RECAP after the last charge: the segments empty, and the five charges come again, fast and stronger
    if (rec && tau >= s.ce) {
      const step = s.rcStep, xr = (tau - s.rc0) / step, j = Math.max(0, Math.min(4, Math.floor(xr))), x = xr - j;
      const drop = smooth(s.rc0 - 0.45, s.rc0, tau);
      for (let i = 0; i < 5; i++) S.chg[i] = tau < s.rc0 ? 1 - drop : tau >= s.rc1 ? 1 : (i < j ? 1 : i > j ? 0 : smooth(0, 0.6, x));
      if (tau >= s.rc0 && tau < s.rc1) {
        S.phase = `All of them again: ${STAGES[j]}`;
        S.col = { from: j === 0 ? 4 : j - 1, to: j, fill: smoother(x / 0.6), vivid: P.vivid, glow: 0, all: 0 };
        // even and stronger: it never falls between colours (no reset), and it does not follow the sound
        S.voice.env = Math.min(P.vCap * P.recapReact, P.reactLevel * P.vReact * P.recapReact);
        S.voice.high = Math.min(1.5, 0.7 * P.vReact * P.recapReact);
        S.voice.gate = 1; S.voice.all = 1;
        const rings = [];
        for (let i = j; i >= 0 && rings.length < 4; i--) { const age = tau - (s.rc0 + i * step); if (age >= 0 && age < 5) rings.push({ age, str: 0.55, ox: 0.16 * Math.cos(i * 2.4), oy: 0.11 * Math.sin(i * 2.4) }); }
        S.voice.rips = [...rings, ...S.voice.rips].slice(0, 8);
      } else if (tau >= s.rc1) {
        if (tau < s.he) S.phase = 'All charged';
        // the reaction keeps going until the soul goes (no reset)
        const fadeR = 1 - smooth(s.he, s.goT, tau);
        S.voice.env = Math.min(P.vCap * P.recapReact, P.reactLevel * P.vReact * P.recapReact) * fadeR;
        S.voice.high = Math.min(1.5, 0.7 * P.vReact * P.recapReact) * fadeR;
        S.voice.gate = 1; S.voice.all = 1;
        if (P.finalAll) S.col = { from: 4, to: 4, fill: smoother((tau - s.rc1) / 0.9), vivid: P.vivid * (1 - smooth(s.rc1 + 0.9, s.rc1 + 0.9 + P.relaxT, tau)), glow: 0, all: 1 };
        else S.col = { from: 3, to: 4, fill: 1, vivid: P.vivid * (1 - smooth(s.rc1, s.rc1 + P.relaxT, tau)), glow: 0, all: 0 };
      }
      for (let i = 0; i < 5; i++) born(front.pos, RF * 0.95, s.rc0 + (i + 0.85) * step - 0.05, 0.9, haloCol(i), 0.2);   // a ring of light at each stop (the soul stays visible)
    }
    if (fin && tau >= s.he) {
      // the end: the soul and its container tremble more and more, shrink a little and swell x1,25 (the teleport's
      // notice), then PLOP: they shrink to nothing in a blink; the particles are what is left
      const p = clamp01((tau - s.he) / Math.max(s.burst - s.he, 1e-3)), x = clamp01((tau - s.burst) / P.endPlop);
      const kS = tau < s.burst ? noticeScale(p) : 1.25 * (1 - smooth(0, 1, x));
      const nj = tau < s.burst ? shake(tau, 1.2 * P.warnShake * smooth(0, 1, p) / front.s, 47, 61, 53, 71) : [0, 0, 0];
      const jig = pose => local({ pos: pose.pos, q: front.q, s: front.s }, nj);   // the trembling (container cm)
      aScale *= kS; ameba = { ...ameba, pos: jig(ameba) };
      if (S.cont) S.cont = kS > 0.002 ? { ...S.cont, pos: jig(S.cont), s: S.cont.s * kS } : null;
      S.phase = tau < s.burst ? 'It trembles' : tau < s.goT ? 'Plop' : 'The particles drift away and fade';
      if (tau >= s.burst) {
        const fit = 1 / (1 + 1.6 * P.aAmp + 0.25 * P.vReact * P.bodySwell);
        S.burst = { C: local(front, AMEBA_C), tau: tau - s.burst, spread: s.pSpread,
          Rs: AMEBA_R * 0.01 * front.s * fit * 1.25, Rc: RF * 1.25, ex: Q.rot(front.q, [1, 0, 0]), ey: Q.rot(front.q, [0, 1, 0]) };
      }
    }
    if (!P.haloOn) S.halos = [];
    if (ending) { S.phase = ''; S.cont = null; ameba = { ...nest }; aScale = 1; S.hudCont = { jit: [0, 0, 0], pulse: 1 }; }
  }
  // the soul: its pose and its size in the cradle (the voice moves the side that faces you; the back rests in the cup)
  const fit = 1 / (1 + 1.6 * P.aAmp + 0.25 * P.vReact * P.bodySwell);
  const aCenter = local(ameba, V3.add(AMEBA_C, jit));
  S.soul = { pos: aCenter, q: ameba.q, r: AMEBA_R * 0.01 * ameba.s * fit * aScale };
  S.sister = { pos: local(sis, AMEBA_C), q: sis.q, r: P.sister ? AMEBA_R * 0.01 * sis.s / (1 + 1.6 * P.aAmp) * back(clamp01((S.asmT - 1.05) / 0.35), 1.1) : 0 };
  // ---- the background (Beltrán 24-11: no stand-in world, no veil): a plain gradient in the stage's colour. Each
  // stage's colour grades in from the previous one (Entering from the white of the Hall) while its name shows; at the
  // end, as the particles drift away, the last colour turns slowly to black.
  S.bg = { a: -1, b: -1, x: 0 }; S.world = 0; S.vphase = 'The HUD is born (in the white of the Hall)';
  for (const s of TL.st) {
    if (t >= s.gr0) {
      S.bg = { a: s.k - 1, b: s.k, x: smoother((t - s.gr0) / (s.gr1 - s.gr0)) }; S.world = s.k;
      S.vphase = t < s.gr1 ? (s.k === 0 ? 'From the white of the Hall to its colour' : 'The colour grades to the next stage') : t < s.c0 ? 'The stage' : '';
    }
    const tIn = s.k === 0 ? TL.asm1 : s.gr0;
    const ta = smooth(tIn, tIn + 0.5, t) * (1 - smooth(s.gr1 - 0.3, s.gr1 + 0.6, t));
    if (ta > 0.001) S.title = { k: s.k, a: ta };
  }
  if (t >= f4.bk0) { S.bg = { a: 4, b: 6, x: smoother((t - f4.bk0) / (f4.bk1 - f4.bk0)) }; S.vphase = 'The colour goes to black'; }
  return S;
}


// =====================================================================================================================
// SCENE 2 · THE FIVE STAGES (the Hall). Alma tells what each stage will do: the container with the soul in front of
// you, big; while she tells each stage the container trembles and that stage's title appears around it, bent along
// a circle next to its segment (the Obra's letter: Microgramma, its colour ramp, the liquid sweep). Then the titles
// go, the HUD is born, and the container teleports into it — the same way as at the end of a charge.
// =====================================================================================================================
const VO_DUR = { vo05: 5.30, vo06b: 2.50, vo06c: 3.27, vo06d: 3.14, vo06e: 3.25, vo06f: 3.73, vo06g: 3.07, voScanA: 3.76, voScanB: 3.39 };   // the final mix
const VO_STAGE = ['vo06b', 'vo06c', 'vo06d', 'vo06e', 'vo06f'];
function buildIntro() {
  const D = { ...VO_DUR };
  for (const k in D) if (AU.buf[k]) D[k] = AU.buf[k].duration;
  const I = { D };
  // first the soul appears alone; Alma says "This is your soul…"; the container forms around it as she finishes
  // "…stages" (Beltrán 24-11), a little slower than in the HUD. The first stage waits until it has formed.
  // (VO_05: the speech ends at 5,12 s of 5,30; "stages" runs from 4,14 to 5,10, its second syllable from ~4,6)
  // (24-11) before all this, the scan: the hands platform, the HUD in your visor, "You've been scanned"
  I.scan = P.scanOn ? SCAN.plan(0, { A: D.voScanA, B: D.voScanB }, P) : null;
  I.tSoul = I.scan ? I.scan.soul : 0.25; I.tSoul1 = I.tSoul + P.introSoulIn;
  I.t05 = I.tSoul + 0.6 * P.introSoulIn;
  // the HUD: born in your visor at the scan; without the scan, there from the start or born as the titles go
  I.tHud0 = I.scan ? I.scan.hud0 : P.introHudEarly ? -10 : I.tOut;
  // (Beltrán 24-11) the HUD is born WITH its container; as Alma says "five different stages" it lifts out of the HUD,
  // goes, and forms around your soul in front of you (the approved assembly). (VO_05: "five" from ~3,34 s,
  // "different" ~3,73, "stages" 4,14 to 5,10.) If the HUD is not there yet, it forms at "stages", as before.
  I.undock = P.introUndock && I.tHud0 + HP.asmTime + 0.2 < I.t05 + P.introUndockAt;
  if (I.undock) { I.ud0 = I.t05 + P.introUndockAt; I.ud1 = I.ud0 + 0.35; I.asm0 = I.ud1 + 0.08; }
  else I.asm0 = I.t05 + D.vo05 - P.introAsmLead;
  I.asm1 = I.asm0 + P.introAsmTime;
  I.tk = []; let t = Math.max(I.t05 + D.vo05 + 0.5, P.introAssemble ? I.asm1 + 0.3 : 0);
  for (let k = 0; k < 5; k++) { I.tk.push(t); t += D[VO_STAGE[k]] + P.introGap; }
  I.t06g = t; I.tOut = t + D.vo06g + 0.35;
  // the titles go and the soul turns white; it stays white and still for a moment, then it trembles and teleports
  // to the HUD (Beltrán 24-11: "there they will give us the pass to go on").
  I.tWhite = I.tOut + P.titleOut;
  I.tw0 = I.tWhite + P.introWhiteHold;                       // the notice before the teleport
  I.tPop = I.tw0 + P.warn; I.tBack0 = I.tPop + 0.12 + 0.45; I.tBack1 = I.tBack0 + 0.6;
  const ev = [{ t: I.t05, s: 'vo05' }, ...VO_STAGE.map((id, k) => ({ t: I.tk[k], s: id })), { t: I.t06g, s: 'vo06g' },
    { t: I.tw0, s: 'hover' }, { t: I.tPop, s: 'out' }, { t: I.tBack0, s: 'on' }, { t: I.tBack1, s: 'select' }, ...(I.scan ? I.scan.events : []),
    ...(I.undock ? [{ t: I.ud1, s: 'out' }] : [])];
  const T = I.tBack1 + 1.8;
  TL = { scene: 'intro', I, events: ev.sort((a, b) => a.t - b.t), T, st: null };
  $('scrub').max = T.toFixed(2);
  paintTicks();
  return TL;
}
function stateIntro(t) {
  const I = TL.I, S = { t, phase: '', vphase: '', stage: -1, world: 0 };
  S.scan = I.scan ? SCAN.stateAt(t, I.scan, P) : null;
  S.gaze = S.scan ? S.scan.gaze : 0;                                  // you look down at the platform, then up
  const hud = hudPose(); S.hud = hud;
  S.asmT = t < I.tHud0 ? 0 : clamp01((t - I.tHud0) / HP.asmTime) * ASM_END;      // the HUD is born after the titles
  const nest = cradlePose(hud, 9.3867), sis = cradlePose(hud, -9.3867), front = frontPose();
  // each stage, while Alma tells it: its segment charges (during her line) and the soul takes its colour from that
  // segment, as if it were charging (Beltrán 24-11). When the titles go, the segments go off and the soul turns white
  // again: nothing has been charged yet.
  const fillDur = k => Math.max(0.8, I.D[VO_STAGE[k]] * 0.85);
  const off = 1 - smooth(I.tOut, I.tOut + P.titleOut, t);
  S.chg = [0, 1, 2, 3, 4].map(k => P.introSegments ? smooth(I.tk[k], I.tk[k] + fillDur(k), t) * off : 0);
  let kc = -1; for (let j = 0; j < 5; j++) if (t >= I.tk[j]) kc = j;
  // each stage's brightness lives on its own clock, so the colour that is leaving keeps relaxing where it was
  // (it used to drop to its calm version the instant the next stage began: a jump at every stage)
  const vividOf = k => {
    if (k < 0) return 0;
    const x = (t - I.tk[k]) / fillDur(k);
    return P.vivid * smooth(0, 0.2, x) * (1 - smooth(1.0, 1.0 + P.relaxT / fillDur(k), x));
  };
  if (!P.introTint || kc < 0) S.col = { from: -1, to: -1, fill: 1, vivid: 0, glow: 0, all: 0 };
  else if (t < I.tOut) {
    const x = (t - I.tk[kc]) / fillDur(kc);
    S.col = { from: kc - 1, to: kc, fill: smoother(x), vivid: vividOf(kc), fromVivid: vividOf(kc - 1), glow: 0, all: 0 };
  } else S.col = { from: 4, to: -1, fill: smoother((t - I.tOut) / P.titleOut), vivid: 0, fromVivid: vividOf(4), glow: 0, all: 0 };   // back to white
  const hide = 1e-4;
  S.hudCont = { jit: [0, 0, 0], pulse: t < I.tBack0 ? hide : Math.max(hide, back(clamp01((t - I.tBack0) / (I.tBack1 - I.tBack0) * 1.15), 0.9)) };
  if (I.undock && t < I.ud1 + 0.12) {                          // the HUD's container: there, then it lifts out and goes
    const x = clamp01((t - I.ud0) / (I.ud1 - I.ud0));
    S.hudCont.jit = [0, 0, 0.5 * easeOut(x)];                  // out of its cup, toward you (cm)
    S.hudCont.pulse = t < I.ud1 ? 1 + 0.0875 * smooth(0, 1, x) : mix(1.0875, hide, smooth(I.ud1, I.ud1 + 0.12, t));
  }
  S.halos = [];
  S.contAsmT = P.introAssemble ? clamp01((t - I.asm0) / P.introAsmTime) * ASM_END : ASM_END;   // it forms around the soul
  S.cont = null;
  let ameba = { ...nest }, aScale = 0;
  const RF = 3.415 * 0.01 * front.s, RH = 3.415 * 0.01 * nest.s;
  const white = [0.9, 0.93, 1.0];
  // the container trembles from the first stage told until it goes; the notice before the teleport, as at a charge
  const on = smooth(I.tk[0] - 0.2, I.tk[0] + 0.3, t) * (1 - smooth(I.tOut, I.tOut + 0.35, t));   // calm once the titles go
  let jc = shake(t, P.introShake / 10 * on / front.s, 83, 109, 97, 127), sc = 1;
  let nj = [0, 0, 0];
  if (t >= I.tw0 && t < I.tPop) {                              // the notice: the container AND the soul tremble
    const p = clamp01((t - I.tw0) / (I.tPop - I.tw0));
    nj = shake(t, 1.2 * P.warnShake * smooth(0, 1, p) / front.s, 47, 61, 53, 71); jc = V3.add(jc, nj); sc = noticeScale(p);
  }
  if (t < I.tPop + 0.12) {
    const k = t < I.tPop ? sc : 1.25 * (1 - smooth(I.tPop, I.tPop + 0.12, t));
    S.cont = { pos: local(front, jc), rest: front.pos, q: front.q, s: front.s * k };
    ameba = { pos: local(front, nj), q: front.q, s: front.s * k };
    aScale = back(clamp01((t - I.tSoul) / P.introSoulIn), 0.6);                 // it appears first, alone, softly
  } else if (t >= I.tBack0) {
    aScale = back(clamp01((t - I.tBack0) / (I.tBack1 - I.tBack0)), 1.1);        // born again in the HUD with a bounce
  }
  if (I.undock && t < I.asm0) S.cont = null;                   // still in the HUD: not yet in front
  // the halo: the ring closes onto it and ends in a spark when it goes; it opens when it is born in the HUD
  const goes = (pos, R, tSpark, col) => {
    const dur = P.haloGoTime, t0h = tSpark - 0.88 * dur, x = (t - t0h) / dur; if (x < 0 || x > 1) return;
    S.halos.push({ pos, R, ringR: mix(P.haloSize * 0.85, 0.3, smoother(x)), ringW: mix(0.28, 0.08, x),
      ringA: 0.8 * smooth(0, 0.3, x) * (1 - smooth(0.85, 1, x)), coreA: smooth(0.7, 0.88, x) * (1 - smooth(0.88, 1, x)), col });
  };
  const born = (pos, R, t0h, dur, col) => {
    const x = (t - t0h) / dur; if (x < 0 || x > 1) return;
    S.halos.push({ pos, R, ringR: mix(0.7, P.haloSize, easeOut(x)), ringW: mix(0.1, 0.32, x),
      ringA: 0.85 * smooth(0, 0.12, x) * Math.pow(1 - x, 1.6), coreA: 0.9 * smooth(0, 0.15, x) * (1 - smooth(0.25, 0.8, x)), col });
  };
  // on the white of the Hall a white halo became a big white stain: here it is pale blue (the cradle's floor) and softer
  const hallHalo = [0.55, 0.68, 0.95];
  born(front.pos, RF * 0.8, I.tSoul, P.introSoulIn * 1.3, hallHalo);              // the soul appears
  if (I.undock) goes(nest.pos, RH, I.ud1 + 0.06, hallHalo);                       // the container leaves the HUD
  goes(front.pos, RF, I.tPop + 0.06, hallHalo);
  born(nest.pos, RH * 1.15, I.tBack0 - 0.05, P.haloTime * 0.8, hallHalo);
  for (const h of S.halos) { h.ringA *= 0.6; h.coreA *= 0.35; }
  if (!P.haloOn) S.halos = [];
  // the soul: white and calm; a soft ring over its skin each time a stage is told
  // it reacts as at a charge (even, not with the voice) while it takes the stages' colours
  const fwI = { bornAt: I.tk[0], leaveAt: I.tOut };
  const wI = (P.introTint ? P.introReact : 0) * smooth(fwI.bornAt, fwI.bornAt + 0.3, t) * (1 - smooth(fwI.leaveAt, fwI.leaveAt + 0.5, t));
  const rips = evenRings(fwI, t, wI);
  // one continuous reaction from the first stage to the last: it reacts all over and its inner light does not wait
  // for each new colour (tied to the new colour's flood, the shape and the light 'reset' at every stage, Beltrán 24-11)
  S.voice = { env: Math.min(P.vCap, P.reactLevel * wI * P.vReact), high: Math.min(1.5, 0.7 * wI * P.vReact), gate: 1, rips, raw: 0, untinted: P.reactUntinted, all: 1, glowAll: 1 };
  S.soulTime = P.aSpeed * t;
  const fit = 1 / (1 + 1.6 * P.aAmp + 0.25 * P.vReact * P.bodySwell);
  S.soul = { pos: local(ameba, AMEBA_C), q: ameba.q, r: AMEBA_R * 0.01 * ameba.s * fit * aScale };
  S.sister = { pos: local(sis, AMEBA_C), q: sis.q, r: P.sister ? AMEBA_R * 0.01 * sis.s / (1 + 1.6 * P.aAmp) * back(clamp01((S.asmT - 1.05) / 0.35), 1.1) : 0 };
  S.bg = { a: -1, b: -1, x: 0 };                                     // the white of the Hall
  // the titles (steady: they do not tremble with the container)
  S.titles = { pose: front, list: [0, 1, 2, 3, 4].map(k => ({
    // the sweeps run from before the first letter (-0,16) to past the last (1,16): at 0 nothing has come or gone
    reveal: clamp01((t - I.tk[k]) / P.titleIn) * 1.32 - 0.16, out: clamp01((t - I.tOut - k * 0.06) / P.titleOut) * 1.32 - 0.16, alpha: 1, glow: P.titleGlow })) };
  // what is happening
  let k = -1; for (let j = 0; j < 5; j++) if (t >= I.tk[j]) k = j;
  S.stage = k;
  const vo05 = '"This is your soul. It will grow with you through five different stages."';
  S.phase = t < I.t05 ? 'Your soul appears'
    : I.undock && t >= I.ud0 && t < I.asm0 ? 'The container lifts out of the HUD and goes ("five different stages")'
    : t < I.asm0 ? vo05
    : t < I.asm1 && P.introAssemble ? (I.undock ? 'It forms around your soul, in front of you' : 'The container forms around your soul (as she says "stages")')
    : t < I.tk[0] ? (t < I.t05 + I.D.vo05 ? vo05 : '...')
    : t < I.t06g ? `${STAGES[k]}: Alma tells it, its title appears around the container`
    : t < I.tOut ? '"Each stage will charge one part of your soul."'
    : t < I.tWhite ? 'The titles go, the soul turns white (the HUD is born)' : t < I.tw0 ? 'White, still'
    : t < I.tPop ? 'Notice: the container trembles' : t < I.tPop + 0.12 ? 'Pop: it leaves the front'
    : t < I.tBack0 ? '...' : t < I.tBack1 ? 'Pop: born again in the HUD' : 'In the HUD';
  if (S.scan && t < I.tSoul) S.phase = S.scan.phase;
  return S;
}

// ---- the titles' letters: an atlas drawn with the Obra's letter (R = sharp, G = soft glow), with its mipmaps
const TG = { pipe: null, buf: null, data: null, layout: null, tex: null, bind: null, vb: null, ib: null, count: 0, atlas: null, font: '' };
function layoutOf(list, name) {
  const off = {}; let o = 0; let wgsl = `struct ${name} {\n`;
  for (const [n, t] of list) {
    off[n] = o;
    if (t === 'm4') { wgsl += `  ${n}: mat4x4f,\n`; o += 16; }
    else if (t === 'v4') { wgsl += `  ${n}: vec4f,\n`; o += 4; }
    else { const c = +t.split(':')[1]; wgsl += `  ${n}: array<vec4f, ${c}>,\n`; o += 4 * c; }
  }
  return { off, floats: o, wgsl: wgsl + '};\n' };
}
async function initTitles() {
  TG.layout = layoutOf(TITLE_UNIFORMS, 'TU');
  const module = device.createShaderModule({ code: titleShaderCode(TG.layout.wgsl) });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('WGSL (titles):\n' + errs.map(m => `line ${m.lineNum}: ${m.message}`).join('\n'));
  const bgl = device.createBindGroupLayout({ entries: [
    { binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } },
    { binding: 1, visibility: GPUShaderStage.FRAGMENT, texture: {} },
    { binding: 2, visibility: GPUShaderStage.FRAGMENT, sampler: {} }] });
  TG.bgl = bgl;
  const blend = { color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  TG.pipe = device.createRenderPipeline({
    layout: device.createPipelineLayout({ bindGroupLayouts: [bgl] }), multisample: { count: SAMPLES },
    vertex: { module, entryPoint: 'vs_title', buffers: [{ arrayStride: 28, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x2' }, { shaderLocation: 2, offset: 20, format: 'float32x2' }] }] },
    fragment: { module, entryPoint: 'fs_title', targets: [{ format, blend }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'less' },
  });
  TG.data = new Float32Array(TG.layout.floats);
  TG.buf = device.createBuffer({ size: TG.data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  TG.samp = device.createSampler({ magFilter: 'linear', minFilter: 'linear', mipmapFilter: 'linear', maxAnisotropy: 8 });
  await buildTitleAtlas();
}
async function buildTitleAtlas() {
  const W = 2048, rowH = 256, H = rowH * 5, pad = 22;
  try { await document.fonts.load('150px Microgramma'); } catch (e) { }
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d', { willReadFrequently: true });
  // is the Obra's letter here? (it is installed on this computer; the fallback is a wide sans)
  g.font = '60px Microgramma, monospace'; const a = g.measureText('SOUL CHARGER').width; g.font = '60px monospace'; const b = g.measureText('SOUL CHARGER').width;
  TG.font = Math.abs(a - b) > 0.5 ? 'Microgramma' : 'fallback';
  const fam = TG.font === 'Microgramma' ? 'Microgramma' : '"Eurostile", "Segoe UI", sans-serif';
  let fpx = 150, rows;
  for (; fpx > 40; fpx -= 6) {
    g.font = `${fpx}px ${fam}`; g.letterSpacing = `${(P.titleTrack * fpx).toFixed(2)}px`;
    const capPx = g.measureText('H').actualBoundingBoxAscent;
    rows = STAGES.map((n, k) => {
      const txt = n.toUpperCase(), w = g.measureText(txt).width - P.titleTrack * fpx;
      return { txt, w, pad, capPx, top: k * rowH, base: k * rowH + rowH / 2 + capPx / 2 };
    });
    if (rows.every(r => r.w + 2 * pad <= W)) break;
  }
  const draw = (blur) => {
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.filter = blur ? `blur(${blur}px)` : 'none';
    g.font = `${fpx}px ${fam}`; g.letterSpacing = `${(P.titleTrack * fpx).toFixed(2)}px`; g.fillStyle = '#fff'; g.textBaseline = 'alphabetic';
    for (const r of rows) g.fillText(r.txt, r.pad, r.base);
    const d = g.getImageData(0, 0, W, H).data; g.filter = 'none'; return d;
  };
  const sharp = draw(0), soft = draw(14);
  let lvl = new Uint8Array(W * H * 4);
  for (let i = 0; i < W * H; i++) { lvl[i * 4] = sharp[i * 4 + 3]; lvl[i * 4 + 1] = Math.min(255, soft[i * 4 + 3] * 1.8); lvl[i * 4 + 3] = 255; }
  const mips = 1 + Math.floor(Math.log2(Math.max(W, H)));
  TG.tex?.destroy();
  TG.tex = device.createTexture({ size: [W, H], format: 'rgba8unorm', mipLevelCount: mips, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
  let w = W, h = H;
  for (let m = 0; m < mips; m++) {
    device.queue.writeTexture({ texture: TG.tex, mipLevel: m }, lvl, { bytesPerRow: w * 4 }, [w, h]);
    const w2 = Math.max(1, w >> 1), h2 = Math.max(1, h >> 1), nx = new Uint8Array(w2 * h2 * 4);
    for (let y = 0; y < h2; y++) for (let x = 0; x < w2; x++) for (let c = 0; c < 4; c++) {
      const x0 = Math.min(w - 1, x * 2), x1 = Math.min(w - 1, x * 2 + 1), y0 = Math.min(h - 1, y * 2), y1 = Math.min(h - 1, y * 2 + 1);
      nx[(y * w2 + x) * 4 + c] = (lvl[(y0 * w + x0) * 4 + c] + lvl[(y0 * w + x1) * 4 + c] + lvl[(y1 * w + x0) * 4 + c] + lvl[(y1 * w + x1) * 4 + c] + 2) >> 2;
    }
    lvl = nx; w = w2; h = h2;
  }
  TG.atlas = { W, H, rowH, rows, fpx };
  TG.bind = device.createBindGroup({ layout: TG.bgl, entries: [{ binding: 0, resource: { buffer: TG.buf } }, { binding: 1, resource: TG.tex.createView() }, { binding: 2, resource: TG.samp }] });
  buildTitleMesh();
  if ($('fontInfo')) $('fontInfo').textContent = (TG.font === 'Microgramma' ? 'titles: Microgramma' : 'titles: Microgramma not found, fallback') + (TG.capCm ? `, ${TG.capCm.toFixed(1)} cm` : '');
}
// each title bent along a circle around the container, centred on its own segment; the ones below read left to right
// with their tops toward the centre (so every one reads upright)
function buildTitleMesh() {
  const A = TG.atlas; if (!A) return;
  const front = frontPose(), Rw = 3.415 * 0.01 * front.s, r = P.titleRing * Rw;
  const longest = Math.max(...A.rows.map(m => (m.w + 2 * m.pad) / m.capPx));      // in capital heights
  const h = Math.min(P.titleCap / 100, (68 * Math.PI / 180) * r / longest);       // its fifth of the circle, with a small gap
  TG.capCm = h * 100;
  const V = [], Ix = [], N = 72;
  A.rows.forEach((m, k) => {
    const pxPerM = m.capPx / h, Wpx = m.w + 2 * m.pad, span = Wpx / pxPerM / r;
    const d = MESHES.cont_B.segDir[k], th = Math.atan2(d[0], d[1]);           // clockwise from the top
    const top = Math.cos(th) > -0.2;
    const capC = m.base - m.capPx / 2;
    const v0 = V.length / 7;
    for (let i = 0; i <= N; i++) {
      const f = i / N, phi = top ? th - span / 2 + f * span : th + span / 2 - f * span;
      for (const yy of [m.top, m.top + A.rowH]) {
        const off = (capC - yy) / pxPerM, rho = top ? r + off : r - off;
        V.push(rho * Math.sin(phi), rho * Math.cos(phi), 0.012, f * Wpx / A.W, yy / A.H, (f * Wpx - m.pad) / m.w, k);
      }
    }
    for (let i = 0; i < N; i++) { const a = v0 + i * 2, b = a + 1, c = a + 2, e = a + 3; Ix.push(a, b, c, b, e, c); }
  });
  const vd = new Float32Array(V), id = new Uint32Array(Ix);
  TG.vb?.destroy(); TG.ib?.destroy();
  TG.vb = device.createBuffer({ size: vd.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(TG.vb, 0, vd);
  TG.ib = device.createBuffer({ size: id.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(TG.ib, 0, id);
  TG.count = id.length;
}
function drawTitles(pass, vp, S) {
  if (!S.titles || !TG.bind || !TG.count) return;
  const o = TG.layout.off, d = TG.data, f = S.titles.pose;
  d.set(vp, o.viewProj); d.set(trs(f.pos, f.q, 1), o.model); d.set([S.t, 0, 0, 0], o.tcam);
  S.titles.list.forEach((L, k) => {
    d.set([L.reveal, L.out, L.alpha, L.glow], o.tl + k * 4);
    // on the white of the Hall the ramp stays in the stage's deep half (its light tones vanished on white)
    const Pk = P[`s${k}P`], Dk = P[`s${k}D`], tn = P.titleTone;
    const C = [mixC(Pk, Dk, 0.6 + 0.3 * tn), Dk.map(x => x * (1 - 0.2 * tn)), mixC(Pk, Dk, 0.8 + 0.2 * tn).map(x => x * (1 - 0.3 * tn)), mixC(Pk, Dk, 0.5 + 0.35 * tn)];
    C.forEach((c, i) => d.set([...c, 1], o.tc + (k * 4 + i) * 4));
    d.set([...mixC(Pk, Dk, 0.25), 1], o.tg + k * 4);
  });
  device.queue.writeBuffer(TG.buf, 0, d);
  pass.setPipeline(TG.pipe); pass.setBindGroup(0, TG.bind); pass.setVertexBuffer(0, TG.vb); pass.setIndexBuffer(TG.ib, 'uint32'); pass.drawIndexed(TG.count);
}

// ---------------------------------------------------------------- draw
const VIEWS = {
  eye: { pos: [0, 0, 0], yaw: 0, pitch: -7, fov: null },
  side: { pos: [2.3, 0.55, -0.55], look: [0, -0.1, -1.35], fov: 46 },
  hud: { pos: [0.16, 0.02, -0.06], look: [0.03, -0.15, -0.35], fov: 38 },
  wide: { pos: [0.0, 0.35, 1.1], look: [0, -0.15, -1.2], fov: 60 },
};
const cam = { view: 'eye', yaw: 0, pitch: -7 };
function camDir() {
  const v = VIEWS[cam.view];
  if (v.look) {
    const d0 = V3.norm(V3.sub(v.look, v.pos));
    const y0 = Math.atan2(d0[0], -d0[2]), p0 = Math.asin(d0[1]);
    const y = y0 + cam.yaw * Math.PI / 180, p = Math.max(-1.5, Math.min(1.5, p0 + cam.pitch * Math.PI / 180));
    return [Math.sin(y) * Math.cos(p), Math.sin(p), -Math.cos(y) * Math.cos(p)];
  }
  const y = cam.yaw * Math.PI / 180, p = (cam.pitch + (cam.view === 'eye' && S && S.gaze ? S.gaze : 0)) * Math.PI / 180;
  return [Math.sin(y) * Math.cos(p), Math.sin(p), -Math.cos(y) * Math.cos(p)];
}
function setView(k) {
  cam.view = k; cam.yaw = 0; cam.pitch = k === 'eye' ? -7 : 0;
  document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b.dataset.v === k));
}
const TABLE_HUD = {
  cara_L: { t: [0.00, 0.50], from: [-3, 0, 3], axis: [0, 1, 0], ang: -30 }, cara_R: { t: [0.06, 0.56], from: [3, 0, 3], axis: [0, 1, 0], ang: 30 },
  marco_L: { t: [0.18, 0.66], from: [-1.2, 0, 2.4], axis: [0, 1, 0], ang: -22 }, marco_R: { t: [0.22, 0.70], from: [1.2, 0, 2.4], axis: [0, 1, 0], ang: 22 },
  canto_L: { t: [0.28, 0.76], from: [-4, 1.2, -1.2], axis: [0, 0, 1], ang: -26 }, canto_R: { t: [0.32, 0.80], from: [4, 1.2, -1.2], axis: [0, 0, 1], ang: 26 },
  espalda_L: { t: [0.40, 0.90], from: [-4, -1.2, -2.5], axis: [0, 0, 1], ang: 32 }, espalda_R: { t: [0.44, 0.94], from: [4, -1.2, -2.5], axis: [0, 0, 1], ang: -32 },
  membrana_L: { t: [0.50, 0.92], from: [0, 0, -1.2], axis: [0, 0, 1], ang: 0 }, membrana_R: { t: [0.54, 0.96], from: [0, 0, -1.2], axis: [0, 0, 1], ang: 0 },
  aro_L: { t: [0.60, 1.02], from: [0, 0, 0.9], axis: [0, 0, 1], ang: 40 }, aro_R: { t: [0.64, 1.06], from: [0, 0, 0.9], axis: [0, 0, 1], ang: -40 },
  _sheet: [0.70, 1.15], _charge: [1.20, 1.50],
};
for (let k = 0; k < 5; k++) TABLE_HUD['seg' + k] = { t: [0.86 + 0.07 * k, 1.18 + 0.07 * k], from: [0, 0, 1.0], axis: [0, 0, 1], ang: -30 };
// the loose container's own assembly (hud-lab, approved): it comes apart at the end with the HUD
const TABLE_CONT = {
  cara: { t: [0.00, 0.50], from: [0, 0.8, 1.8], axis: [1, 0, 0], ang: 20 },
  canto: { t: [0.12, 0.60], from: [0, -1.0, -1.2], axis: [1, 0, 0], ang: -22 },
  espalda: { t: [0.24, 0.72], from: [0, 0, -2.4], axis: [1, 0, 0], ang: 28 },
  membrana: { t: [0.36, 0.82], from: [0, 0, -0.8], axis: [0, 0, 1], ang: 0 },
  aro: { t: [0.46, 0.90], from: [0, 0, 0.6], axis: [0, 0, 1], ang: 50 },
  _charge: [1.15, 1.45],
};
for (let k = 0; k < 5; k++) TABLE_CONT['seg' + k] = { t: [0.70 + 0.08 * k, 1.05 + 0.08 * k], from: [0, 0, 0.8], axis: [0, 0, 1], ang: -30 };
function quatDeg(axis, deg) { return Q.axis(axis, deg * Math.PI / 180); }

let timeNow = 0, playing = false, speed = 1, muted = false, loop = false;
let last = performance.now(), fpsN = 0, fpsT = 0, S = null;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  fpsN++; fpsT += dt; if (fpsT > 0.5) { $('fps').textContent = Math.round(fpsN / fpsT) + ' fps'; fpsN = 0; fpsT = 0; }
  if (playing) {
    timeNow += dt * speed;
    if (timeNow >= TL.T) { if (loop) { timeNow = 0; scheduleSounds(0); } else { timeNow = TL.T; setPlaying(false); } }
  }
  render();
  requestAnimationFrame(frame);
}
function put(o, name, vals, idx = 0) { o.data.set(vals, layout.off[name] + idx * 4); }
function fillCommon(o, vp, invVP, S) {
  const t = S.t;
  put(o, 'viewProj', vp); put(o, 'invVP', invVP);
  put(o, 'cam', [...camPos(), t]);
  ['cCara', 'cMarco', 'cMembrana', 'cCanto', 'cEspalda'].forEach((k, i) => put(o, 'col', [...HP[k], 1], i));
  put(o, 'col', [...HP.cLamina, HP.laminaA], 5); put(o, 'col', [...HP.cJunta, 1], 6); put(o, 'col', [...HP.shadeTint, 1], 7);
  put(o, 'col', [...HP.cAro, 1], 8); put(o, 'col', [...HP.cSeg, 1], 9); put(o, 'col', [...HP.cPiso, 1], 10);
  put(o, 'vol', [HP.aoStr, HP.aoPow, HP.hemiStr, HP.faceStr]); put(o, 'key', [HP.keyStr, 0, 0, 0]);
  put(o, 'jnt', [HP.jointW * 0.05, HP.jointStr, HP.glow, P.eeg ? 1 : 0]);
  put(o, 'chg', S.chg.slice(0, 4)); put(o, 'chg2', [S.chg[4], HP.sat, HP.restStr, 0]);
  put(o, 'eegCol', [...HP.cEEG, 1]);
  put(o, 'seg', [HP.segColor, HP.segFoot, HP.segSink * 0.1, HP.inside ?? 1]);
  // the souls
  put(o, 'sph', [...S.soul.pos, S.soul.r], 0); put(o, 'sph', [...S.sister.pos, S.sister.r], 1);
  put(o, 'sq', S.soul.q, 0); put(o, 'sq', S.sister.q, 1);
  put(o, 'sShape', [P.aAmp, P.aFreq, ALMA.detail, ALMA.warp], 0); put(o, 'sShape', [P.aAmp, P.aFreq, ALMA.detail, ALMA.warp], 1);
  put(o, 'sTime', [S.soulTime, 1, Math.min(1.4, S.col.glow), 0], 0); put(o, 'sTime', [P.aSpeed * t * 0.8 + 3.0, 1, 0, 0], 1);
  // Alma's voice: the rings ("syllables"), the envelope, the highs; and where the viewer's eyes are, in the soul's space
  const V = S.voice;
  for (let i = 0; i < 8; i++) { const r = V.rips[i]; put(o, 'rip', r ? [r.age, r.str * P.vReact, r.ox, r.oy] : [0, 0, 0, 0], i); }
  put(o, 'va', [P.rippleAmp, P.rippleSpeed, P.rippleWidth, P.rippleDecay]);
  put(o, 'va2', [P.frontBulge, P.shiver, 22, P.bodySwell]);
  put(o, 'sVoice', [V.env, V.high, V.gate, P.voiceTint]); put(o, 'sV2', [P.voiceRim, V.all ? 1 : 0, V.untinted ?? P.reactUntinted, V.glowAll ? 1 : 0]);
  const qi = q => [-q[0], -q[1], -q[2], q[3]];
  const toEye = V3.norm(V3.sub(EYE, S.soul.pos));
  put(o, 'sView', [...Q.rot(qi(S.soul.q), toEye), 0], 0); put(o, 'sUp', [...Q.rot(qi(S.soul.q), [0, 1, 0]), 0], 0);
  put(o, 'sView', [0, 0, 1, 0], 1); put(o, 'sUp', [0, 1, 0, 0], 1);
  // the halos (appear / go), facing the camera
  const f = camDir(), cr = V3.norm(V3.cross(f, [0, 1, 0])), cu = V3.cross(cr, f);
  put(o, 'camR', [...cr, 0]); put(o, 'camU', [...cu, 0]);
  for (let i = 0; i < 2; i++) {
    const h = S.halos[i];
    put(o, 'halo', h ? [...h.pos, h.R] : [0, 0, 0, 0], i);
    put(o, 'halo2', h ? [h.ringR, h.ringA * P.haloStr, h.coreA * P.haloStr, h.ringW] : [0, 0, 0, 0.1], i);
    put(o, 'haloC', h ? [...h.col, 1] : [0, 0, 0, 0], i);
  }
  put(o, 'sCol', [S.col.from, S.col.to, S.col.fill, S.col.vivid], 0); put(o, 'sCol', [5, 5, 1, 0], 1);
  const dir = S.col.to >= 0 ? MESHES.cont_B.segDir[S.col.to] : [0, 1, 0];
  put(o, 'sFlood', [...dir, P.floodSoft], 0);              // where the colour comes from (soul space), soft edge
  put(o, 'sFlood', [0, 1, 0, 0.5], 1);
  const W = [P.wLight, P.wMid, P.wShadow, mixC(P.wMid, P.wShadow, 0.55), P.wLight, mixC(P.wLight, P.wMid, 0.5), P.wAmbBot];
  W.forEach((c, i) => put(o, 'wPal', [...c, 1], i));
  ALMA_WARM.forEach((c, i) => put(o, 'fPal', [...c, 1], i));
  for (let k = 0; k < 5; k++) { put(o, 'stP', [...P[`s${k}P`], 1], k); put(o, 'stD', [...P[`s${k}D`], 1], k); put(o, 'stDir', [...MESHES.cont_B.segDir[k], 0], k); }
  put(o, 'sMix', [P.restStr, P.flood === 'all' ? 1 : 0, S.col.all, S.col.fromVivid || 0]);
  const az = ALMA.lightAz * Math.PI / 180, el_ = ALMA.lightEl * Math.PI / 180;
  put(o, 'aLight', [Math.sin(az) * Math.cos(el_), Math.sin(el_), Math.cos(az) * Math.cos(el_), ALMA.wrap]);
  put(o, 'aRamp', [ALMA.midPos, ALMA.termPos, ALMA.termWidth, ALMA.termStr]);
  put(o, 'aSurf', [ALMA.cavity, ALMA.rimPow, ALMA.rimStr, ALMA.ambAmt]);
  put(o, 'aMat', [ALMA.rough, ALMA.normalSoft, ALMA.shadowLift, ALMA.grain]); put(o, 'aMat2', [ALMA.grainScale, ALMA.velvet, ALMA.sheen, 0]);
  // the background: a plain gradient in a stage's colour, from one colour to the next (-1 = the white of the Hall, 6 = black)
  const bgOf = idx => idx === -1 ? [[1, 1, 1], [1, 1, 1], 1] : idx === 6 ? [[0, 0, 0], [0, 0, 0], 2] : [P[`s${idx}P`], P[`s${idx}D`], 0];
  const B = S.bg || { a: -1, b: -1, x: 0 };
  const [aP, aD, aw] = bgOf(B.a), [bP, bD, bw] = bgOf(B.b);
  put(o, 'bgA', [...aP, aw]); put(o, 'bgAD', [...aD, 0]); put(o, 'bgB', [...bP, bw]); put(o, 'bgBD', [...bD, 0]);
  put(o, 'bgMix', [B.x, P.bgBright, t, 0]);
  // the particles of the end (the soul and its container burst)
  const pb = S.burst;
  if (pb) {
    put(o, 'pA', [...pb.C, pb.tau]); put(o, 'pB', [pb.Rs, pb.Rc, P.endPlop, pb.spread]);
    put(o, 'pC', [P.pSpeed, P.pDrift, P.pSwirl, P.pSize / 1000]); put(o, 'pD', [P.pLife, P.pCont, P.pBright, P.finalAll ? 1 : 0]);
    put(o, 'pAxX', [...pb.ex, 0]); put(o, 'pAxY', [...pb.ey, 0]);
    for (let k = 0; k < 5; k++) { put(o, 'pCol', [...P[`s${k}P`], 1], k); put(o, 'pCol', [...P[`s${k}D`], 1], k + 5); }
    put(o, 'pCol', [...P.s4P, 1], 10); put(o, 'pCol', [...P.s4D, 1], 11);   // the soul's last colour (Surrounding)
  }
}
function camPos() { return VIEWS[cam.view].pos; }
function assembly(o, mesh, T, table) {
  mesh.groups.forEach((g, i) => {
    const e = table && table[g.name];
    if (!e) { put(o, 'gq', [0, 0, 0, 1], i); put(o, 'go', [0, 0, 0, table ? (T > 0 ? 1 : 1e-4) : 1], i); put(o, 'gp', [...g.pivot, 0], i); return; }
    const p = clamp01((T - e.t[0]) / (e.t[1] - e.t[0])), k = 1 - back(p, 0.55);
    put(o, 'gq', quatDeg(e.axis, e.ang * (1 - back(p, 0.9))), i);
    put(o, 'go', [e.from[0] * k, e.from[1] * k, e.from[2] * k, Math.max(1e-4, back(p, 1.25))], i);
    put(o, 'gp', [...g.pivot, 0], i);
  });
}
function render() {
  if (!TL || !MESHES.hud_B || !MESHES.cont_B) return;
  resize();
  S = stateAt(timeNow);
  const v = VIEWS[cam.view];
  const fov = (v.fov || P.fov) * Math.PI / 180, aspect = canvas.width / canvas.height;
  const proj = perspective(fov, aspect, 0.004, 60);
  const dir = camDir();
  const view = lookDir(v.pos, dir);
  const vp = mul4(proj, view);
  const invVP = invert4(mul4(proj, lookDir([0, 0, 0], dir)));
  const hud = MESHES.hud_B, cont = MESHES.cont_B;
  // HUD
  const oh = OBJ.hud; fillCommon(oh, vp, invVP, S);
  put(oh, 'model', trs(S.hud.pos, S.hud.q, S.hud.s));
  put(oh, 'bend', [P.bend, HP.hFull * 0.1, HP.hEmpty * 0.1, 0]);
  assembly(oh, hud, S.asmT, TABLE_HUD);
  // the HUD's own container (cradle, ring, segments) trembles before the teleport and gives a small pulse when it goes
  // and comes back: around the cradle's centre. In Unreal these pieces have their own bones (SK_HUD3_SC).
  const hc = S.hudCont;
  if (hc.pulse !== 1 || hc.jit.some(v => v)) {
    hud.groups.forEach((g, i) => {
      if (!/^(membrana_R|aro_R|seg\d)$/.test(g.name)) return;
      const o = layout.off.go + i * 4, sOld = oh.data[o + 3];
      for (let c = 0; c < 3; c++) oh.data[o + c] = oh.data[o + c] * hc.pulse + (g.pivot[c] - HUD_C[c]) * (hc.pulse - 1) + hc.jit[c];
      oh.data[o + 3] = sOld * hc.pulse;
    });
  }
  const TB = TABLE_HUD, T = S.asmT;
  put(oh, 'asmv', [smooth(TB._charge[0], TB._charge[1], T), 1, 0, 0]);
  const pp = clamp01((T - TB._sheet[0]) / (TB._sheet[1] - TB._sheet[0]));
  const ez = x => 1 - Math.pow(1 - clamp01(x), 3);
  put(oh, 'lam', [2.6 * back(clamp01(pp / 0.38), 0.8), 3.0 * ez((pp - 0.32) / 0.38), smooth(0.62, 1, pp), smooth(0, 0.25, pp)]);
  device.queue.writeBuffer(oh.buf, 0, oh.data);
  // the loose container
  const oc = OBJ.cont;
  if (S.cont) {
    fillCommon(oc, vp, invVP, S);
    put(oc, 'model', trs(S.cont.pos, S.cont.q, S.cont.s));
    put(oc, 'bend', [0, HP.hFull * 0.1, HP.hEmpty * 0.1, 0]);
    assembly(oc, cont, S.contAsmT, TABLE_CONT);
    put(oc, 'asmv', [smooth(TABLE_CONT._charge[0], TABLE_CONT._charge[1], S.contAsmT), 1, 0, 0]); put(oc, 'lam', [0, 0, 1, 1]);
    device.queue.writeBuffer(oc.buf, 0, oc.data);
  }
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: [0, 0, 0, 1] }],
    depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
  });
  pass.setBindGroup(0, oh.bind);
  pass.setPipeline(pipes.bg); pass.draw(3);
  pass.setPipeline(pipes.body); pass.setVertexBuffer(0, hud.vb); pass.setVertexBuffer(1, hud.gb); pass.setIndexBuffer(hud.opq.ib, 'uint32'); pass.drawIndexed(hud.opq.count);
  if (S.cont) {
    pass.setBindGroup(0, oc.bind);
    pass.setVertexBuffer(0, cont.vb); pass.setVertexBuffer(1, cont.gb); pass.setIndexBuffer(cont.opq.ib, 'uint32'); pass.drawIndexed(cont.opq.count);
    pass.setBindGroup(0, oh.bind);
  }
  pass.setPipeline(pipes.alma); pass.setVertexBuffer(0, sph.vb); pass.setIndexBuffer(sph.ib, 'uint32'); pass.drawIndexed(sph.count, 2);
  if (S.scan && SCAN.draw(pass, vp, v.pos, S.scan, P)) pass.setBindGroup(0, oh.bind);   // the hands platform, your hands
  if (S.halos.length) { pass.setPipeline(pipes.halo); pass.draw(6, 2); }
  if (S.burst && S.burst.tau < 0.5 + P.pLife * 1.25) { pass.setPipeline(pipes.part); pass.draw(6, Math.round(P.pCount)); }   // the end: particles
  if (S.titles) { drawTitles(pass, vp, S); pass.setBindGroup(0, oh.bind); }
  if (hud.sheet) { pass.setPipeline(pipes.sheet); pass.setVertexBuffer(0, hud.vb); pass.setVertexBuffer(1, hud.gb); pass.setIndexBuffer(hud.sheet.ib, 'uint32'); pass.drawIndexed(hud.sheet.count); }
  if (S.scan && cam.view === 'eye') SCAN.drawVisor(pass, S.scan);     // the light through your visor (it is YOUR view)
  pass.end();
  device.queue.submit([enc.finish()]);
  paintUI();
}

// ---------------------------------------------------------------- UI
function paintTicks() {
  const box = $('ticks'); if (!box || !TL) return; box.innerHTML = '';
  const W = TL.T;
  if (TL.scene === 'intro') {
    TL.I.tk.forEach((t0, k) => {
      const c = P[`s${k}P`], d = P[`s${k}D`];
      const seg = el('i'); seg.style.left = (100 * t0 / W) + '%'; seg.style.width = (100 * TL.I.D[VO_STAGE[k]] / W) + '%';
      seg.style.background = `rgb(${mixC(c, d, 0.5).map(x => Math.round(255 * Math.pow(Math.min(1, x), 1 / 2.2))).join(',')})`; box.appendChild(seg);
      const lab = el('b', null, String(k + 1)); lab.style.left = (100 * t0 / W) + '%'; box.appendChild(lab);
    });
    return;
  }
  TL.st.forEach(s => {
    const c = P[`s${s.k}P`], d = P[`s${s.k}D`];
    const col = `rgb(${mixC(c, d, 0.5).map(x => Math.round(255 * Math.pow(Math.min(1, x), 1 / 2.2))).join(',')})`;
    const seg = el('i'); seg.style.left = (100 * (s.c0) / W) + '%'; seg.style.width = (100 * (s.segEnd - s.c0) / W) + '%'; seg.style.background = col; box.appendChild(seg);
    const lab = el('b', null, String(s.k + 1)); lab.style.left = (100 * s.c0 / W) + '%'; box.appendChild(lab);
  });
}
let lastUI = 0;
function paintUI() {
  const now = performance.now(); if (now - lastUI < 50) return; lastUI = now;
  const sc = $('scrub'); if (document.activeElement !== sc) sc.value = timeNow.toFixed(2);
  $('tnow').textContent = `${timeNow.toFixed(1)} / ${TL.T.toFixed(0)} s`;
  const k = S.world, ph = S.phase || S.vphase;
  if (TL.scene === 'intro') $('status').textContent = S.phase;
  else $('status').textContent = timeNow < TL.st[0].c0 ? S.vphase : `${k + 1} · ${STAGES[k]}${ph ? ' — ' + ph : ''}`;
  const ti = $('title'); const tt = S.title;
  if (tt && P.showTitle && tt.a > 0.01) { ti.textContent = STAGES[tt.k].toUpperCase(); ti.style.opacity = tt.a.toFixed(3); } else ti.style.opacity = 0;
  $('meter').style.width = Math.round(100 * Math.min(1, S.voice.raw || 0)) + '%';
}
function setPlaying(on) {
  playing = on; $('play').textContent = on ? 'Pause' : 'Play';
  if (on) { AU.ctx?.resume(); scheduleSounds(timeNow); } else stopSounds();
}
function seek(t) { timeNow = Math.max(0, Math.min(TL.T, t)); if (playing) scheduleSounds(timeNow); }
function setParam(k, v) {
  P[k] = v; save();
  if (['gradeT', 'endTremble', 'endPlop', 'endBlack', 'pLife', 'gapT', 'tailT', 'warn', 'outT', 'backT', 'chargeT', 'finalT', 'holdT', 'mode', 'recapOn', 'recapStep', 'recapClick', 'finalAll'].includes(k)) { buildTimeline(); if (playing) scheduleSounds(timeNow); }
  if (k === 'vGain') reanalyse();
  if (['introGap', 'introAssemble', 'warn', 'introWhiteHold', 'introHudEarly', 'titleOut', 'introSoulIn', 'introAsmLead', 'introAsmTime', 'introUndock', 'introUndockAt', 'scanOn', 'scanHandsAfter', 'scanHold', 'visorAfter', 'visorTime', 'scanSoulAfter'].includes(k) && store.scene === 'intro') { buildTimeline(); if (playing) scheduleSounds(timeNow); }
  if (['titleRing', 'titleCap', 'frontSize', 'introDist', 'introSize', 'frontUp'].includes(k)) buildTitleMesh();
  if (k === 'titleTrack') buildTitleAtlas();
  if (k === 'volVoice') { if (playing) scheduleSounds(timeNow); }
  if (/^s\dP|^s\dD/.test(k)) paintTicks();
  if (k === 'volCharge' || k === 'volFx') { if (playing) scheduleSounds(timeNow); }
}
function buildPanel() {
  buildGroups($('groups'), GROUPS, k => P[k], setParam);
  const sel = $('presetSel'); sel.innerHTML = '';
  for (const n of Object.keys(store.presets)) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
const SCENE_BLURB = {
  charge: 'The <b>charge</b>, stage after stage, with the approved HUD and container. The proto soul is <b>white</b> until its first charge; each charge gives it the colours of that stage. Between stages the background <b>grades to the next stage&#39;s colour</b>. At the end the soul and its container <b>burst into particles</b> that drift away and fade, as the colour turns to black. Drag to look around.',
  intro: '<b>The scan and the five stages</b>, in the Hall. Alma invites you to rest your hands on the <b>platform</b>: it scans them, a light sweeps <b>your visor</b> and the <b>HUD</b> appears. <i>"You\'ve been scanned"</i>, and your <b>soul</b> appears in front of you. Then the container forms around it, Alma tells each stage and its <b>title appears around it</b>; the titles go and the container <b>teleports</b> into the HUD.',
};
function setScene(sc) {
  store.scene = sc; save(); stopSounds(); timeNow = 0;
  document.querySelectorAll('#scenes button').forEach(b => b.classList.toggle('on', b.dataset.s === sc));
  $('blurb').innerHTML = SCENE_BLURB[sc];
  $('stageChipsLabel').textContent = sc === 'intro' ? 'Go to the stage' : 'Go to the charge of';
  buildTimeline(); buildTitleMesh(); if (playing) scheduleSounds(0);
}
function load(obj) { Object.assign(P, defaults(), obj); save(); buildPanel(); buildTimeline(); }
function bindUI() {
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  $('play').addEventListener('click', () => setPlaying(!playing));
  $('restart').addEventListener('click', () => { seek(0); setPlaying(true); });
  $('scrub').addEventListener('input', e => seek(+e.target.value));
  $('speed').addEventListener('change', e => { speed = +e.target.value; if (playing) scheduleSounds(timeNow); $('sndInfo').textContent = speed === 1 ? 'sounds: the Obra\'s' : 'sound only at 1×'; });
  $('loop').addEventListener('change', e => { loop = e.target.checked; });
  $('mute').addEventListener('change', e => { muted = e.target.checked; if (playing) scheduleSounds(timeNow); });
  document.querySelectorAll('#scenes button').forEach(b => b.addEventListener('click', () => setScene(b.dataset.s)));
  document.querySelectorAll('#stages button').forEach(b => b.addEventListener('click', () => {
    if (TL.scene === 'intro') { if (!b.dataset.veil) { seek(TL.I.tk[+b.dataset.k] - 0.3); if (!playing) setPlaying(true); } return; }
    const s = TL.st[+b.dataset.k];
    seek(b.dataset.veil ? s.gr0 - 0.5 : s.c0 - 0.4); if (!playing) setPlaying(true);
  }));
  $('presetSave').addEventListener('click', () => { const n = prompt('Preset name'); if (!n) return; store.presets[n] = JSON.parse(JSON.stringify(P)); save(); buildPanel(); $('presetSel').value = n; toast('Saved: ' + n); });
  $('presetLoad').addEventListener('click', () => { const n = $('presetSel').value; if (n && store.presets[n]) { load(store.presets[n]); toast('Loaded: ' + n); } });
  $('presetDel').addEventListener('click', () => { const n = $('presetSel').value; if (n && confirm('Delete ' + n + '?')) { delete store.presets[n]; save(); buildPanel(); } });
  $('resetAll').addEventListener('click', () => { if (confirm('Back to the defaults?')) load({}); });
  $('exportAll').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ nombre: 'ChargeLab', guardado: new Date().toISOString(), P }, null, 1)], { type: 'application/json' });
    const a = el('a'); a.href = URL.createObjectURL(blob); a.download = 'charge-lab.json'; a.click();
  });
  window.addEventListener('keydown', e => {
    if (e.target.tagName === 'INPUT' && e.target.type !== 'range') return;
    if (e.code === 'Space') { e.preventDefault(); setPlaying(!playing); }
    if (/^Digit[1-5]$/.test(e.code)) { const k = +e.code.slice(5) - 1; seek(TL.scene === 'intro' ? TL.I.tk[k] - 0.3 : TL.st[k].c0 - 0.4); if (!playing) setPlaying(true); }
    if (e.key === 'r' || e.key === 'R') { seek(0); setPlaying(true); }
  });
  let drag = null;
  canvas.addEventListener('pointerdown', ev => { canvas.setPointerCapture(ev.pointerId); drag = { x: ev.clientX, y: ev.clientY }; });
  canvas.addEventListener('pointermove', ev => {
    if (!drag) return;
    cam.yaw -= (ev.clientX - drag.x) * 0.15; cam.pitch = Math.max(-80, Math.min(80, cam.pitch + (ev.clientY - drag.y) * 0.15));
    drag = { x: ev.clientX, y: ev.clientY };
  });
  const up = () => { drag = null; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
}

window.__charge = { P, HP, store, get TL() { return TL; }, get S() { return S; }, seek, setView, setPlaying, cam, stateAt, render, AU, setScene, TG };
(async () => {
  try {
    await initGPU();
    try { const pr = await (await fetch('../hud-lab/presets/Beltran_2026-11-23.json')).json(); HP = { ...hudDefaults(), ...pr.P }; } catch (e) { console.warn('hud preset', e); }
    HP.asmTime = HP.asmTime || 1.2;
    await Promise.all([getMesh('hud_B'), getMesh('cont_B')]);
    buildPanel(); bindUI(); setView('eye');
    await initTitles();
    setScene(store.scene || 'charge');
    loadSounds();
    requestAnimationFrame(frame);
  } catch (e) { fail(String(e && e.message || e)); console.error(e); }
})();
