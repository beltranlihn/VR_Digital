// main.js — Results Lab: the results of the journey, in the Hall. After the last charge the black opens and you are in
// the Hall (hall-lab B); the HUD assembles in front of you, BIG. Its centre window — where the EEG graph went — holds
// the results (panel.js: three designs). In its right cradle, your soul, charged, with its container; in its left
// cradle, a DOME with the drawing you made in Surrounding (three designs). Alma says VO_34a, then VO_34b ("…your
// breath… your heartbeat… your calm… your melody… and what you carry inside") and each part lights up with its word.
// Everything is a function of ONE clock t (scrub it); after the end it keeps living (the dome turns, the soul breathes).
import { GROUPS, defaults } from './schema.js';
import { DATA, STAGES, HANG } from './data.js';
import * as PANEL from './panel.js';
import { buildCap, buildStrokes } from './dome.js';
import { rLayout, rShader, PANEL_WGSL } from './shaders.js';
import * as HALL from './hall.js';
import { uniformLayout, shaderCode } from '../charge-lab/shaders.js';
import { defaults as chargeDefaults } from '../charge-lab/schema.js';
import { defaults as hudDefaults, ALMA, ALMA_WARM } from '../hud-lab/schema.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';

const STORE = 'resultsLab.v1';
const $ = id => document.getElementById(id);
let store = { P: defaults(), presets: {} };
try { const s = JSON.parse(localStorage.getItem(STORE) || 'null'); if (s) store = { ...store, ...s, P: { ...defaults(), ...(s.P || {}) } }; } catch (e) { }
const P = store.P;
// 25-11: the data go in rows (time runs left to right); the circular design was set aside
if ((store.ver || 1) < 2) { P.layout = 'R'; store.ver = 2; }
let saveH = 0;
const save = () => { clearTimeout(saveH); saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(store)); } catch (e) { } }, 300); };
// the charge's values (the soul, the stage colours): the Charge Lab's, as saved in this browser
let CP = chargeDefaults();
try { const s = JSON.parse(localStorage.getItem('chargeLab.v15') || 'null'); if (s && s.P) CP = { ...CP, ...s.P }; } catch (e) { }
let HP = hudDefaults();
PANEL.setColors(CP);

