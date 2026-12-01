// main.js — Proto Lab: five protoamoebas, Alma's daughters. Choose one (hover, click), the others leave,
// she travels, and she can charge. WebGPU renderer + state machine + buoyancy + UI.
import { DAUGHTERS, ALMA, DAUGHTER_GROUPS, FAMILY_GROUPS, BEHAVIOR_GROUPS, SCENE_GROUPS, SOUND_SLOTS,
  daughterDefaults, familyDefaults, behaviorDefaults, sceneDefaults, soundDefaults } from './schema.js';
import { uniformLayout, shaderCode } from './shaders.js';
import { AudioEngine } from '../alma-lab/audio.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';

const STORE = 'protoLab.v2';   // v2: matte defaults (v1 presets are carried over)
const SEAT = [0, 1.2, 0];
const LOOK = [0, 1.32, -1.8];
const HOMES = [[-0.92, 1.28, -1.62], [-0.46, 1.3, -1.74], [0, 1.31, -1.78], [0.46, 1.3, -1.74], [0.92, 1.28, -1.62]];
const ALMA_HOME = [0, 2.5, -4.2];
const DEST = { center: { pos: [0, 1.2, -1.45], scale: 1.6 }, chest: { pos: [0, 0.93, -0.55], scale: 0.45 } };
const $ = id => document.getElementById(id);

// ---------------------------------------------------------------- state
const fresh = () => ({ D: DAUGHTERS.map((_, i) => daughterDefaults(i)), F: familyDefaults(), B: behaviorDefaults(), S: sceneDefaults(),
  snd: soundDefaults(), edit: 2, vo: 'V6_05', presets: {} });
let state = fresh();
function merge(s) {
  const f = fresh();
  return { ...f, ...s, D: f.D.map((d, i) => ({ ...d, ...(s.D?.[i] || {}) })), F: { ...f.F, ...(s.F || {}) }, B: { ...f.B, ...(s.B || {}) },
    S: { ...f.S, ...(s.S || {}) }, snd: { ...f.snd, ...(s.snd || {}) }, presets: s.presets || {} };
}
try {
  const s = JSON.parse(localStorage.getItem(STORE) || 'null');
  if (s) state = merge(s);
  else { const old = JSON.parse(localStorage.getItem('protoLab.v1') || 'null'); if (old && old.presets) state.presets = old.presets; }
} catch (e) { /* fresh */ }
let saveH = 0;
const save = () => { clearTimeout(saveH); saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { } }, 300); };

// ---------------------------------------------------------------- math
const V3 = {
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  scale: (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: a => Math.hypot(a[0], a[1], a[2]), norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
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
function lookAt(eye, target, up) {
  const f = V3.norm(V3.sub(target, eye)), r = V3.norm(V3.cross(f, up)), u = V3.cross(r, f), m = new Float32Array(16);
  m[0] = r[0]; m[4] = r[1]; m[8] = r[2]; m[12] = -V3.dot(r, eye);
  m[1] = u[0]; m[5] = u[1]; m[9] = u[2]; m[13] = -V3.dot(u, eye);
  m[2] = -f[0]; m[6] = -f[1]; m[10] = -f[2]; m[14] = V3.dot(f, eye); m[15] = 1;
  return { m, r, u };
}
function axisAngle(ax, a) {
  const [x, y, z] = V3.norm(ax), c = Math.cos(a), s = Math.sin(a), t = 1 - c;
  return new Float32Array([t * x * x + c, t * x * y + s * z, t * x * z - s * y, 0, t * x * y - s * z, t * y * y + c, t * y * z + s * x, 0,
    t * x * z + s * y, t * y * z - s * x, t * z * z + c, 0, 0, 0, 0, 1]);
}
const tmul3 = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[4] * v[0] + m[5] * v[1] + m[6] * v[2], m[8] * v[0] + m[9] * v[1] + m[10] * v[2]];
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const easeInOutCubic = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const easeInCubic = x => x * x * x;
const easeOutCubic = x => 1 - Math.pow(1 - x, 3);
const easeInBack = x => { const c1 = 1.6, c3 = c1 + 1; return c3 * x * x * x - c1 * x * x; };
const spring = (x, z, w) => { if (x <= 0) return 0; const wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + (z * w / wd) * Math.sin(wd * x)); };
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

function icosphere(level) {
  const t = (1 + Math.sqrt(5)) / 2;
  const v = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(V3.norm);
  let f = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let l = 0; l < level; l++) {
    const cache = new Map();
    const mid = (a, b) => { const k = a < b ? a * 1e6 + b : b * 1e6 + a; let i = cache.get(k); if (i !== undefined) return i; v.push(V3.norm(V3.scale(V3.add(v[a], v[b]), 0.5))); i = v.length - 1; cache.set(k, i); return i; };
    const nf = [];
    for (const [a, b, c] of f) { const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); }
    f = nf;
  }
  const [a, b, c] = f[0];
  if (V3.dot(V3.cross(V3.sub(v[b], v[a]), V3.sub(v[c], v[a])), v[a]) < 0) f = f.map(([x, y, z]) => [x, z, y]);
  return { pos: Float32Array.from(v.flat()), idx: Uint32Array.from(f.flat()) };
}

// ---------------------------------------------------------------- WebGPU
const canvas = $('c');
let device, ctx, format, pipes, mesh, layout, msaaTex, depthTex;
const SAMPLES = 4;
const insts = [];
function fail(msg) { const e = $('err'); e.style.display = 'block'; e.textContent = msg; }
async function initGPU() {
  if (!navigator.gpu) throw new Error('This browser has no WebGPU. Use a recent Chrome or Edge.');
  const adapter = await navigator.gpu.requestAdapter();
  if (!adapter) throw new Error('No WebGPU adapter.');
  device = await adapter.requestDevice();
  ctx = canvas.getContext('webgpu');
  format = navigator.gpu.getPreferredCanvasFormat();
  ctx.configure({ device, format, alphaMode: 'opaque' });
  layout = uniformLayout();
  const code = shaderCode(layout.wgsl);
  const module = device.createShaderModule({ code });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('WGSL:\n' + errs.map(m => `line ${m.lineNum}:${m.linePos} ${m.message}\n  ${code.split('\n')[m.lineNum - 1]}`).join('\n'));
  const bgl = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
  const blend = { color: { srcFactor: 'src-alpha', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  const mk = (vs, fs, o) => device.createRenderPipeline({
    layout: pl, multisample: { count: SAMPLES, alphaToCoverageEnabled: !!o.a2c },
    vertex: { module, entryPoint: vs, buffers: o.vb ? [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }] : [] },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend ? blend : undefined }] },
    primitive: { topology: 'triangle-list', cullMode: o.cull || 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !!o.dw, depthCompare: o.dc || 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', { dc: 'always' }),
    body: mk('vs_body', 'fs_body', { vb: true, dw: true, cull: 'back' }),
    mote: mk('vs_mote', 'fs_mote', { blend: true }),
    bead: mk('vs_mote', 'fs_bead', { dw: true, a2c: true }),
  };
  const m = icosphere(5);
  const vb = device.createBuffer({ size: m.pos.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, m.pos);
  const ib = device.createBuffer({ size: m.idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, m.idx);
  mesh = { vb, ib, count: m.idx.length };
  for (let i = 0; i < 6; i++) {
    const data = new Float32Array(layout.floats);
    const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    insts.push({ data, buf, bind: device.createBindGroup({ layout: bgl, entries: [{ binding: 0, resource: { buffer: buf } }] }) });
  }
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

// ---------------------------------------------------------------- the beings
const audio = new AudioEngine();
const mkBeing = i => ({
  i, alma: i === 5, home: (i === 5 ? ALMA_HOME : HOMES[i]).slice(), pos: (i === 5 ? ALMA_HOME : HOMES[i]).slice(), vel: [0, 0, 0],
  present: false, scale: 0, presence: 0, task: null, travel: null, base: null, pscale: 1,
  hw: 0, shapeT: i * 3.1, ptT: i * 1.7, lobeA: i, pulsePh: 0, ch: { phase: 'idle', t: 0, f: 0 }, level: 0,
  ripples: [], k: 0, kv: 0, sdir: [0, 1, 0], lagA: 0, lagV: 0, ldir: [0, 0, -1],
  excite: 0, lift: 0, moteMode: 0, moteProg: 0, moteAmt: 0, selMul: 1, offY: 0,
});
const B5 = [0, 1, 2, 3, 4, 5].map(mkBeing);
let phase = 'choose', chosen = -1, hovered = -1, hold = false, time = 0;
const rate = i => Math.pow(2, ((i === 5 ? 0 : state.D[i].pitch) || 0) / 12);
const playSlot = (key, i, delay = 0) => { const s = state.snd[key]; if (s && s.id) audio.playSFX(s.id, s.vol, delay + (s.delay || 0), i >= 0 ? rate(i) : 1); };
const addRipples = (b, n, str) => {
  for (let k = 0; k < n; k++) {
    const a = Math.random() * Math.PI * 2, r = 0.1 + Math.random() * 0.45;
    b.ripples.unshift({ age: -k * 0.12, str, ox: Math.cos(a) * r, oy: Math.sin(a) * r });
  }
  b.ripples.length = Math.min(b.ripples.length, 8);
};

function appearAll() {
  audio.ensure();
  phase = 'choose'; chosen = -1; hovered = -1; hold = false; syncDock();
  const B = state.B;
  for (let i = 0; i < 5; i++) {
    const b = B5[i];
    b.travel = null; b.base = null; b.pscale = 1; b.ch = { phase: 'idle', t: 0, f: 0 };
    if (!b.present) { b.pos = b.home.slice(); b.vel = [0, 0, 0]; }
    b.present = true;
    b.task = { type: 'in', style: B.inStyle, t: -i * B.inStagger, dur: B.inDur };
    playSlot('appear', i, i * B.inStagger);
  }
}
function select(i) {
  if (phase !== 'choose' || !B5[i].present) return;
  audio.ensure();
  phase = 'chosen'; chosen = i; hovered = -1; syncDock();
  const B = state.B, b = B5[i];
  b.task = { type: 'sel', t: 0, dur: 1.2 };
  addRipples(b, 3, 1);
  playSlot('select', i);
  const others = [0, 1, 2, 3, 4].filter(j => j !== i && B5[j].present).sort((a, c) => Math.abs(a - i) - Math.abs(c - i));
  others.forEach((j, rank) => {
    B5[j].task = { type: 'out', style: B.outStyle, t: -(0.25 + rank * B.outStagger), dur: B.outDur };
    playSlot('dismiss', j, 0.25 + rank * B.outStagger);
  });
  if (B.dest !== 'stay') {
    const d = DEST[B.dest];
    b.travel = { from: b.home.slice(), to: d.pos, t: -B.selDelay, dur: B.moveDur, s0: 1, s1: d.scale };
    playSlot('move', i, B.selDelay);
  }
}
function charge() {
  if (phase !== 'chosen' || chosen < 0) return;
  const b = B5[chosen];
  if (b.ch.phase !== 'idle') { if (hold && b.ch.phase === 'fill') { hold = false; syncDock(); } return; }
  audio.ensure();
  b.ch = { phase: 'pre', t: 0, f: 0 };
  playSlot('chargeRise', chosen);
}

// ---------------------------------------------------------------- simulation
function stepBeing(b, dt) {
  const B = state.B, F = state.F, P = b.alma ? ALMA : state.D[b.i];
  // hover weight (eased in / out)
  const ht = !b.alma && phase === 'choose' && hovered === b.i ? 1 : 0;
  b.hw += (ht - b.hw) * (1 - Math.exp(-dt / (ht > b.hw ? B.hoverIn : B.hoverOut) * 3));
  // animation task
  b.excite = 0; b.lift = 0; b.moteMode = 0; b.moteProg = 0; b.moteAmt = 0; b.selMul = 1; b.offY = 0;
  let scale = b.present ? 1 : 0, presence = scale;
  const T = b.task;
  if (T) {
    T.t += dt;
    const x = clamp01(T.t / T.dur);
    if (T.type === 'in') {
      presence = T.t < 0 ? 0 : smooth(0, 0.5, x);
      if (T.t < 0) scale = 0;
      else if (T.style === 'rise') { scale = smooth(0, 0.5, x) * (1 + 0.08 * Math.sin(x * Math.PI)); b.offY = -0.4 * Math.pow(1 - easeOutCubic(x), 1); b.excite = 0.8 * (1 - x); }
      else if (T.style === 'gather') { b.moteMode = 1; b.moteProg = smooth(0, 0.85, x); b.moteAmt = 1 - smooth(0.7, 1, x); scale = Math.max(0, spring(clamp01((x - 0.42) / 0.58), 0.45, 9)); b.excite = 1.2 * (1 - x); presence = smooth(0.2, 0.9, x); }
      else { scale = Math.max(0, spring(x, 0.36, 10.5)); b.excite = 2.0 * Math.pow(1 - x, 2); b.lift = 0.5 * Math.pow(1 - x, 3); }
      if (x >= 1) b.task = null;
    } else if (T.type === 'out') {
      if (T.t < 0) { /* waits its turn */ }
      else {
        presence = 1 - smooth(0.3, 1, x);
        if (T.style === 'drift') { b.offY = 0.38 * easeInCubic(x); scale = 1 - smooth(0.2, 1, x); b.lift = 0.4 * x; }
        else if (T.style === 'pop') { scale = x < 0.25 ? 1 + 0.15 * Math.sin(x / 0.25 * Math.PI * 0.5) : Math.max(0, 1.15 * (1 - easeInBack((x - 0.25) / 0.75))); b.excite = 1.5 * x; }
        else if (T.style === 'scatter') { scale = 1 - smooth(0, 0.7, x); b.moteMode = 2; b.moteProg = smooth(0.05, 1, x); b.moteAmt = 1; b.excite = x; }
        else { b.offY = -0.3 * easeInCubic(x); scale = 1 - smooth(0.1, 1, x); b.moteMode = 2; b.moteProg = x; b.moteAmt = 0.7; b.excite = 0.5 * x; }
      }
      if (x >= 1) { b.present = false; scale = 0; presence = 0; b.task = null; }
    } else if (T.type === 'sel') {
      b.selMul = 1 + B.selPulse * Math.exp(-3.5 * x) * Math.sin(x * Math.PI * 3.2);
      b.lift = B.selFlash * Math.pow(1 - x, 2); b.excite = 0.9 * (1 - x);
      if (x >= 1) b.task = null;
    }
  }
  b.scale = scale; b.presence = presence;
  // charge
  const ch = b.ch;
  if (ch.phase !== 'idle') {
    ch.t += dt;
    if (ch.phase === 'pre' && ch.t > 0.35) { ch.phase = 'fill'; ch.t = 0; }
    else if (ch.phase === 'fill') {
      ch.f = Math.max(ch.f, easeInOutCubic(clamp01(ch.t / B.chDur)));
      if (ch.t >= B.chDur && !hold) { ch.phase = 'release'; ch.t = 0; addRipples(b, 4, 1); playSlot('chargePeak', b.i); b.level = Math.min(5, b.level + 1); syncDock(); }
    } else if (ch.phase === 'release') {
      ch.f = 1 - smooth(0, 0.6, ch.t);
      b.lift = Math.max(b.lift, B.chPeakFlash * Math.exp(-ch.t * 3));
      b.moteMode = 2; b.moteProg = clamp01(ch.t / 1.1); b.moteAmt = 0.8;
      if (ch.t > 1.1) { ch.phase = 'idle'; ch.f = 0; }
    }
  }
  // where she wants to be: home, her travel, or her destination
  let target = b.alma ? b.home.slice() : b.home.slice();
  if (b.travel) {
    const tv = b.travel; tv.t += dt;
    const x = easeInOutCubic(clamp01(tv.t / tv.dur));
    target = V3.lerp(tv.from, tv.to, x);
    b.pscale = tv.s0 + (tv.s1 - tv.s0) * x;
  }
  // buoyancy: her bob + hover lift, followed by a damped spring (water)
  const per = Math.max(0.5, P.floatPeriod), amp = P.floatAmp / 100, ph = (P.seed || 0) * 1.7 + b.i;
  const w = 2 * Math.PI / per;
  target = [target[0] + amp * 0.35 * Math.sin(time * w * 0.53 + ph),
    target[1] + amp * Math.sin(time * w + ph) + amp * 0.3 * Math.sin(time * w * 1.7 + ph * 2) + (B.hoverLift / 100) * b.hw + b.offY,
    target[2] + amp * 0.25 * Math.sin(time * w * 0.71 + ph * 3)];
  const om = 2 * Math.PI * (b.alma ? 0.6 : B.buoyFreq), z = b.alma ? 0.5 : B.buoyDamp;
  const sub = 2, h = dt / sub;
  for (let s = 0; s < sub; s++) for (let k = 0; k < 3; k++) {
    b.vel[k] += (om * om * (target[k] - b.pos[k]) - 2 * z * om * b.vel[k]) * h;
    b.pos[k] += b.vel[k] * h;
  }
  // squash / stretch and teardrop from her speed
  const sp = V3.len(b.vel);
  if (sp > 0.03) { b.sdir = V3.scale(b.vel, 1 / sp); b.ldir = b.sdir.slice(); }
  const sw = 2 * Math.PI * 3.0, sz = 0.35;
  b.kv += (sw * sw * (Math.min(B.stretchMax, sp * B.stretchGain) - b.k) - 2 * sz * sw * b.kv) * dt; b.k += b.kv * dt;
  b.lagV += (sw * sw * 0.5 * (Math.min(0.5, sp * B.lagAmt) - b.lagA) - 2 * sz * sw * 0.7 * b.lagV) * dt; b.lagA += b.lagV * dt;
  // clocks (speed changes never jump)
  const f = ch.f;
  const env = b.alma ? audio.f.env * 2.07 : 0;
  b.shapeT += dt * P.shapeSpeed * (1 + (B.hoverSpeed - 1) * b.hw) * (1 + (B.chSpeed - 1) * f) * (1 + 1.4 * env);
  b.lobeA += dt * (P.lobeSpin || 0) * (1 + 2 * f + b.hw);
  b.pulsePh += dt * 2 * Math.PI * (B.chHz0 + (B.chHz1 - B.chHz0) * f);
  b.ptT += dt * (b.alma ? 0.08 : state.F.ptSpeed) * (1 + 2.5 * f + b.hw);
  for (const r of b.ripples) r.age += dt;
  while (b.ripples.length && b.ripples[b.ripples.length - 1].age > 5) b.ripples.pop();
}

// ---------------------------------------------------------------- uniforms
function put(d, n, v) { d.set(v, layout.off[n]); }
function put4(d, n, a = 0, b = 0, c = 0, e = 0) { const o = layout.off[n]; d[o] = a; d[o + 1] = b; d[o + 2] = c; d[o + 3] = e; }
const col = (d, n, c) => put4(d, n, c[0], c[1], c[2], 1);
function camera(aspect) {
  const dir = V3.norm(V3.sub(LOOK, SEAT));
  let yaw = Math.atan2(dir[0], -dir[2]) + cam.yaw, pitch = Math.max(-1.3, Math.min(1.3, Math.asin(dir[1]) + cam.pitch));
  const target = V3.add(SEAT, [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)]);
  const v = lookAt(SEAT, target, [0, 1, 0]);
  const fov = state.S.fov * Math.PI / 180;
  return { eye: SEAT, vp: mul4(perspective(fov, aspect, 0.03, 60), v.m), r: v.r, u: v.u, fov };
}
const cam = { yaw: 0, pitch: 0 };
function fill(I, b, C, aspect, dimOthers) {
  const d = I.data, F = state.F, B = state.B, S = state.S, P = b.alma ? ALMA : state.D[b.i];
  put(d, 'viewProj', C.vp);
  put4(d, 'cam', ...C.eye, time); put4(d, 'camR', ...C.r); put4(d, 'camU', ...C.u);
  const rv = [P.sway * 0.0175 * Math.sin(time * 0.29 + b.i), P.sway * 0.0175 * 1.3 * Math.sin(time * 0.21 + b.i * 2.1), P.sway * 0.0175 * Math.sin(time * 0.37 + b.i * 3.3)];
  // lean into motion
  const lean = V3.cross([0, 1, 0], b.vel); const ll = V3.len(lean);
  let model = V3.len(rv) > 1e-6 ? axisAngle(rv, V3.len(rv)) : axisAngle([0, 1, 0], 0);
  if (ll > 1e-5) model = mul4(axisAngle(lean, -Math.min(0.5, ll * B.lean)), model);
  put(d, 'model', model);
  const R = (b.alma ? ALMA.size : F.size) / 2;
  const levelGrow = 1 + 0.03 * b.level;
  const s = b.scale * b.pscale * b.selMul * (1 + (B.hoverScale - 1) * b.hw) * levelGrow;
  put4(d, 'obj', ...b.pos, R * s);
  put4(d, 'obj2', R * b.pscale * levelGrow, b.presence, b.alma ? 1 : 0, 0);
  put4(d, 'head', ...SEAT, b.shapeT);
  put4(d, 'vdir', ...tmul3(model, V3.norm(V3.sub(C.eye, b.pos))), 0);
  put4(d, 'vup', ...tmul3(model, [0, 1, 0]), 0);
  put4(d, 'stretch', ...tmul3(model, b.sdir), b.k);
  put4(d, 'lag', ...tmul3(model, b.ldir), Math.max(0, b.lagA));
  put4(d, 'anim', 0, b.excite + B.hoverExcite * b.hw, 0, b.lift);
  put4(d, 'anim2', 0, b.moteMode, b.moteProg, b.moteAmt);
  put4(d, 'shape', P.shapeAmp, P.shapeFreq, 0, P.detail);
  put4(d, 'shape2', P.warp, P.seed, 0, 0);
  put4(d, 'form', P.lobes || 0, P.lobeAmt || 0, P.twist || 0, P.elong || 1);
  put4(d, 'form2', b.lobeA, 0, 0, 0);
  const f = b.ch.f;
  put4(d, 'ch', f, B.chPulse, b.pulsePh, b.ch.phase === 'pre' ? B.chTremble : B.chTremble * 0.3 * f);
  put4(d, 'ch2', B.chAmp, B.chColor, b.level / 5, b.hw);
  const ro = layout.off.rip;
  for (let k = 0; k < 8; k++) { const r = b.ripples[k]; const on = r && r.age > 0; d[ro + k * 4] = on ? r.age : 0; d[ro + k * 4 + 1] = on ? r.str : 0; d[ro + k * 4 + 2] = r ? r.ox : 0; d[ro + k * 4 + 3] = r ? r.oy : 0; }
  if (b.alma) {
    const af = audio.f, react = 2.07;
    put4(d, 'audio', Math.min(1.6, af.env * react), 0, 0, Math.min(1.5, af.high * react));
    put4(d, 'va', 0.055, 1.5, 0.26, 1);
    put4(d, 'va2', 0.07, 0.01, 22, 0.02);
    put4(d, 'misc', 0.07, 0.8, 1, 0);
  } else {
    put4(d, 'audio', 0, 0, 0, 0);
    put4(d, 'va', b.ch.phase === 'release' ? B.chPeakRipple : B.selRipple, 1.4, 0.3, 1.2);
    put4(d, 'va2', 0, 0, 0, 0);
    put4(d, 'misc', 0, 0, 1 + B.hoverSat * b.hw + B.levelBoost * b.level, dimOthers);
  }
  const az = F.lightAz * Math.PI / 180, el_ = F.lightEl * Math.PI / 180;
  put4(d, 'lightDir', Math.sin(az) * Math.cos(el_), Math.sin(el_), Math.cos(az) * Math.cos(el_), F.wrap);
  put4(d, 'ramp', F.midPos, F.termPos, F.termWidth, F.termStr);
  put4(d, 'surf', F.cavity, F.rimPow, F.rimStr, F.ambAmt);
  put4(d, 'surf2', F.sheen, F.dither, B.hoverSat, B.hoverRim);
  put4(d, 'mat', F.rough, F.normalSoft, F.shadowLift, F.grain);
  put4(d, 'mat2', F.grainScale, F.velvet, 0, 0);
  col(d, 'cLight', P.cLight); col(d, 'cMid', P.cMid); col(d, 'cCharge', P.cCharge);
  // family shadow: Alma's indigo, with a touch of her own hue
  col(d, 'cShadow', b.alma ? F.cShadow : mixc(F.cShadow, V3.scale(P.cMid, 0.45), F.shadowHue));
  col(d, 'cTerm', F.cTerm); col(d, 'cRim', F.cRim); col(d, 'cAmbTop', F.cAmbTop); col(d, 'cAmbBot', F.cAmbBot);
  // particles
  if (b.alma) {
    put4(d, 'mote', 0.0085, 0.45, 0, 0.6); put4(d, 'pt', 4, 0, b.ptT, 0);
    col(d, 'cMote', [0.7682, 0.8388, 1]); col(d, 'cMote2', [0.1981, 0.2384, 0.6867]);
  } else {
    const inflow = b.ch.phase === 'fill' || b.ch.phase === 'pre' ? B.chInflow / Math.max(1, F.ptCount + B.chInflow) * smooth(0, 0.2, f + 0.05) : 0;
    put4(d, 'mote', F.ptSize, F.ptAlpha, 0, F.ptSpread); put4(d, 'pt', 1, F.ptLook, b.ptT, inflow);
    col(d, 'cMote', mixc(P.cLight, [1, 1, 1], 0.3)); col(d, 'cMote2', P.cMid);
  }
  // the void
  col(d, 'cBgTop', S.cBgTop); col(d, 'cBgBot', S.cBgBot); col(d, 'cBgGlow', S.cGlow);
  put4(d, 'bg', S.glowAmt, S.glowSize, aspect, 0);
  const fp = chosen >= 0 ? B5[chosen].pos : [0, 1.3, -1.75];
  const c4 = [0, 1, 2, 3].map(r => C.vp[r] * fp[0] + C.vp[4 + r] * fp[1] + C.vp[8 + r] * fp[2] + C.vp[12 + r]);
  const ww = Math.max(c4[3], 0.01);
  put4(d, 'focus', c4[0] / ww, c4[1] / ww, 0.15 / (ww * Math.tan(C.fov / 2)), 0);
  device.queue.writeBuffer(I.buf, 0, d);
}

// ---------------------------------------------------------------- picking (hover with hysteresis, click to choose)
let mouse = null;
function pick() {
  if (phase !== 'choose' || !mouse) { setHover(-1); return; }
  const rect = canvas.getBoundingClientRect(), aspect = rect.width / rect.height, C = camera(aspect);
  let best = -1, bestD = 1e9;
  for (let i = 0; i < 5; i++) {
    const b = B5[i];
    if (!b.present || b.scale < 0.5) continue;
    const p = b.pos, c4 = [0, 1, 2, 3].map(r => C.vp[r] * p[0] + C.vp[4 + r] * p[1] + C.vp[8 + r] * p[2] + C.vp[12 + r]);
    if (c4[3] <= 0) continue;
    const sx = (c4[0] / c4[3] * 0.5 + 0.5) * rect.width, sy = (1 - (c4[1] / c4[3] * 0.5 + 0.5)) * rect.height;
    const rad = (state.F.size / 2) * b.pscale / (c4[3] * Math.tan(C.fov / 2)) * rect.height / 2;
    const dd = Math.hypot(mouse.x - sx, mouse.y - sy) / Math.max(rad, 4);
    const lim = i === hovered ? 1.45 : 1.15;
    if (dd < lim && dd < bestD) { best = i; bestD = dd; }
  }
  setHover(best);
}
function setHover(i) {
  if (i === hovered) return;
  if (hovered >= 0) playSlot('hoverOff', hovered);
  hovered = i;
  if (i >= 0) playSlot('hoverOn', i);
  canvas.style.cursor = i >= 0 ? 'pointer' : 'default';
}

// ---------------------------------------------------------------- frame
let last = performance.now(), fpsAcc = 0, fpsN = 0;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now; time += dt;
  fpsAcc += dt; fpsN++; if (fpsAcc > 0.5) { $('fps').textContent = Math.round(fpsN / fpsAcc) + ' fps'; fpsAcc = 0; fpsN = 0; }
  try {
    resize();
    audio.update(dt, { ...state.S, lowGain: 1, midGain: 1, highGain: 1.2 });
    for (const s of audio.takeOnsets()) addRipples(B5[5], 1, s);
    pick();
    for (const b of B5) stepBeing(b, dt);
    const hovMax = Math.max(...B5.slice(0, 5).map(b => b.hw));
    const aspect = canvas.width / canvas.height, C = camera(aspect);
    const enc = device.createCommandEncoder();
    const pass = enc.beginRenderPass({
      colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: { r: 0, g: 0, b: 0, a: 1 } }],
      depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
    });
    const order = [5, 0, 1, 2, 3, 4];
    order.forEach(i => fill(insts[i], B5[i], C, aspect, Math.max(0, hovMax - B5[i].hw) * state.B.othersDim * 0.45));
    pass.setBindGroup(0, insts[0].bind); pass.setPipeline(pipes.bg); pass.draw(3);
    for (const i of order) {
      const b = B5[i];
      if (i === 5 && !state.S.showAlma) continue;
      if (b.scale * b.pscale < 0.001) continue;
      pass.setBindGroup(0, insts[i].bind); pass.setPipeline(pipes.body);
      pass.setVertexBuffer(0, mesh.vb); pass.setIndexBuffer(mesh.ib, 'uint32'); pass.drawIndexed(mesh.count);
    }
    for (const i of order) {
      const b = B5[i];
      if (i === 5 && !state.S.showAlma) continue;
      if (b.presence < 0.001 && !b.moteMode) continue;
      let n = i === 5 ? 700 : (state.F.ptOn ? state.F.ptCount : 0);
      if (i !== 5 && (b.ch.phase === 'fill' || b.ch.phase === 'pre')) n += state.B.chInflow;
      if (b.moteMode) n = Math.max(n, 220);
      if (n <= 0) continue;
      pass.setBindGroup(0, insts[i].bind); pass.setPipeline(i !== 5 && state.F.ptLook === 1 ? pipes.bead : pipes.mote); pass.draw(6, n);
    }
    pass.end();
    device.queue.submit([enc.finish()]);
    updateLive();
  } catch (e) { fail(String(e.stack || e)); return; }
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- UI
function syncDock() {
  $('hint').textContent = phase === 'choose' ? 'Point at one, click to choose her' : `${state.D[chosen].name} is yours. Click her or press Charge.`;
  $('charge').disabled = phase !== 'chosen';
  $('hold').classList.toggle('on', hold);
  $('level').textContent = chosen >= 0 ? `level ${B5[chosen].level} / 5` : 'level –';
}
function updateLive() {
  const b = chosen >= 0 ? B5[chosen] : null;
  $('chargeBar').style.width = (b ? b.ch.f * 100 : 0) + '%';
}
function buildDaughters() {
  const chips = $('dchips'); chips.innerHTML = '';
  state.D.forEach((d, i) => {
    const c = el('button', 'chip' + (i === state.edit ? ' here' : ''), d.name);
    c.style.borderColor = i === state.edit ? '' : 'transparent';
    c.onclick = () => { state.edit = i; save(); buildDaughters(); };
    chips.appendChild(c);
  });
  const nm = $('dname'); nm.value = state.D[state.edit].name;
  nm.onchange = () => { state.D[state.edit].name = nm.value || DAUGHTERS[state.edit].name; save(); buildDaughters(); syncDock(); };
  buildGroups($('dgroups'), DAUGHTER_GROUPS, k => state.D[state.edit][k], (k, v) => { state.D[state.edit][k] = v; save(); buildUE(); }, { openState: dOpen });
}
const dOpen = {};
function buildAll() {
  buildDaughters();
  buildGroups($('fgroups'), FAMILY_GROUPS, k => state.F[k], (k, v) => { state.F[k] = v; save(); buildUE(); }, { openState: {} });
  buildGroups($('bgroups'), BEHAVIOR_GROUPS, k => state.B[k], (k, v) => { state.B[k] = v; save(); buildUE(); }, { openState: {} });
  buildGroups($('sgroups'), SCENE_GROUPS, k => state.S[k], (k, v) => { state.S[k] = v; save(); audio.setLevels(levels()); }, { openState: {} });
  buildSlots(); buildPresets(); buildUE(); syncDock();
}
const levels = () => ({ master: state.S.master, voVol: state.S.voVol, sfxVol: state.S.sfxVol, presenceVol: 0 });
function buildSlots() {
  const box = $('slots'); box.innerHTML = '';
  for (const [key, name] of SOUND_SLOTS) {
    const S = state.snd[key];
    const d = el('div', 'slot');
    const play = el('button', 'btn', '▶'); play.style.padding = '2px 9px';
    play.onclick = () => audio.playSFX(S.id, S.vol, 0, rate(state.edit));
    const sel = el('select');
    const none = el('option', null, '— silent —'); none.value = ''; sel.appendChild(none);
    const groups = [['This lab', x => x.id.startsWith('Proto_')], ['Alma lab', x => x.id.startsWith('Alma_')], ['Added', x => !x.url && x.kind === 'sfx']];
    for (const [label, fn] of groups) {
      const items = [...audio.lib.values()].filter(x => x.kind === 'sfx' && fn(x)); if (!items.length) continue;
      const g = el('optgroup'); g.label = label;
      for (const it of items) { const o = el('option', null, it.name + (it.dur ? `  ·  ${it.dur}s` : '')); o.value = it.id; g.appendChild(o); }
      sel.appendChild(g);
    }
    sel.value = S.id; sel.onchange = () => { S.id = sel.value; save(); };
    const mr = el('div', 'mini-row');
    const mk = (label, min, max, step, k) => {
      const r = el('input'); r.type = 'range'; r.min = min; r.max = max; r.step = step; r.value = S[k];
      const n = el('span', 'num', (+S[k]).toFixed(2)); r.oninput = () => { S[k] = +r.value; n.textContent = (+r.value).toFixed(2); save(); };
      mr.append(el('span', null, label), r, n);
    };
    mk('vol', 0, 2, 0.01, 'vol'); mk('delay', -0.5, 1.5, 0.01, 'delay');
    d.append(el('span', 'nm', name), play, sel, mr);
    box.appendChild(d);
  }
}
function buildPresets() {
  const sel = $('presetSel'); sel.innerHTML = '';
  const names = Object.keys(state.presets);
  if (!names.length) { const o = el('option', null, '(no presets yet)'); o.value = ''; sel.appendChild(o); }
  for (const n of names) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function buildUE() {
  const F = state.F;
  const params = (groups, src) => { const o = {}; for (const g of groups) for (const it of g.items) if (it.ue && src[it.k] !== undefined) { const v = src[it.k]; o[it.ue + (o[it.ue] !== undefined ? '_' + it.k : '')] = Array.isArray(v) ? { r: +v[0].toFixed(4), g: +v[1].toFixed(4), b: +v[2].toFixed(4), a: 1 } : v; } return o; };
  const out = { material: 'M_ProtoSoulV2 (Alma family)', family: params(FAMILY_GROUPS, F), daughters: state.D.map(d => ({ name: d.name, ...params(DAUGHTER_GROUPS, d),
    ColShadowEffective: (c => ({ r: +c[0].toFixed(4), g: +c[1].toFixed(4), b: +c[2].toFixed(4), a: 1 }))(mixc(F.cShadow, V3.scale(d.cMid, 0.45), F.shadowHue)) })),
    behavior: params(BEHAVIOR_GROUPS, state.B), timings: Object.fromEntries(['inDur', 'inStagger', 'outDur', 'outStagger', 'selDelay', 'moveDur', 'chDur', 'hoverIn', 'hoverOut'].map(k => [k, state.B[k]])) };
  $('ueOut').value = JSON.stringify(out, null, 1);
}
function download(blob, name) { const a = el('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }

function wire() {
  $('reset').onclick = appearAll;
  $('charge').onclick = charge;
  $('hold').onclick = () => { hold = !hold; syncDock(); if (hold && chosen >= 0 && B5[chosen].ch.phase === 'idle') charge(); };
  $('lvlReset').onclick = () => { if (chosen >= 0) { B5[chosen].level = 0; syncDock(); } };
  $('speak').onclick = async () => {
    audio.ensure();
    if (audio.speaking) { audio.stopVO(0.3); $('speak').textContent = '▶ Alma speaks'; return; }
    try { await audio.playVO($('voSel').value); $('speak').textContent = '■ Stop'; } catch (e) { toast('Could not play'); }
  };
  audio.onVOEnd = () => { $('speak').textContent = '▶ Alma speaks'; };
  $('voSel').onchange = () => { state.vo = $('voSel').value; save(); };
  for (const b of $('ptabs').children) b.onclick = () => {
    for (const x of $('ptabs').children) x.classList.toggle('on', x === b);
    for (const s of document.querySelectorAll('.ptab')) s.classList.toggle('on', s.id === 't-' + b.dataset.t);
  };
  $('presetSave').onclick = () => { const n = prompt('Preset name'); if (!n) return; state.presets[n] = structuredClone({ D: state.D, F: state.F, B: state.B, S: state.S, snd: state.snd }); save(); buildPresets(); $('presetSel').value = n; toast('Saved ' + n); };
  $('presetLoad').onclick = () => { const p = state.presets[$('presetSel').value]; if (!p) return; const keep = state.presets; state = merge({ ...p, presets: keep }); save(); buildAll(); toast('Loaded'); };
  $('presetDel').onclick = () => { const n = $('presetSel').value; if (!state.presets[n]) return; delete state.presets[n]; save(); buildPresets(); };
  $('resetAll').onclick = () => { if (!confirm('Reset every parameter (presets are kept)?')) return; const keep = state.presets; state = fresh(); state.presets = keep; save(); buildAll(); };
  $('exportAll').onclick = () => download(new Blob([JSON.stringify(state, null, 1)], { type: 'application/json' }), 'proto-lab-settings.json');
  $('importAll').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { state = merge(JSON.parse(await f.text())); save(); buildAll(); toast('Imported'); } catch (err) { toast('Not a Proto Lab file'); } e.target.value = ''; };
  $('ueCopy').onclick = () => navigator.clipboard?.writeText($('ueOut').value).then(() => toast('Copied'), () => toast('Select and copy'));
  // pointer: hover / click to choose, drag to look around
  let down = null;
  canvas.addEventListener('pointermove', e => {
    const r = canvas.getBoundingClientRect(); mouse = { x: e.clientX - r.left, y: e.clientY - r.top };
    if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 5) { down.drag = true; cam.yaw = down.yaw + (e.clientX - down.x) * 0.004; cam.pitch = Math.max(-1.2, Math.min(1.2, down.pitch - (e.clientY - down.y) * 0.004)); }
  });
  canvas.addEventListener('pointerleave', () => { mouse = null; });
  canvas.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, yaw: cam.yaw, pitch: cam.pitch, drag: false }; canvas.setPointerCapture(e.pointerId); audio.ensure(); });
  canvas.addEventListener('pointerup', () => {
    if (down && !down.drag) {
      if (phase === 'choose' && hovered >= 0) select(hovered);
      else if (phase === 'chosen' && chosen >= 0) charge();
    }
    down = null;
  });
  canvas.addEventListener('dblclick', () => { cam.yaw = 0; cam.pitch = 0; });
  canvas.addEventListener('wheel', e => { e.preventDefault(); state.S.fov = Math.max(25, Math.min(100, state.S.fov + e.deltaY * 0.02)); }, { passive: false });
  window.addEventListener('keydown', e => {
    if (e.target.matches('input, select, textarea')) return;
    const k = e.key.toLowerCase();
    if (k === 'r') appearAll();
    else if (k === 'c') charge();
    else if (k === 'h') $('hold').click();
    else if (k === ' ') { e.preventDefault(); $('speak').click(); }
    else if ('12345'.includes(k) && phase === 'choose') select(+k - 1);
  });
}

(async function boot() {
  try { await initGPU(); } catch (e) { fail(String(e.message || e)); return; }
  try { audio.addLibrary(await fetch('../alma-lab/audio-manifest.json').then(r => r.json())); } catch (e) { toast('No audio manifest'); }
  audio.setLevels(levels());
  const vs = $('voSel');
  for (const it of [...audio.lib.values()].filter(x => x.kind === 'vo' && x.url && !x.id.startsWith('old:'))) { const o = el('option', null, it.id + ' · ' + (it.text || '').slice(0, 48)); o.value = it.id; vs.appendChild(o); }
  vs.value = state.vo;
  wire(); buildAll();
  // Alma is there from the start; the five bloom one after the other
  B5[5].present = true; B5[5].task = { type: 'in', style: 'bloom', t: 0, dur: 2.2 };
  appearAll();
  requestAnimationFrame(frame);
  window.protoLab = { get state() { return state; }, B5, select, charge, appearAll, get phase() { return phase; }, get hovered() { return hovered; }, get mouse() { return mouse; }, pick,
    scrub: s => { for (let k = 0; k < Math.round(s * 60); k++) { time += 1 / 60; for (const b of B5) stepBeing(b, 1 / 60); } } };
})();