// ---------------------------------------------------------------- math
const V3 = {
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  scale: (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  len: a => Math.hypot(a[0], a[1], a[2]),
};
function mul4(a, b) { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; }
function perspective(fovy, aspect, near, far) { const f = 1 / Math.tan(fovy / 2), m = new Float32Array(16); m[0] = f / aspect; m[5] = f; m[10] = far / (near - far); m[11] = -1; m[14] = near * far / (near - far); return m; }
function lookDir(eye, f, up = [0, 1, 0]) {
  const r = V3.norm(V3.cross(f, up)), u = V3.cross(r, f), m = new Float32Array(16);
  m[0] = r[0]; m[4] = r[1]; m[8] = r[2]; m[12] = -V3.dot(r, eye); m[1] = u[0]; m[5] = u[1]; m[9] = u[2]; m[13] = -V3.dot(u, eye);
  m[2] = -f[0]; m[6] = -f[1]; m[10] = -f[2]; m[14] = V3.dot(f, eye); m[15] = 1; return m;
}
const Q = {
  axis: (ax, ang) => { const s = Math.sin(ang / 2), n = V3.norm(ax); return [n[0] * s, n[1] * s, n[2] * s, Math.cos(ang / 2)]; },
  mul: (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]],
  rot: (q, v) => { const t = V3.scale(V3.cross(q, v), 2); return V3.add(V3.add(v, V3.scale(t, q[3])), V3.cross(q, t)); },
  basis: (x, y, z) => {
    const m00 = x[0], m11 = y[1], m22 = z[2], tr = m00 + m11 + m22; let q;
    if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; q = [(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, 0.25 * s]; }
    else if (m00 > m11 && m00 > m22) { const s = Math.sqrt(1 + m00 - m11 - m22) * 2; q = [0.25 * s, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s]; }
    else if (m11 > m22) { const s = Math.sqrt(1 + m11 - m00 - m22) * 2; q = [(y[0] + x[1]) / s, 0.25 * s, (z[1] + y[2]) / s, (z[0] - x[2]) / s]; }
    else { const s = Math.sqrt(1 + m22 - m00 - m11) * 2; q = [(z[0] + x[2]) / s, (z[1] + y[2]) / s, 0.25 * s, (x[1] - y[0]) / s]; }
    const l = Math.hypot(...q); return q.map(c => c / l);
  },
};
function trs(pos, q, s) {
  const [x, y, z, w] = q, m = new Float32Array(16), sx = Array.isArray(s) ? s : [s, s, s];
  m[0] = (1 - 2 * (y * y + z * z)) * sx[0]; m[1] = 2 * (x * y + z * w) * sx[0]; m[2] = 2 * (x * z - y * w) * sx[0];
  m[4] = 2 * (x * y - z * w) * sx[1]; m[5] = (1 - 2 * (x * x + z * z)) * sx[1]; m[6] = 2 * (y * z + x * w) * sx[1];
  m[8] = 2 * (x * z + y * w) * sx[2]; m[9] = 2 * (y * z - x * w) * sx[2]; m[10] = (1 - 2 * (x * x + y * y)) * sx[2];
  m[12] = pos[0]; m[13] = pos[1]; m[14] = pos[2]; m[15] = 1; return m;
}
function translate(v) { const m = new Float32Array(16); m[0] = m[5] = m[10] = m[15] = 1; m[12] = v[0]; m[13] = v[1]; m[14] = v[2]; return m; }
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const smoother = x => { x = clamp01(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const back = (p, k) => p <= 0 ? 0 : (p >= 1 ? 1 : 1 + (k + 1) * Math.pow(p - 1, 3) + k * Math.pow(p - 1, 2));

// ---------------------------------------------------------------- GPU
const canvas = $('c');
let device, ctx, format, layout, msaaTex, depthTex, pipes = {}, bgl, OH = null, RU = null, hallInfo = null;
const SAMPLES = 4;
const M = {};               // meshes
function fail(msg) { const e = $('err'); e.style.display = 'block'; e.textContent = msg; }
const vbOf = a => { const b = device.createBuffer({ size: a.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(b, 0, a); return b; };
const ibOf = a => { const b = device.createBuffer({ size: Math.max(4, a.byteLength), usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(b, 0, a); return { ib: b, count: a.length }; };
async function compile(code, name) {
  const module = device.createShaderModule({ code });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error(name + ' WGSL:\n' + errs.map(m => `line ${m.lineNum}:${m.linePos} ${m.message}\n  ${code.split('\n')[m.lineNum - 1]}`).join('\n'));
  return module;
}
const PANEL_TEX = { tex: null, levels: [], key: '', bind: null, ubuf: null };
async function initGPU() {
  if (!navigator.gpu) throw new Error('This browser has no WebGPU. Use a recent Chrome or Edge.');
  const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
  device = await adapter.requestDevice();
  device.addEventListener('uncapturederror', e => { console.error(e.error); fail('GPU: ' + e.error.message); });
  ctx = canvas.getContext('webgpu'); format = navigator.gpu.getPreferredCanvasFormat();
  ctx.configure({ device, format, alphaMode: 'opaque' });
  hallInfo = await HALL.init(device, format, SAMPLES);
  const over = { color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  // ---- the HUD, the container and the soul: the Charge Lab's shader (+ the results on the window)
  layout = uniformLayout();
  const cmod = await compile(shaderCode(layout.wgsl) + PANEL_WGSL, 'Charge');
  bgl = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
  const pbgl = device.createBindGroupLayout({ entries: [
    { binding: 0, visibility: GPUShaderStage.FRAGMENT, texture: {} }, { binding: 1, visibility: GPUShaderStage.FRAGMENT, sampler: {} },
    { binding: 2, visibility: GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] }), plP = device.createPipelineLayout({ bindGroupLayouts: [bgl, pbgl] });
  const body = [{ arrayStride: 48, attributes: [
    { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
    { shaderLocation: 2, offset: 24, format: 'float32x4' }, { shaderLocation: 3, offset: 40, format: 'float32x2' }] },
    { arrayStride: 4, attributes: [{ shaderLocation: 4, offset: 0, format: 'float32' }] }];
  const mk = (module, lay, vs, fs, buffers, o = {}) => device.createRenderPipeline({
    layout: lay, multisample: { count: SAMPLES },
    vertex: { module, entryPoint: vs, buffers },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend ? over : undefined }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.nodw, depthCompare: o.always ? 'always' : 'less' },
  });
  pipes.body = mk(cmod, pl, 'vs_body', 'fs_body', body);
  pipes.panel = mk(cmod, plP, 'vs_body', 'fs_panel', body, { blend: true, nodw: true });
  pipes.alma = mk(cmod, pl, 'vs_alma', 'fs_alma', [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }]);
  const data = new Float32Array(layout.floats);
  const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  OH = { data, buf, bind: device.createBindGroup({ layout: bgl, entries: [{ binding: 0, resource: { buffer: buf } }] }) };
  // the results' texture (with its mips: it is read small, across the room) and the window's numbers
  PANEL_TEX.tex = device.createTexture({ size: [PANEL.W, PANEL.H], format: 'rgba8unorm', mipLevelCount: 4, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.RENDER_ATTACHMENT });
  for (let m = 0; m < 4; m++) { const c = document.createElement('canvas'); c.width = Math.max(1, PANEL.W >> m); c.height = Math.max(1, PANEL.H >> m); PANEL_TEX.levels.push(c); }
  PANEL_TEX.ubuf = device.createBuffer({ size: 32, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  const smp = device.createSampler({ magFilter: 'linear', minFilter: 'linear', mipmapFilter: 'linear', maxAnisotropy: 8 });
  PANEL_TEX.bind = device.createBindGroup({ layout: pbgl, entries: [{ binding: 0, resource: PANEL_TEX.tex.createView() }, { binding: 1, resource: smp }, { binding: 2, resource: { buffer: PANEL_TEX.ubuf } }] });
  // ---- the dome, the drawing, the black: this lab's shader
  const rl = rLayout();
  const rmod = await compile(rShader(rl.wgsl), 'Results');
  const rbgl = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
  const rpl = device.createPipelineLayout({ bindGroupLayouts: [rbgl] });
  const domeV = [{ arrayStride: 24, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' }] }];
  const strokeV = [{ arrayStride: 64, attributes: [
    { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' }, { shaderLocation: 2, offset: 24, format: 'float32x3' },
    { shaderLocation: 3, offset: 36, format: 'float32x3' }, { shaderLocation: 4, offset: 48, format: 'float32x4' }] }];
  pipes.dome = mk(rmod, rpl, 'vs_dome', 'fs_dome', domeV, { blend: true, nodw: true });
  pipes.night = mk(rmod, rpl, 'vs_dome', 'fs_night', domeV, { blend: true, nodw: true, always: true });
  pipes.ribbon = mk(rmod, rpl, 'vs_stroke', 'fs_ribbon', strokeV);
  pipes.tube = mk(rmod, rpl, 'vs_stroke', 'fs_tube', strokeV);
  pipes.thread = mk(rmod, rpl, 'vs_stroke', 'fs_thread', strokeV, { blend: true, nodw: true, always: true });
  pipes.black = mk(rmod, rpl, 'vs_full', 'fs_black', [], { blend: true, nodw: true, always: true });
  pipes.you = mk(rmod, rpl, 'vs_you', 'fs_you', [], { blend: true, nodw: true });
  pipes.youA = mk(rmod, rpl, 'vs_you', 'fs_you', [], { blend: true, nodw: true, always: true });
  const rdata = new Float32Array(rl.floats);
  const rbuf = device.createBuffer({ size: rdata.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  RU = { lay: rl, data: rdata, buf: rbuf, bind: device.createBindGroup({ layout: rbgl, entries: [{ binding: 0, resource: { buffer: rbuf } }] }) };
  // ---- meshes: the soul (a sphere the shader shapes), the drawing, the dome
  const pos = [], idx = [], NU = 128, NV = 64;
  for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) { const t = Math.PI * j / NV, p = 2 * Math.PI * i / NU; pos.push(Math.sin(t) * Math.cos(p), Math.cos(t), Math.sin(t) * Math.sin(p)); }
  for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) { const a = j * (NU + 1) + i, b = a + 1, c = a + NU + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
  M.sph = { vb: vbOf(new Float32Array(pos)), ...ibOf(new Uint32Array(idx)) };
  const st = buildStrokes(DATA.drawing);
  M.draw = { strip: vbOf(st.strip), sIdx: ibOf(st.sIdx), tube: vbOf(st.tube), tIdx: ibOf(st.tIdx), center: st.center, radius: st.radius };
  rebuildDome();
}
let domeKey = '';
function rebuildDome() {
  const k = P.domeH.toFixed(3); if (k === domeKey && M.cap) return; domeKey = k;
  const cap = buildCap(P.domeH), night = buildCap(P.domeH, 0.55);
  M.cap = { vb: vbOf(cap.data), ...ibOf(cap.idx) }; M.night = { vb: vbOf(night.data), ...ibOf(night.idx) };
}
function groupOf(name) { const g = name.replace(/^pod_/, 'espalda_'); const m = g.match(/_seg(\d)$/); if (m) return 'seg' + m[1]; return g; }
async function loadHud() {
  const name = 'hud_B';
  const info = await (await fetch(`../hud-lab/${name}.json`)).json();
  const bin = await (await fetch(`../hud-lab/${name}.bin`)).arrayBuffer();
  const V = new Float32Array(bin, 0, info.nv * info.stride), I = new Uint32Array(bin, info.nv * info.stride * 4, info.ni);
  const opq = [], sh = [];
  for (const isl of info.islands) { const dst = isl.piece === 'lamina' ? sh : opq; if (/^membrana_L$|^aro_L$/.test(isl.name) && false) continue; for (let k = 0; k < isl.ni; k++) dst.push(I[isl.i0 + k]); }
  const names = [], piv = [], gv = new Float32Array(info.nv);
  for (const isl of info.islands) {
    const gname = groupOf(isl.name); let gi = names.indexOf(gname);
    if (gi < 0) { gi = names.length; names.push(gname); piv.push([1e9, 1e9, 1e9, -1e9, -1e9, -1e9]); }
    const b = piv[gi];
    for (let v = isl.v0; v < isl.v0 + isl.nv; v++) { gv[v] = gi; for (let c = 0; c < 3; c++) { const x = V[v * info.stride + c]; b[c] = Math.min(b[c], x); b[c + 3] = Math.max(b[c + 3], x); } }
  }
  const segDir = [0, 1, 2, 3, 4].map(() => [0, 0]), cx = info.ameba.center_cm[0];
  for (let v = 0; v < info.nv; v++) { const o = v * info.stride; if (Math.round(V[o + 7]) === 8 && V[o + 9] >= 0 && V[o] > cx - 6 && V[o] < cx + 6) { const k = Math.min(4, Math.floor(V[o + 9])); segDir[k][0] += V[o] - cx; segDir[k][1] += V[o + 1]; } }
  M.hud = { info, vb: vbOf(V), gb: vbOf(gv), groups: names.map((n, i) => ({ name: n, pivot: [0, 1, 2].map(c => 0.5 * (piv[i][c] + piv[i][c + 3])) })),
    opq: ibOf(new Uint32Array(opq)), sheet: ibOf(new Uint32Array(sh)), segDir: segDir.map(d => { const l = Math.hypot(d[0], d[1]) || 1; return [d[0] / l, d[1] / l, 0]; }) };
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

// ---------------------------------------------------------------- SOUNDS: Alma's voices of the Obra, the objects' sounds, the hang (synthesis)
const SND = {
  vo34a: '/VR_Test/Content/SoulCharger/Hall/Audio/VO_34a.wav',     // "As you gently return… notice what has changed."
  vo34b: '/VR_Test/Content/SoulCharger/Obra/Audio/VO_34b.wav',     // "Welcome back. This is what I could perceive of you: …"
  on: '/Recursos/Music/Export/FX/SBubbleHoverOn.wav',
  select: '/Recursos/Music/Export/FX/ProtoSelect.wav',
};
// VO_34b, measured on its waveform: Welcome back 0,02 · This is what I could perceive of you 1,34 · your breath 3,70 ·
// your heartbeat 4,68 · your calm 5,92 · your melody 7,10 · and what you carry inside 8,32–10,02 (10,39 s)
const VO_B_WORDS = [3.70, 4.68, 5.92, 7.10, 8.32];
const VO_DUR = { vo34a: 4.0, vo34b: 10.39 };
const AU = { ctx: null, buf: {}, live: [], gain: null };
async function loadSounds() {
  AU.ctx = new (window.AudioContext || window.webkitAudioContext)();
  AU.gain = AU.ctx.createGain(); AU.gain.connect(AU.ctx.destination);
  await Promise.all(Object.entries(SND).map(async ([k, url]) => { try { AU.buf[k] = await AU.ctx.decodeAudioData(await (await fetch(url)).arrayBuffer()); } catch (e) { console.warn('sound', k, e); } }));
  const n = Object.keys(SND).filter(k => AU.buf[k]).length;
  $('sndInfo').textContent = n === Object.keys(SND).length ? 'sounds: the Obra\'s + the hang' : `sounds: ${n}/${Object.keys(SND).length}`;
}
function stopSounds() { for (const s of AU.live) { try { s.stop(); } catch (e) { } } AU.live = []; }
// the hang, by synthesis (the BP_Harp_SC voice is a sample in Unreal: this is only to hear the melody here)
function hangNote(hz, when, vel) {
  const c = AU.ctx, out = c.createGain(); out.gain.value = 0; out.connect(AU.gain);
  const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 3200; lp.connect(out);
  [[1, 1, 2.6], [2, 0.32, 1.4], [3.01, 0.12, 0.8], [0.5, 0.18, 2.2]].forEach(([m, a, d]) => {
    const o = c.createOscillator(), g = c.createGain(); o.type = 'sine'; o.frequency.value = hz * m;
    g.gain.setValueAtTime(0, when); g.gain.linearRampToValueAtTime(a, when + 0.006); g.gain.setTargetAtTime(0, when + 0.01, d / 3.5);
    o.connect(g); g.connect(lp); o.start(when); o.stop(when + d + 0.3); AU.live.push(o);
  });
  out.gain.setValueAtTime(0.22 * vel * P.volHang, when);
}
function scheduleSounds(t0) {
  stopSounds();
  if (!AU.ctx || speed !== 1 || muted) return;
  const now = AU.ctx.currentTime + 0.03;
  for (const ev of TL.events) {
    if (ev.note) { if (ev.t >= t0) hangNote(ev.note.hz, now + ev.t - t0, ev.note.v); continue; }
    const b = AU.buf[ev.s]; if (!b || ev.t + b.duration < t0) continue;
    const src = AU.ctx.createBufferSource(); src.buffer = b;
    const g = AU.ctx.createGain(); g.gain.value = ev.s.startsWith('vo') ? P.volVoice : P.volFx * (ev.vol ?? 1);
    src.connect(g); g.connect(AU.gain);
    if (ev.t >= t0) src.start(now + (ev.t - t0)); else src.start(now, t0 - ev.t);
    AU.live.push(src);
  }
}
function playMelodyNow() {                                    // a click on the melody: it sounds again
  if (!AU.ctx) return; AU.ctx.resume();
  const now = AU.ctx.currentTime + 0.05, bt = 60 / DATA.melody.bpm;
  DATA.melody.notes.forEach(n => hangNote(n.hz, now + n.beat * bt, n.v));
  manual.melodyAt = timeNow; manual.melodyClock = performance.now();
}

// ---------------------------------------------------------------- THE TIMELINE (a pure function of P)
let TL = null;
function buildTimeline() {
  const ev = [];
  const T = {};
  T.open0 = P.openAt; T.open1 = P.openAt + P.openT;
  T.hud0 = P.hudAt; T.hud1 = P.hudAt + P.hudAsmT;
  T.fill0 = T.hud1 + 0.1;                                    // the five charges come into the segments, one after the other
  T.dome0 = T.hud1 + P.domeAfter - 0.6; T.dome1 = T.dome0 + 0.7;
  T.draw0 = T.dome0 + 0.45; T.draw1 = T.draw0 + P.replayT;
  T.voA = P.voAAt; T.voB = Math.max(T.voA + VO_DUR.vo34a + P.voBGap, T.hud1 + 0.4);
  T.head = T.voB + 0.1;                                      // "Welcome back": the title of the results
  T.words = P.syncWords ? VO_B_WORDS.map(w => T.voB + w) : [0, 1, 2, 3, 4].map(k => T.voB + 1.6 + 0.9 * k);
  T.inside = T.words[4] + 0.6;                               // "…and what you carry inside": the soul and the dome light up
  T.end = T.voB + VO_DUR.vo34b + 3;
  ev.push({ t: T.voA, s: 'vo34a' }, { t: T.voB, s: 'vo34b' }, { t: T.hud1 - 0.25, s: 'on', vol: 0.8 });
  T.words.forEach((w, k) => ev.push({ t: w, s: 'select', vol: 0.45 }));
  // the melody: when its part lights up, the last 8 notes of the loop sound once (D34: dots that sound)
  const bt = 60 / DATA.melody.bpm; T.mel0 = T.words[3] + 0.35;
  DATA.melody.notes.forEach(n => ev.push({ t: T.mel0 + n.beat * bt, note: n }));
  TL = { ...T, T: T.end, events: ev.sort((a, b) => a.t - b.t) };
  $('scrub').max = TL.T.toFixed(2);
  paintTicks();
  return TL;
}

// ---------------------------------------------------------------- places (the Hall's world, m): you are seated, looking −Z
function eye() { return [0, P.eyeH, hallInfo ? hallInfo.seatZ : 2.6]; }
const SCALE = () => P.hudWidth * 100 / 25.6;                 // the HUD is 25.6 cm across
function hudPose() {
  const E = eye(), H = [E[0], E[1] + P.hudUp, E[2] - P.hudDist];
  const z = V3.norm(V3.sub(E, H)), x = V3.norm(V3.cross([0, 1, 0], z)), y = V3.cross(z, x);
  return { pos: H, q: Q.basis(x, y, z), s: SCALE() };
}
const bendR = () => P.hudBend > 0.05 ? P.hudBend * 100 / SCALE() : 0;      // the curve, in the HUD's own cm
function bendPt(p) { const R = bendR(); if (R < 1) return p; const th = p[0] / R, d = R - p[2]; return [d * Math.sin(th), p[1], R - d * Math.cos(th)]; }
function cradlePose(hud, xcm) {
  const c = bendPt([xcm, 0, 0]), R = bendR(), th = R >= 1 ? xcm / R : 0;
  return { pos: V3.add(hud.pos, Q.rot(hud.q, V3.scale(c, 0.01 * hud.s))), q: Q.mul(hud.q, Q.axis([0, 1, 0], -th)), s: hud.s };
}
const local = (pose, v) => V3.add(pose.pos, Q.rot(pose.q, V3.scale(v, 0.01 * pose.s)));
const AMEBA_C = [0, 0, 0.3413], AMEBA_R = 2.4576, CRADLE_X = 9.3867, CRADLE_R = 2.75, FACE_Z = 0.427;

// ---------------------------------------------------------------- the state at time t
const manual = { melodyAt: -1, melodyClock: 0, drawAt: -1 };
let hover = -1;
function stateAt(t) {
  const S = { t, phase: '' };
  S.hud = hudPose();
  S.fade = 1 - smoother((t - TL.open0) / (TL.open1 - TL.open0));
  // the HUD assembles (the approved assembly, slower for its size), then the five charges come into its segments
  S.asmT = Math.min(1.5, Math.max(0, (t - TL.hud0) * 1.2 / P.hudAsmT));
  S.chg = [0, 1, 2, 3, 4].map(k => smooth(TL.fill0 + 0.16 * k, TL.fill0 + 0.16 * k + 0.5, t));
  const nest = cradlePose(S.hud, CRADLE_X);
  S.domePose = cradlePose(S.hud, -CRADLE_X);
  const fit = 1 / (1 + 1.6 * CP.aAmp + 0.25 * CP.vReact * CP.bodySwell);
  const aScale = back(clamp01((S.asmT - 1.05) / 0.35), 1.1);
  // "…and what you carry inside": the soul and the dome light up together
  const ins = P.insideGlow ? Math.exp(-Math.pow((t - TL.inside - 0.7) / 0.85, 2)) : 0;
  S.inside = ins;
  S.soul = { pos: local(nest, AMEBA_C), q: nest.q, r: AMEBA_R * 0.01 * nest.s * fit * aScale };
  S.sister = { pos: local(S.domePose, AMEBA_C), q: S.domePose.q, r: 0 };
  // charged: the five colours (each part from its segment) or Surrounding's; it lives, gently
  const all = P.soulCols === 'all';
  S.col = { from: 4, to: 4, fill: all ? smoother((t - TL.fill0) / 1.2) : 1, vivid: 0.25 + 0.6 * ins, glow: 0.35 * ins, all: all ? 1 : 0 };
  const lv = P.soulReact * (1 + 0.8 * ins);
  const rips = [];
  for (let i = Math.floor(t / 2.2); i >= 1 && rips.length < 8; i--) { const age = t - i * 2.2; if (age > 5) break; const a = i * 2.39996; rips.push({ age, str: 0.3 * lv, ox: 0.25 * Math.cos(a), oy: 0.18 * Math.sin(a) }); }
  S.voice = { env: Math.min(CP.vCap, lv * 0.9), high: 0.4 * lv, gate: 1, rips, raw: 0, all: 1, glowAll: 1, untinted: 1 };
  S.soulTime = CP.aSpeed * t * (1 + 0.6 * P.soulReact);
  S.halos = [];
  // the dome: the glass grows from the cradle, then the drawing draws itself again
  S.dome = back(clamp01((t - TL.dome0) / (TL.dome1 - TL.dome0)), 1.25);
  const d0 = manual.drawAt >= 0 && manual.drawAt <= t ? manual.drawAt + 0.1 : TL.draw0;
  S.reveal = clamp01((t - d0) / P.replayT);
  // the results: the title with "Welcome back", then each part with its word
  S.head = clamp01((t - TL.head) / 0.9);
  S.rev = TL.words.map(w => clamp01((t - w) / P.revealT));
  S.play = -1;
  const bt = 60 / DATA.melody.bpm;
  const melAt = manual.melodyAt >= 0 ? null : TL.mel0;
  const tm = melAt !== null ? t - melAt : (performance.now() - manual.melodyClock) / 1000;
  DATA.melody.notes.forEach((n, i) => { const x = tm - n.beat * bt; if (x >= 0 && x < 0.7) S.play = i + x / 0.7 * 0.6; });
  // what is happening (the status line)
  const ph = [[0, 'Black (after the last charge)'], [TL.open0, 'The black opens: you are in the Hall'], [TL.hud0, 'The HUD assembles, big'],
    [TL.fill0, 'Your soul, charged, in its cradle'], [TL.dome0, 'The dome, with your drawing'], [TL.voB, '"Welcome back. This is what I could perceive of you…"'],
    [TL.words[0], '"…your breath…"'], [TL.words[1], '"…your heartbeat…"'], [TL.words[2], '"…your calm…"'], [TL.words[3], '"…your melody…"'],
    [TL.words[4], '"…and what you carry inside."'], [TL.voB + VO_DUR.vo34b + 0.4, 'The results (hover a part · click the melody · click the dome)']];
  for (const [a, l] of ph) if (t >= a) S.phase = l;
  return S;
}

// ---------------------------------------------------------------- draw
const VIEWS = {
  eye: () => ({ pos: eye(), look: V3.add(eye(), [0, -0.05, -1]), fov: null }),
  panel: () => { const H = hudPose(); return { pos: V3.add(H.pos, Q.rot(H.q, [0, 0, 1.05 * P.hudWidth / 2.2])), look: H.pos, fov: 50 }; },
  dome: () => { const H = hudPose(), d = cradlePose(H, -CRADLE_X), c = local(d, [0, 0, FACE_Z]); return { pos: V3.add(c, Q.rot(d.q, V3.scale([0.25, 0.12, 1], 0.62 * P.hudWidth / 2.2))), look: c, fov: 42 }; },
  soul: () => { const H = hudPose(), d = cradlePose(H, CRADLE_X), c = local(d, [0, 0, FACE_Z]); return { pos: V3.add(c, Q.rot(d.q, V3.scale([-0.25, 0.12, 1], 0.62 * P.hudWidth / 2.2))), look: c, fov: 42 }; },
  wide: () => { const E = eye(); return { pos: V3.add(E, [1.3, 0.9, 2.6]), look: V3.add(E, [0, -0.1, -P.hudDist]), fov: 62 }; },
};
const cam = { view: 'eye', yaw: 0, pitch: 0 };
function camera() {
  const v = VIEWS[cam.view]();
  const d0 = V3.norm(V3.sub(v.look, v.pos));
  const y0 = Math.atan2(d0[0], -d0[2]), p0 = Math.asin(d0[1]);
  const y = y0 + cam.yaw * Math.PI / 180, p = Math.max(-1.5, Math.min(1.5, p0 + cam.pitch * Math.PI / 180));
  const f = [Math.sin(y) * Math.cos(p), Math.sin(p), -Math.cos(y) * Math.cos(p)];
  const fov = (v.fov || P.fov) * Math.PI / 180, aspect = canvas.width / canvas.height;
  const vp = mul4(perspective(fov, aspect, 0.01, 80), lookDir(v.pos, f));
  const right = V3.norm(V3.cross(f, [0, 1, 0])), up = V3.cross(right, f);
  return { pos: v.pos, f, fov, vp, right, up };
}
function setView(k) { cam.view = k; cam.yaw = 0; cam.pitch = 0; document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b.dataset.v === k)); }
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
const quatDeg = (axis, deg) => Q.axis(axis, deg * Math.PI / 180);
function put(o, name, vals, idx = 0) { o.data.set(vals, layout.off[name] + idx * 4); }
function putR(name, vals) { RU.data.set(vals, RU.lay.off[name]); }
function fillHud(o, c, S) {
  const t = S.t;
  put(o, 'viewProj', c.vp); put(o, 'cam', [...c.pos, t]);
  ['cCara', 'cMarco', 'cMembrana', 'cCanto', 'cEspalda'].forEach((k, i) => put(o, 'col', [...HP[k], 1], i));
  put(o, 'col', [...HP.cLamina, HP.laminaA], 5); put(o, 'col', [...HP.cJunta, 1], 6); put(o, 'col', [...HP.shadeTint, 1], 7);
  put(o, 'col', [...HP.cAro, 1], 8); put(o, 'col', [...HP.cSeg, 1], 9); put(o, 'col', [...HP.cPiso, 1], 10);
  put(o, 'vol', [HP.aoStr, HP.aoPow, HP.hemiStr, HP.faceStr]); put(o, 'key', [HP.keyStr, 0, 0, 0]);
  put(o, 'jnt', [HP.jointW * 0.05, HP.jointStr, HP.glow, 0]);
  put(o, 'chg', S.chg.slice(0, 4)); put(o, 'chg2', [S.chg[4], HP.sat, HP.restStr, 0]);
  put(o, 'eegCol', [...HP.cEEG, 1]);
  put(o, 'seg', [HP.segColor, HP.segFoot, HP.segSink * 0.1, HP.inside ?? 1]);
  put(o, 'sph', [...S.soul.pos, S.soul.r], 0); put(o, 'sph', [...S.sister.pos, 0], 1);
  put(o, 'sq', S.soul.q, 0); put(o, 'sq', S.sister.q, 1);
  put(o, 'sShape', [CP.aAmp, CP.aFreq, ALMA.detail, ALMA.warp], 0); put(o, 'sShape', [CP.aAmp, CP.aFreq, ALMA.detail, ALMA.warp], 1);
  put(o, 'sTime', [S.soulTime, 1, Math.min(1.4, S.col.glow), 0], 0); put(o, 'sTime', [0, 1, 0, 0], 1);
  const V = S.voice;
  for (let i = 0; i < 8; i++) { const r = V.rips[i]; put(o, 'rip', r ? [r.age, r.str * CP.vReact, r.ox, r.oy] : [0, 0, 0, 0], i); }
  put(o, 'va', [CP.rippleAmp, CP.rippleSpeed, CP.rippleWidth, CP.rippleDecay]);
  put(o, 'va2', [CP.frontBulge, CP.shiver, 22, CP.bodySwell]);
  put(o, 'sVoice', [V.env, V.high, V.gate, CP.voiceTint]); put(o, 'sV2', [CP.voiceRim, V.all ? 1 : 0, V.untinted ?? CP.reactUntinted, V.glowAll ? 1 : 0]);
  const qi = q => [-q[0], -q[1], -q[2], q[3]];
  const toEye = V3.norm(V3.sub(eye(), S.soul.pos));
  put(o, 'sView', [...Q.rot(qi(S.soul.q), toEye), 0], 0); put(o, 'sUp', [...Q.rot(qi(S.soul.q), [0, 1, 0]), 0], 0);
  put(o, 'sView', [0, 0, 1, 0], 1); put(o, 'sUp', [0, 1, 0, 0], 1);
  put(o, 'camR', [...c.right, 0]); put(o, 'camU', [...c.up, 0]);
  for (let i = 0; i < 2; i++) { put(o, 'halo', [0, 0, 0, 0], i); put(o, 'halo2', [0, 0, 0, 0.1], i); put(o, 'haloC', [0, 0, 0, 0], i); }
  put(o, 'sCol', [S.col.from, S.col.to, S.col.fill, S.col.vivid], 0); put(o, 'sCol', [5, 5, 1, 0], 1);
  put(o, 'sFlood', [...M.hud.segDir[4], CP.floodSoft], 0); put(o, 'sFlood', [0, 1, 0, 0.5], 1);
  const W = [CP.wLight, CP.wMid, CP.wShadow, CP.wMid.map((v, i) => v + (CP.wShadow[i] - v) * 0.55), CP.wLight, CP.wLight.map((v, i) => v + (CP.wMid[i] - v) * 0.5), CP.wAmbBot];
  W.forEach((cc, i) => put(o, 'wPal', [...cc, 1], i));
  ALMA_WARM.forEach((cc, i) => put(o, 'fPal', [...cc, 1], i));
  for (let k = 0; k < 5; k++) { put(o, 'stP', [...CP[`s${k}P`], 1], k); put(o, 'stD', [...CP[`s${k}D`], 1], k); put(o, 'stDir', [...M.hud.segDir[k], 0], k); }
  put(o, 'sMix', [CP.restStr, CP.flood === 'all' ? 1 : 0, S.col.all, 0]);
  const az = ALMA.lightAz * Math.PI / 180, el_ = ALMA.lightEl * Math.PI / 180;
  put(o, 'aLight', [Math.sin(az) * Math.cos(el_), Math.sin(el_), Math.cos(az) * Math.cos(el_), ALMA.wrap]);
  put(o, 'aRamp', [ALMA.midPos, ALMA.termPos, ALMA.termWidth, ALMA.termStr]);
  put(o, 'aSurf', [ALMA.cavity, ALMA.rimPow, ALMA.rimStr, ALMA.ambAmt]);
  put(o, 'aMat', [ALMA.rough, ALMA.normalSoft, ALMA.shadowLift, ALMA.grain]); put(o, 'aMat2', [ALMA.grainScale, ALMA.velvet, ALMA.sheen, 0]);
  // the HUD itself
  put(o, 'model', trs(S.hud.pos, S.hud.q, S.hud.s));
  put(o, 'bend', [bendR(), HP.hFull * 0.1, HP.hEmpty * 0.1, 0]);
  const T = S.asmT;
  M.hud.groups.forEach((g, i) => {
    const e = TABLE_HUD[g.name];
    if (!e) { put(o, 'gq', [0, 0, 0, 1], i); put(o, 'go', [0, 0, 0, T > 0 ? 1 : 1e-4], i); put(o, 'gp', [...g.pivot, 0], i); return; }
    const p = clamp01((T - e.t[0]) / (e.t[1] - e.t[0])), k = 1 - back(p, 0.55);
    put(o, 'gq', quatDeg(e.axis, e.ang * (1 - back(p, 0.9))), i);
    put(o, 'go', [e.from[0] * k, e.from[1] * k, e.from[2] * k, Math.max(1e-4, back(p, 1.25))], i);
    put(o, 'gp', [...g.pivot, 0], i);
  });
  put(o, 'asmv', [smooth(TABLE_HUD._charge[0], TABLE_HUD._charge[1], T), 1, 0, 0]);
  const pp = clamp01((T - TABLE_HUD._sheet[0]) / (TABLE_HUD._sheet[1] - TABLE_HUD._sheet[0])), ez = x => 1 - Math.pow(1 - clamp01(x), 3);
  put(o, 'lam', [2.6 * back(clamp01(pp / 0.38), 0.8), 3.0 * ez((pp - 0.32) / 0.38), smooth(0.62, 1, pp), smooth(0, 0.25, pp)]);
  return pp;
}
// the results' texture: redrawn only when what it shows changes
function updatePanel(S, sheetOn) {
  const st = { layout: P.layout, head: S.head, rev: S.rev, hl: hover, play: S.play, guides: P.guides };
  const key = JSON.stringify([st.layout, +st.head.toFixed(3), st.rev.map(v => +v.toFixed(3)), st.hl, +st.play.toFixed(2), st.guides]);
  if (key !== PANEL_TEX.key) {
    PANEL_TEX.key = key;
    const L = PANEL_TEX.levels;
    PANEL.drawPanel(L[0], st);
    for (let m = 1; m < L.length; m++) { const g = L[m].getContext('2d'); g.clearRect(0, 0, L[m].width, L[m].height); g.imageSmoothingQuality = 'high'; g.drawImage(L[m - 1], 0, 0, L[m].width, L[m].height); }
    L.forEach((cv, m) => device.queue.copyExternalImageToTexture({ source: cv }, { texture: PANEL_TEX.tex, mipLevel: m, premultipliedAlpha: true }, [cv.width, cv.height]));
  }
  device.queue.writeBuffer(PANEL_TEX.ubuf, 0, new Float32Array([PANEL.WIN.x0, PANEL.WIN.y0, PANEL.WIN.x1, PANEL.WIN.y1, P.sheetA * sheetOn, sheetOn, 0, 0]));
}
let timeNow = 0, playing = false, speed = 1, muted = false;
let last = performance.now(), fpsN = 0, fpsT = 0, S = null, idleT = 0;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  fpsN++; fpsT += dt; if (fpsT > 0.5) { $('fps').textContent = Math.round(fpsN / fpsT) + ' fps'; fpsN = 0; fpsT = 0; }
  if (playing) { timeNow += dt * speed; if (timeNow >= TL.T) idleT += dt * speed; }
  render();
  requestAnimationFrame(frame);
}
function render() {
  if (!TL || !M.hud) return;
  resize();
  const tState = Math.min(timeNow, TL.T) + idleT;            // after the end it keeps living (the clock goes on)
  S = stateAt(tState);
  const c = camera();
  const o = OH;
  const sheetOn = fillHud(o, c, S);
  device.queue.writeBuffer(o.buf, 0, o.data);
  updatePanel(S, smooth(0.6, 1, sheetOn));
  // the dome and the drawing
  const dp = S.domePose, design = 'ABC'.indexOf(P.domeDesign);
  const Rd = CRADLE_R * P.domeSize * 0.01 * dp.s;                                    // the dome's radius (m)
  const base = local(dp, [0, 0, FACE_Z]);
  const ds = Math.max(1e-4, S.dome);
  putR('viewProj', c.vp);
  putR('domeM', trs(base, dp.q, Rd * ds));
  const D = M.draw, fitS = P.drawFit * Rd * ds / D.radius;
  const turn = Q.axis([0, 1, 0], (P.turn * S.t + 25) * Math.PI / 180);
  const dc = V3.add(base, Q.rot(dp.q, [0, P.drawUp * Rd, 0.12 * Rd * P.domeH]));
  putR('drawM', mul4(trs(dc, Q.mul(dp.q, turn), fitS), translate(V3.scale(D.center, -1))));
  putR('cam', [...c.pos, S.t]);
  putR('dome', [clamp01(S.dome), P.domeRim, P.domeBody, design]);
  putR('domeC', [...P.domeCol, P.domeHi * (1 + 1.2 * S.inside)]);
  putR('night', [...P.nightCol, P.nightA]);
  putR('draw', [S.reveal, P.strokeW * [1.4, 1, 2.6][design], P.drawBright * (1 + 0.35 * S.inside), clamp01(S.dome)]);
  putR('you', [0, 1.2, 0, P.youSize * Rd * ds]); putR('you2', [P.youDot ? 1 : 0, design, 0, 0]);
  putR('draw2', [P.threadW / 1000 * Rd / 0.237, P.threadGlow, P.tubeTint, P.tipGlow]);
  putR('fade', [S.fade, 0, 0, 0]);
  device.queue.writeBuffer(RU.buf, 0, RU.data);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: [0, 0, 0, 1] }],
    depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
  });
  // the Hall
  HALL.draw(pass, { vp: c.vp, eye: c.pos, right: c.right, up: c.up, w: canvas.width, h: canvas.height, focal: canvas.height / 2 / Math.tan(c.fov / 2) }, S.t, { base: P.showBase ? 1 : 0 });
  // the HUD and the soul
  const H = M.hud;
  pass.setBindGroup(0, o.bind);
  pass.setPipeline(pipes.body); pass.setVertexBuffer(0, H.vb); pass.setVertexBuffer(1, H.gb); pass.setIndexBuffer(H.opq.ib, 'uint32'); pass.drawIndexed(H.opq.count);
  pass.setPipeline(pipes.alma); pass.setVertexBuffer(0, M.sph.vb); pass.setIndexBuffer(M.sph.ib, 'uint32'); pass.drawIndexed(M.sph.count, 1);
  // the drawing inside the dome
  if (S.dome > 0.002) {
    pass.setBindGroup(0, RU.bind);
    if (design === 1) {
      pass.setPipeline(pipes.night); pass.setVertexBuffer(0, M.night.vb); pass.setIndexBuffer(M.night.ib, 'uint32'); pass.drawIndexed(M.night.count);
      pass.setPipeline(pipes.thread); pass.setVertexBuffer(0, D.strip); pass.setIndexBuffer(D.sIdx.ib, 'uint32'); pass.drawIndexed(D.sIdx.count);
    } else if (design === 2) {
      pass.setPipeline(pipes.tube); pass.setVertexBuffer(0, D.tube); pass.setIndexBuffer(D.tIdx.ib, 'uint32'); pass.drawIndexed(D.tIdx.count);
    } else {
      pass.setPipeline(pipes.ribbon); pass.setVertexBuffer(0, D.strip); pass.setIndexBuffer(D.sIdx.ib, 'uint32'); pass.drawIndexed(D.sIdx.count);
    }
    if (P.youDot) { pass.setPipeline(design === 1 ? pipes.youA : pipes.you); pass.draw(6); }
  }
  // the results on the window (over the sheet), then the dome's glass, then the black
  pass.setBindGroup(0, o.bind); pass.setBindGroup(1, PANEL_TEX.bind);
  pass.setPipeline(pipes.panel); pass.setVertexBuffer(0, H.vb); pass.setVertexBuffer(1, H.gb); pass.setIndexBuffer(H.sheet.ib, 'uint32'); pass.drawIndexed(H.sheet.count);
  pass.setBindGroup(0, RU.bind);
  if (S.dome > 0.002) { pass.setPipeline(pipes.dome); pass.setVertexBuffer(0, M.cap.vb); pass.setIndexBuffer(M.cap.ib, 'uint32'); pass.drawIndexed(M.cap.count); }
  if (S.fade > 0.001) { pass.setPipeline(pipes.black); pass.draw(3); }
  pass.end();
  device.queue.submit([enc.finish()]);
  paintUI();
}

// ---------------------------------------------------------------- the mouse on the HUD's window (hover a part, click the melody / the dome)
function rayAt(ev) {
  const c = camera(), r = canvas.getBoundingClientRect();
  const x = ((ev.clientX - r.left) / r.width) * 2 - 1, y = 1 - ((ev.clientY - r.top) / r.height) * 2;
  const th = Math.tan(c.fov / 2), asp = canvas.width / canvas.height;
  return { o: c.pos, d: V3.norm(V3.add(c.f, V3.add(V3.scale(c.right, x * th * asp), V3.scale(c.up, y * th)))) };
}
function hudHit(ray) {
  // into the HUD's own space (cm), then onto its (bent) window surface z = −0,171
  const H = hudPose(), qi = [-H.q[0], -H.q[1], -H.q[2], H.q[3]], k = 100 / H.s;
  const o = V3.scale(Q.rot(qi, V3.sub(ray.o, H.pos)), k), d = Q.rot(qi, ray.d), z0 = -0.171, R = bendR();
  let p;
  if (R < 1) { if (Math.abs(d[2]) < 1e-6) return null; const s = (z0 - o[2]) / d[2]; if (s < 0) return null; p = V3.add(o, V3.scale(d, s)); return { x: p[0], y: p[1] }; }
  // the surface is a cylinder of radius R − z0 around the vertical axis through (0, ·, R)
  const rr = R - z0, ox = o[0], oz = o[2] - R, a = d[0] * d[0] + d[2] * d[2], b = 2 * (ox * d[0] + oz * d[2]), cc = ox * ox + oz * oz - rr * rr;
  const disc = b * b - 4 * a * cc; if (disc < 0 || a < 1e-9) return null;
  const s = (-b - Math.sqrt(disc)) / (2 * a), s2 = (-b + Math.sqrt(disc)) / (2 * a);
  const pick = [s, s2].filter(v => v > 0).map(v => V3.add(o, V3.scale(d, v))).find(q => q[2] - R < 0);
  if (!pick) return null;
  return { x: Math.atan2(pick[0], R - pick[2]) * R, y: pick[1] };
}
function onHover(ev) {
  const h = hudHit(rayAt(ev));
  let k = -1;
  if (h && Math.abs(h.x) < 6.2 && Math.abs(h.y) < 2.7) k = PANEL.stageAt(P.layout, h.x, h.y);
  if (S && Math.min(...S.rev) < 1) k = -1;
  hover = k;
  canvas.style.cursor = h && (k === 3 || (Math.abs(h.x + CRADLE_X) < 3 && Math.abs(h.y) < 3)) ? 'pointer' : 'grab';
}
function onClick(ev) {
  const h = hudHit(rayAt(ev)); if (!h) return;
  if (Math.abs(h.x + CRADLE_X) < 3.2 && Math.abs(h.y) < 3.2) { manual.drawAt = Math.min(timeNow, TL.T) + idleT; toast('The drawing draws itself again'); return; }
  if (Math.abs(h.x) < 6.2 && Math.abs(h.y) < 2.7 && PANEL.stageAt(P.layout, h.x, h.y) === 3) { playMelodyNow(); toast('The melody you left'); }
}

// ---------------------------------------------------------------- UI
function paintTicks() {
  const box = $('ticks'); if (!box || !TL) return; box.innerHTML = '';
  TL.words.forEach((w, k) => {
    const cc = CP[`s${k}P`].map((v, i) => v + (CP[`s${k}D`][i] - v) * 0.5);
    const seg = el('i'); seg.style.left = (100 * w / TL.T) + '%'; seg.style.width = (100 * P.revealT / TL.T) + '%';
    seg.style.background = `rgb(${cc.map(x => Math.round(255 * Math.pow(Math.min(1, x), 1 / 2.2))).join(',')})`; box.appendChild(seg);
    const lab = el('b', null, String(k + 1)); lab.style.left = (100 * w / TL.T) + '%'; box.appendChild(lab);
  });
}
let lastUI = 0;
function paintUI() {
  const now = performance.now(); if (now - lastUI < 50) return; lastUI = now;
  const sc = $('scrub'); if (document.activeElement !== sc) sc.value = Math.min(timeNow, TL.T).toFixed(2);
  $('tnow').textContent = `${Math.min(timeNow, TL.T).toFixed(1)} / ${TL.T.toFixed(0)} s`;
  $('status').textContent = S.phase + (hover >= 0 ? `  ·  ${STAGES[hover]}` : '');
  document.querySelectorAll('#layouts button').forEach(b => b.classList.toggle('on', b.dataset.l === P.layout));
  document.querySelectorAll('#domes button').forEach(b => b.classList.toggle('on', b.dataset.d === P.domeDesign));
}
function setPlaying(on) { playing = on; $('play').textContent = on ? 'Pause' : 'Play'; if (on) { AU.ctx?.resume(); scheduleSounds(timeNow); } else stopSounds(); }
function seek(t) { timeNow = Math.max(0, Math.min(TL.T, t)); idleT = 0; manual.melodyAt = -1; manual.drawAt = -1; if (playing) scheduleSounds(timeNow); }
const TIME_KEYS = ['openAt', 'openT', 'hudAt', 'hudAsmT', 'domeAfter', 'voAAt', 'voBGap', 'syncWords', 'revealT', 'replayT', 'volVoice', 'volFx', 'volHang'];
function setParam(k, v) {
  P[k] = v; save();
  if (TIME_KEYS.includes(k)) { buildTimeline(); if (playing) scheduleSounds(timeNow); }
  if (k === 'domeH') rebuildDome();
  PANEL_TEX.key = '';
}
function buildPanel() {
  buildGroups($('groups'), GROUPS, k => P[k], setParam);
  const sel = $('presetSel'); sel.innerHTML = '';
  for (const n of Object.keys(store.presets)) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function load(obj) { Object.assign(P, defaults(), obj); save(); buildPanel(); buildTimeline(); rebuildDome(); PANEL_TEX.key = ''; }
function bindUI() {
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  document.querySelectorAll('#layouts button').forEach(b => b.addEventListener('click', () => { setParam('layout', b.dataset.l); buildPanel(); }));
  document.querySelectorAll('#domes button').forEach(b => b.addEventListener('click', () => { setParam('domeDesign', b.dataset.d); buildPanel(); }));
  $('play').addEventListener('click', () => setPlaying(!playing));
  $('restart').addEventListener('click', () => { seek(0); setPlaying(true); });
  $('toEnd').addEventListener('click', () => { seek(TL.T); setPlaying(true); });
  $('scrub').addEventListener('input', e => seek(+e.target.value));
  $('speed').addEventListener('change', e => { speed = +e.target.value; if (playing) scheduleSounds(timeNow); });
  $('mute').addEventListener('change', e => { muted = e.target.checked; if (playing) scheduleSounds(timeNow); });
  $('melody').addEventListener('click', () => playMelodyNow());
  $('redraw').addEventListener('click', () => { manual.drawAt = Math.min(timeNow, TL.T) + idleT; if (!playing) setPlaying(true); });
  $('presetSave').addEventListener('click', () => { const n = prompt('Preset name'); if (!n) return; store.presets[n] = JSON.parse(JSON.stringify(P)); save(); buildPanel(); $('presetSel').value = n; toast('Saved: ' + n); });
  $('presetLoad').addEventListener('click', () => { const n = $('presetSel').value; if (n && store.presets[n]) { load(store.presets[n]); toast('Loaded: ' + n); } });
  $('presetDel').addEventListener('click', () => { const n = $('presetSel').value; if (n && confirm('Delete ' + n + '?')) { delete store.presets[n]; save(); buildPanel(); } });
  $('resetAll').addEventListener('click', () => { if (confirm('Back to the defaults?')) load({}); });
  $('exportAll').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ nombre: 'ResultsLab', guardado: new Date().toISOString(), P }, null, 1)], { type: 'application/json' });
    const a = el('a'); a.href = URL.createObjectURL(blob); a.download = 'results-lab.json'; a.click();
  });
  window.addEventListener('keydown', e => {
    if (e.target.tagName === 'INPUT' && e.target.type !== 'range') return;
    if (e.code === 'Space') { e.preventDefault(); setPlaying(!playing); }
    if (e.key === 'r' || e.key === 'R') { seek(0); setPlaying(true); }
    if (e.key === 'e' || e.key === 'E') { seek(TL.T); setPlaying(true); }
  });
  let drag = null;
  canvas.addEventListener('pointerdown', ev => { canvas.setPointerCapture(ev.pointerId); drag = { x: ev.clientX, y: ev.clientY, moved: 0 }; });
  canvas.addEventListener('pointermove', ev => {
    if (!drag) { onHover(ev); return; }
    const dx = ev.clientX - drag.x, dy = ev.clientY - drag.y; drag.moved += Math.abs(dx) + Math.abs(dy);
    cam.yaw += dx * 0.15; cam.pitch = Math.max(-80, Math.min(80, cam.pitch - dy * 0.15));
    drag.x = ev.clientX; drag.y = ev.clientY;
  });
  const up = ev => { if (drag && drag.moved < 4) onClick(ev); drag = null; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', () => { drag = null; });
}

window.__results = { get device() { return device; }, P, CP, store, get TL() { return TL; }, get S() { return S; }, seek, setView, setPlaying, cam, stateAt, render, setParam, PANEL_TEX, get timeNow() { return timeNow; } };
(async () => {
  try {
    await initGPU();
    try { const pr = await (await fetch('../hud-lab/presets/Beltran_2026-11-23.json')).json(); HP = { ...hudDefaults(), ...pr.P }; } catch (e) { console.warn('hud preset', e); }
    await loadHud();
    try { await Promise.all([document.fonts.load('40px Microgramma'), document.fonts.load('300 30px "Segoe UI"')]); } catch (e) { }
    $('fontInfo').textContent = document.fonts.check('40px Microgramma') ? '' : 'Microgramma is not installed here: another letter is used';
    buildPanel(); bindUI(); setView('eye');
    buildTimeline();
    loadSounds();
    requestAnimationFrame(frame);
  } catch (e) { fail(String(e && e.message || e)); console.error(e); }
})();
