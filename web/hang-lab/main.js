// main.js — Hang Lab: the hang redesigned in the "layered stone" family, with nine buttons that are Alma's skin.
// Click a button (or 1-9) to play it; Space plays a slow melody; drag to look around; wheel to zoom.
import { GROUPS, defaults, GEO_KEYS } from './schema.js';
import { uniformLayout, shaderCode } from './shaders.js';
import { padLayout, buildStone, BUTTON_CUT, geomOf, terrOff } from './body.js';
import { HangSynth } from './synth.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';

const STORE = 'hangLab.v4';   // v4: version A refined (flush buttons, hairline joints, light channel, calm skin at rest)
// keys whose default changed: a saved value equal to the OLD default was never touched, so it takes the new one
const OLD_DEFAULTS = { capRatio: 0.2, stepRing: 0.3, ringR2: 22.4, jointW: 0.07, normalSoft: 0.05, cavity: 0.9 };
const $ = id => document.getElementById(id);
const qs = new URLSearchParams(location.search);

// ---------------------------------------------------------------- state
let store = { P: defaults(), presets: {} };
try {
  let s = JSON.parse(localStorage.getItem(STORE) || 'null');
  if (!s) {
    s = JSON.parse(localStorage.getItem('hangLab.v3') || localStorage.getItem('hangLab.v2') || 'null');
    if (!s) {
      s = JSON.parse(localStorage.getItem('hangLab.v1') || 'null');
      if (s && s.P) for (const k of ['edgeR', 'inset', 'jointH', 'bowlN']) delete s.P[k];
    }
    if (s && s.P) { for (const [k, v] of Object.entries(OLD_DEFAULTS)) if (s.P[k] === v) delete s.P[k]; s.P.version = 'A'; }
  }
  if (s) store = { P: { ...defaults(), ...(s.P || {}) }, presets: s.presets || {} };
} catch (e) { /* fresh */ }
const P = store.P;
let saveH = 0;
const save = () => { clearTimeout(saveH); saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(store)); } catch (e) { } }, 300); };

// ---------------------------------------------------------------- math
const V3 = {
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  scale: (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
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
  return { m, f, r, u };
}
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
function hslLin(h, s, l) {
  const k = n => (n + h / 30) % 12, a = s * Math.min(l, 1 - l);
  return [0, 8, 4].map(n => { const c = l - a * Math.max(-1, Math.min(k(n) - 3, 9 - k(n), 1)); return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); });
}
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
  return { pos: Float32Array.from(v.flat()), idx: Uint32Array.from(f.flat()) };
}

// ---------------------------------------------------------------- WebGPU
const canvas = $('c');
let device, ctx, format, pipes, layout, msaaTex, depthTex, bgl;
let stoneMesh = null, blobMesh = null, stoneInfo = { tris: 0 };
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
  bgl = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
  const mk = (vs, fs, buffers, o = {}) => device.createRenderPipeline({
    layout: pl, multisample: { count: SAMPLES },
    vertex: { module, entryPoint: vs, buffers },
    fragment: { module, entryPoint: fs, targets: [{ format }] },
    primitive: { topology: 'triangle-list', cullMode: o.cull || 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.bg, depthCompare: o.bg ? 'always' : 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', [], { bg: true }),
    stone: mk('vs_stone', 'fs_stone', [{ arrayStride: 48, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
      { shaderLocation: 2, offset: 24, format: 'float32x4' }] }]),
    skin: mk('vs_skin', 'fs_skin', [{ arrayStride: 48, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
      { shaderLocation: 2, offset: 24, format: 'float32x4' }, { shaderLocation: 3, offset: 40, format: 'float32x2' }] }]),
    blob: mk('vs_blob', 'fs_blob', [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }], { cull: 'back' }),
  };
  const m = icosphere(5);
  blobMesh = upload(m.pos, m.idx);
  for (let i = 0; i < 11; i++) {
    const data = new Float32Array(layout.floats);
    const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    insts.push({ data, buf, bind: device.createBindGroup({ layout: bgl, entries: [{ binding: 0, resource: { buffer: buf } }] }) });
  }
}
function upload(vdata, idx) {
  const vb = device.createBuffer({ size: vdata.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, vdata);
  const ib = device.createBuffer({ size: idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, idx);
  return { vb, ib, count: idx.length };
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

// ---------------------------------------------------------------- the hang
let pads = padLayout(P);
const blobs = pads.map((p, i) => ({ i, hits: [], rips: [], x: 0, v: 0, clock: i * 3.7, symp: 0, hit: [0, 1, 0], env: 0 }));
// a triangle that spans two pieces gets its own vertices in the piece of its first vertex (pieces fly apart at the entrance)
function splitPieces(data, idx, ST = 12) {
  const nv = data.length / ST, out = new Uint32Array(idx.length), extra = [];
  let n = nv;
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t], b = idx[t + 1], c = idx[t + 2];
    const pa = Math.round(data[a * ST + 9]), pb = Math.round(data[b * ST + 9]), pcc = Math.round(data[c * ST + 9]);
    if (pa === pb && pb === pcc) { out[t] = a; out[t + 1] = b; out[t + 2] = c; continue; }
    for (let j = 0; j < 3; j++) {
      const v = idx[t + j], cp = Array.from(data.subarray(v * ST, v * ST + ST)); cp[9] = pa; extra.push(cp); out[t + j] = n++;
    }
  }
  const d = new Float32Array(data.length + extra.length * ST); d.set(data);
  extra.forEach((cp, k) => d.set(cp, data.length + k * ST));
  return { data: d, idx: out };
}
function rebuildStone() {
  pads = padLayout(P);
  const t0 = performance.now();
  const s0 = buildStone(P, pads);
  const sp = P.version === 'B' ? { data: s0.data, idx: s0.idx } : splitPieces(s0.data, s0.idx);
  const s = { ...s0, data: sp.data, idx: sp.idx };
  stoneMesh?.vb.destroy(); stoneMesh?.ib.destroy();
  stoneMesh = upload(s.data, s.idx);
  stoneInfo = { tris: s.tris, ms: Math.round(performance.now() - t0) };
  syncInfo();
}
let rebuildH = 0;
const scheduleRebuild = () => { clearTimeout(rebuildH); rebuildH = setTimeout(rebuildStone, 120); };
const noteHue = i => 205 + i * 17;
function frameOf(p) {           // button frame: x, n (up), z
  let a = Math.abs(p.n[2]) > 0.95 ? [1, 0, 0] : [0, 0, 1];
  const x = V3.norm(V3.cross(p.n, a)), z = V3.cross(x, p.n);
  return { x, y: p.n, z };
}
const isB = () => P.version === 'B';
const centerOf = (p, b) => V3.scale(V3.sub(p.O, V3.scale(p.n, p.c - (isB() ? 0 : b.x))), 0.01);   // sphere center (m), press included (A)
const crownOf = p => V3.scale(V3.add(p.O, V3.scale(p.n, p.h)), 0.01);
const ripsB = [];         // version B: the notes on the skin (energy field + ring), up to 12
let skinClock = 0;
const aud = [0, 0, 0];    // what the skin hears: level, lows, highs
const pitchK = p => p.freq / 220;

// ---------------------------------------------------------------- sound + touch
const synth = new HangSynth();
function strike(i, dirObj, vel = 0.8, hpWorld = null) {
  const b = blobs[i], p = pads[i];
  if (!p) return;
  const fr0 = frameOf(p), C0 = centerOf(p, b);
  const hw = hpWorld || V3.add(C0, V3.scale(V3.add(V3.add(V3.scale(fr0.x, dirObj[0]), V3.scale(fr0.y, dirObj[1])), V3.scale(fr0.z, dirObj[2])), p.Rb * 0.01));
  b.hitW = hw;
  ripsB.unshift({ o: hw, age: 0, str: vel, k: pitchK(p), i, tau: P.visDecay * Math.pow(pitchK(p), -0.25) });
  ripsB.length = Math.min(ripsB.length, 12);
  synth.ensure(); synth.set(P);
  synth.note(p.freq, vel, p.O[0] / 26 * 0.7, P);
  b.hits.push({ age: 0, vel, tau: P.visDecay * Math.pow(pitchK(p), -0.25) });
  b.rips.unshift({ age: 0, str: vel, dir: dirObj, k: pitchK(p) });
  if (P.ripple2 > 0) b.rips.unshift({ age: -0.13, str: vel * P.ripple2, dir: dirObj, k: pitchK(p) });
  b.rips.length = Math.min(b.rips.length, 6);
  const w = 2 * Math.PI * P.pressHz;
  b.v -= P.pressDepth * vel * w * 1.25;
  b.hit = dirObj;
  // sympathetic answer: octaves and fifths of the struck note tremble a little (as on a real handpan)
  for (const o of pads) {
    if (o.i === i) continue;
    const r = o.freq / p.freq;
    if ([2, 0.5, 1.5, 2 / 3, 3, 1 / 3].some(q => Math.abs(r / q - 1) < 0.012)) blobs[o.i].symp = Math.min(1, blobs[o.i].symp + P.sympathetic * vel);
  }
  flash(i);
}
function stepBlob(b, dt) {
  const p = pads[b.i];
  let env = 0;
  for (const h of b.hits) { h.age += dt; env += h.vel * smooth(0, 0.03, h.age) * Math.exp(-h.age / h.tau); }
  b.hits = b.hits.filter(h => h.age < h.tau * 7);
  b.env = Math.min(env, 1.4);
  for (const r of b.rips) r.age += dt;
  b.rips = b.rips.filter(r => r.age < 5);
  b.symp *= Math.exp(-dt / 1.1);
  const w = 2 * Math.PI * P.pressHz, z = P.pressDamp;
  for (let s = 0; s < 4; s++) {
    const h = dt / 4;
    b.v += (-w * w * b.x - 2 * z * w * b.v) * h;
    b.x += b.v * h;
  }
  b.x = Math.max(-1.2, Math.min(0.4, b.x));
  b.clock += dt * P.shapeSpeed * (1 + P.speedBoost * (b.env + b.symp));
  if (p) b.press01 = clamp01(-b.x / Math.max(P.pressDepth, 0.01));
}

// a slow melody so the hang plays by itself (Space)
const mel = { on: qs.has('demo'), t: 0, next: 0.4, cur: 1 };
function stepMelody(dt) {
  if (!mel.on) return;
  mel.t += dt;
  if (mel.t < mel.next) return;
  mel.t = 0;
  const r = Math.random();
  mel.next = (1 / P.tempo) * [1, 1, 1, 0.5, 2, 1.5][Math.floor(Math.random() * 6)];
  if (r < 0.1) return;                                     // a rest
  let i;
  if (r < 0.24) i = 0;
  else { mel.cur = Math.max(1, Math.min(8, mel.cur + [-2, -1, -1, 1, 1, 2][Math.floor(Math.random() * 6)])); i = mel.cur; }
  const a = Math.random() * Math.PI * 2, s = Math.random() * 0.35;
  strike(i, V3.norm([Math.cos(a) * s, 1, Math.sin(a) * s]), 0.45 + Math.random() * 0.4);
}

// ---------------------------------------------------------------- camera
const VIEWS = {
  player: { az: 0, el: 52, dist: 0.95, ty: 0.08 },
  three: { az: 34, el: 30, dist: 1.0, ty: 0.07 },
  side: { az: 90, el: 4, dist: 1.05, ty: 0.07 },
  top: { az: 0, el: 89, dist: 1.05, ty: 0.08 },
};
const cam = { ...VIEWS[qs.get('view') || 'player'] }, goal = { ...cam };
let camB = null;
function camera() {
  const el_ = cam.el * Math.PI / 180, az = cam.az * Math.PI / 180;
  const target = [0, cam.ty, 0];
  const eye = V3.add(target, V3.scale([Math.cos(el_) * Math.sin(az), Math.sin(el_), Math.cos(el_) * Math.cos(az)], cam.dist));
  const up = cam.el > 85 ? [0, 0, -1] : [0, 1, 0];
  const v = lookAt(eye, target, up);
  const fov = 38 * Math.PI / 180, aspect = canvas.width / canvas.height;
  return { eye, vp: mul4(perspective(fov, aspect, 0.01, 20), v.m), f: v.f, r: v.r, u: v.u, tf: Math.tan(fov / 2), aspect };
}
function setView(k) {
  Object.assign(goal, VIEWS[k]);
  document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b.dataset.v === k));
}

function pick(ev) {
  if (!camB) return null;
  const rc = canvas.getBoundingClientRect();
  const nx = ((ev.clientX - rc.left) / rc.width) * 2 - 1, ny = 1 - ((ev.clientY - rc.top) / rc.height) * 2;
  const d = V3.norm(V3.add(camB.f, V3.add(V3.scale(camB.r, nx * camB.tf * camB.aspect), V3.scale(camB.u, ny * camB.tf))));
  let best = null;
  pads.forEach((p, i) => {
    const C = centerOf(p, blobs[i]), R = p.Rb * 0.01;
    const oc = V3.sub(camB.eye, C), bq = V3.dot(oc, d), cq = V3.dot(oc, oc) - R * R, disc = bq * bq - cq;
    if (disc < 0) return;
    const t = -bq - Math.sqrt(disc);
    if (t <= 0 || (best && t >= best.t)) return;
    const hp = V3.add(camB.eye, V3.scale(d, t));
    const fr = frameOf(p), w = V3.norm(V3.sub(hp, C));
    const obj = [V3.dot(fr.x, w), V3.dot(fr.y, w), V3.dot(fr.z, w)];
    const rimY = (p.c - (isB() ? 0 : blobs[i].x)) / p.Rb;
    if (obj[1] < rimY - 0.03) return;
    best = { t, i, obj, hp, crown: clamp01((obj[1] - rimY) / (1 - rimY)) };
  });
  return best;
}

// ---------------------------------------------------------------- uniforms + draw
function put(d, name, vals, idx = 0) { d.set(vals, layout.off[name] + idx * 4); }
function common(d, cb, time) {
  put(d, 'viewProj', cb.vp);
  put(d, 'cam', [...cb.eye, time]);
  const az = P.lightAz * Math.PI / 180, el_ = P.lightEl * Math.PI / 180;
  put(d, 'lightDir', [Math.cos(el_) * Math.sin(az), Math.sin(el_), Math.cos(el_) * Math.cos(az), P.wrap]);
  put(d, 'mat', [P.rough, P.normalSoft, P.shadowLift, P.grain]);
  put(d, 'mat2', [P.grainScale, P.velvet, 0, 0]);
  put(d, 'ramp', [P.midPos, P.termPos, P.termWidth, P.termStr]);
  put(d, 'surf', [P.cavity, P.rimPow, P.rimStr, P.ambAmt]);
  put(d, 'surf2', [P.sheen, 1, 0, 0]);
  for (const k of ['cShadow', 'cTerm', 'cRim', 'cAmbTop', 'cAmbBot']) put(d, k, [...P[k], 1]);
  for (const k of ['sFace', 'sJoint', 'sBack', 'sShadow', 'sGap', 'bgTop', 'bgBot']) put(d, k, [...P[k], 1]);
  put(d, 'stone', [P.ao, P.stoneGrain, P.stoneGrainScale, P.stoneVelvet]);
  put(d, 'stone2', [P.jointW, P.jointAO, P.pieceTone, 0]);
  put(d, 'va', [P.rippleAmp, P.rippleSpeed, P.rippleWidth, P.rippleDecay]);
  put(d, 'shape3', [P.shiverFreq, P.dent, P.dentW, P.rimMargin]);
  put(d, 'misc', [P.innerLight, P.rimGrow, P.rippleLight, 0]);
  put(d, 'chan', [P.chanRest, P.chanGain, P.jointInk, 0]);
}
// ---------------------------------------------------------------- the entrance (appear / leave)
// rim 0-0.6 s · petals one after another around, closing like an iris (0.15 + 0.07 k) · ding plate 0.75-1.3 ·
// the back closes underneath 0.9-1.5 (never a dark disc first) · buttons bloom from their nests in the order of their
// notes (ding 1.3, then every 0.13 s), each sounding its note softly: the instrument tunes itself
const ASMT = {
  rim: [0, 0.6], back: [0.9, 1.5], center: [0.75, 1.3],
  petal: k => [0.15 + 0.07 * (k - 1), 0.75 + 0.07 * (k - 1)],
  btn: i => (i === 0 ? [1.3, 1.9] : [1.42 + 0.13 * (i - 1), 2.02 + 0.13 * (i - 1)]),
};
const ASM_END = 2.02 + 0.13 * 7;
const ASM = { t: ASM_END, dir: 0, sounded: new Set() };
const prog = ([a, b]) => Math.min(1, Math.max(0, (ASM.t - a) / (b - a)));
const bk = (p, k) => (p <= 0 ? 0 : 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2);
function stepAsm(dt) {
  if (!ASM.dir) return;
  ASM.t = Math.min(ASM_END, Math.max(0, ASM.t + dt * ASM.dir * (ASM.dir < 0 ? 1.25 : 1)));
  if (ASM.dir > 0) pads.forEach((p, i) => {
    if (!ASM.sounded.has(i) && ASM.t >= ASMT.btn(i)[0]) { ASM.sounded.add(i); if (ASM.sound) strike(i, [0, 1, 0], 0.3); }
  });
  if (ASM.t >= ASM_END || ASM.t <= 0) ASM.dir = 0;
}
const btnBloom = i => prog(ASMT.btn(i));
let time = 0, last = performance.now(), fpsN = 0, fpsT = 0;
function tick(dt) {
  time += dt;
  stepAsm(dt);
  const ks = 1 - Math.exp(-dt * 5);
  for (const k of ['az', 'el', 'dist', 'ty']) cam[k] += (goal[k] - cam[k]) * ks;
  stepMelody(dt);
  blobs.forEach(b => stepBlob(b, dt));
  for (const r of ripsB) { r.age += dt; r.env = r.str * smooth(0, 0.04, r.age) * Math.exp(-r.age / r.tau); }
  while (ripsB.length && ripsB[ripsB.length - 1].age > 7) ripsB.pop();
  const lv = synth.levels();
  for (let k = 0; k < 3; k++) aud[k] += (lv[k] - aud[k]) * (1 - Math.exp(-dt / (lv[k] > aud[k] ? 0.03 : 0.25)));
  skinClock += dt * P.shapeSpeed * (1 + P.speedBoost * (blobs.reduce((s, b) => s + b.env + b.symp, 0) + aud[0]));
}
let paused = false;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  fpsN++; fpsT += dt; if (fpsT > 0.5) { $('fps').textContent = Math.round(fpsN / fpsT) + ' fps'; fpsN = 0; fpsT = 0; }
  if (!paused) tick(dt);
  render();
  requestAnimationFrame(frame);
}
function render() {
  resize();
  const cb = camB = camera();
  // stone
  const S = insts[1].data;
  common(S, cb, time);
  pads.forEach((p, i) => {
    const b = blobs[i];
    put(S, 'blobs', [...V3.scale(V3.add(p.O, V3.scale(p.n, 0.35 * p.h + (isB() ? 0 : b.x))), 0.01), 0.8 * p.a * 0.01 * Math.max(bk(btnBloom(i), 1.6), 0)], i);
  });
  {
    const pr = [prog(ASMT.center)];
    for (let k = 1; k <= 8; k++) pr.push(prog(ASMT.petal(k)));
    pr.push(prog(ASMT.rim), prog(ASMT.back), 1);
    for (let k = 0; k < 3; k++) put(S, 'apr', pr.slice(k * 4, k * 4 + 4), k);
    const bl = pads.map((p, i) => Math.min(1, btnBloom(i) * 3)); while (bl.length < 12) bl.push(1);
    for (let k = 0; k < 3; k++) put(S, 'bls', bl.slice(k * 4, k * 4 + 4), k);
    const g = geomOf(P), yP = g.S0Y + Math.sqrt(g.R * g.R - P.ringR * P.ringR) + terrOff(P, P.ringR);
    put(S, 'aprG', [P.ringR * 0.01, yP * 0.01, (g.Y_TOP + terrOff(P, 0)) * 0.01, (P.bottomH + P.bandH) * 0.01]);
  }
  pads.forEach((p, i) => {           // both versions: each note's state and light (A: the light channel)
    const b = blobs[i], h = noteHue(i);
    put(S, 'bst', [b.env, b.symp, b.press01 || 0, pitchK(p)], i);
    put(S, 'bcol', [...mixc(P.cGlow, hslLin(h, 0.85, 0.76), P.glowTint), 1], i);
  });
  if (isB()) {
    put(S, 'stone2', [P.jointW, P.jointAO, P.pieceTone, P.gap]);
    pads.forEach((p, i) => {
      const b = blobs[i], h = noteHue(i), cr = crownOf(p);
      put(S, 'bpos', [...cr, p.a * 0.01], i);
      put(S, 'bcl', [...mixc(P.cLight, hslLin(h, 0.55, 0.86), P.tintRest), 1], i);
      put(S, 'bcm', [...mixc(P.cMid, hslLin(h, 0.5, 0.56), P.tintRest), 1], i);
      put(S, 'bhit', [...(b.hitW || cr), 0], i);
    });
    for (let k = 0; k < 12; k++) {
      const r = ripsB[k];
      put(S, 'rw', r ? [...r.o, r.age] : [0, 0, 0, -1], k);
      put(S, 'rs', r ? [r.str, r.k, r.i, r.env || 0] : [0, 1, 0, 0], k);
    }
    for (const k of ['cMid', 'cLight', 'cGlow']) put(S, k, [...P[k], 1]);
    put(S, 'cLine', [...P.bLine, 1]);
    put(S, 'vb', [P.bRingAmp / 100, P.bRingSpeed / 100, P.bRingWidth / 100, P.bRingFade]);
    put(S, 'vb2', [P.bEnergy / 100, P.bShiver / 100, P.bRadius / 100, P.bMerge]);
    put(S, 'vb3', [P.bLife / 100, P.bLifeFreq, P.bLifeStone, P.bReach / 100]);
    put(S, 'vb4', [P.bDent / 100, P.bDentR / 100, P.bShiverFreq, P.bRingLight]);
    put(S, 'vb5', [P.bHalo, P.bInner, skinClock, P.detail]);
    put(S, 'vb6', [P.bWake, P.bAudNoise, P.bAudSwell / 100, P.bAudShiver / 100]);
    put(S, 'aud', [aud[0], aud[1], aud[2], 0]);
    put(S, 'vb7', [P.bTone, 0, 0, 0]);
  }
  common(insts[0].data, cb, time);
  // buttons
  pads.forEach((p, i) => {
    const b = blobs[i], d = insts[2 + i].data, fr = frameOf(p);
    common(d, cb, time);
    put(d, 'model', [...fr.x, 0, ...fr.y, 0, ...fr.z, 0, 0, 0, 0, 1]);
    const sb = Math.max(bk(btnBloom(i), 1.6), 1e-4);          // the entrance: it grows out of its nest
    put(d, 'obj', [...centerOf(p, b), p.Rb * 0.01 * sb]);
    put(d, 'geo', [(p.c - b.x) / (p.Rb * sb), pitchK(p), b.press01 || 0, i * 2.3 + 0.7]);
    // the skin's motion is written relative to the sphere: keep it the same size in cm whatever the dome (ref. sphere 6 cm)
    const ks = 6 / p.Rb;
    put(d, 'shape', [P.shapeAmp * ks, P.shapeFreq, b.clock, P.detail]);
    put(d, 'shape2', [P.warp, P.react, P.swell * ks, P.shiver * ks]);
    put(d, 'va', [P.rippleAmp * ks, P.rippleSpeed, P.rippleWidth, P.rippleDecay]);
    put(d, 'shape3', [P.shiverFreq, P.dent * ks, P.dentW, P.rimMargin]);
    put(d, 'env', [b.env, 0, b.symp, 0]);
    put(d, 'hit', [...b.hit, Math.min((p.c - b.x - BUTTON_CUT) / (p.Rb * sb), 0.999)]);
    for (let k = 0; k < 6; k++) {
      const r = b.rips[k];
      put(d, 'rip', r ? [r.age, r.str, r.k, 0] : [0, 0, 1, 0], k);
      put(d, 'ripd', r ? [...r.dir, 0] : [0, 1, 0, 0], k);
    }
    const h = noteHue(i);
    put(d, 'cLight', [...mixc(P.cLight, hslLin(h, 0.55, 0.86), P.tintRest), 1]);
    // at rest a paler Alma; the note brings her full color
    const cl = mixc(P.cLight, hslLin(h, 0.55, 0.86), P.tintRest);
    put(d, 'cMid', [...mixc(mixc(P.cMid, hslLin(h, 0.5, 0.56), P.tintRest), cl, P.restPale * (1 - Math.min(1, b.env + b.symp))), 1]);
    put(d, 'cGlow', [...mixc(P.cGlow, hslLin(h, 0.85, 0.76), P.glowTint), 1]);
  });
  for (const it of insts) device.queue.writeBuffer(it.buf, 0, it.data);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: [0, 0, 0, 1] }],
    depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
  });
  pass.setPipeline(pipes.bg); pass.setBindGroup(0, insts[0].bind); pass.draw(3);
  if (stoneMesh) {
    pass.setPipeline(isB() ? pipes.skin : pipes.stone); pass.setBindGroup(0, insts[1].bind);
    pass.setVertexBuffer(0, stoneMesh.vb); pass.setIndexBuffer(stoneMesh.ib, 'uint32'); pass.drawIndexed(stoneMesh.count);
  }
  if (!isB()) {
    pass.setPipeline(pipes.blob); pass.setVertexBuffer(0, blobMesh.vb); pass.setIndexBuffer(blobMesh.ib, 'uint32');
    pads.forEach((p, i) => { pass.setBindGroup(0, insts[2 + i].bind); pass.drawIndexed(blobMesh.count); });
  }
  pass.end();
  device.queue.submit([enc.finish()]);
}

// ---------------------------------------------------------------- UI
const flashEls = [];
function flash(i) { const e = flashEls[i]; if (!e) return; e.classList.add('hit'); clearTimeout(e._h); e._h = setTimeout(() => e.classList.remove('hit'), 180); }
function syncKeys() {
  const k = $('keys'); k.innerHTML = ''; flashEls.length = 0;
  pads.forEach((p, i) => {
    const b = el('button', 'key', p.name);
    b.title = `${i + 1}`;
    b.addEventListener('pointerdown', () => strike(i, [0, 1, 0], 0.8));
    k.appendChild(b); flashEls.push(b);
  });
}
function syncInfo() {
  const blobTris = blobMesh ? blobMesh.count / 3 * 9 : 0;
  $('info').textContent = `stone ${Math.round(stoneInfo.tris / 1000)}k tris (lab density) · buttons ${Math.round(blobTris / 1000)}k`;
}
function setParam(k, v) {
  P[k] = v; save();
  if (GEO_KEYS.has(k)) { scheduleRebuild(); if (k === 'scale' || k === 'tune') setTimeout(syncKeys, 150); }
  synth.set(P);
}
function buildPanel() {
  buildGroups($('groups'), GROUPS, k => P[k], setParam);
  const sel = $('presetSel'); sel.innerHTML = '';
  for (const n of Object.keys(store.presets)) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function load(obj) { Object.assign(P, defaults(), obj); save(); buildPanel(); setVersion(P.version || 'A'); syncKeys(); synth.set(P); }

const BLURB = {
  A: "<b>A · Nests.</b> The hang in the <b>layered stone</b> family, built from pieces. Its nine buttons are pieces of sphere made of <b>Alma's skin</b>, set into nests of the stone. Touch one: it plays its note and reacts like Alma to her voice; only the button moves.",
  B: "<b>B · One skin.</b> The whole hang is <b>one mesh of Alma's skin</b>, with divisions engraved in it. Every note is a field of energy around your finger: touch two and they <b>melt into one</b>, their colors mix where they meet. The skin also listens to the sound itself, like Alma to her voice.",
};
function setVersion(v) {
  P.version = v; save();
  document.querySelectorAll('#vers button').forEach(b => b.classList.toggle('on', b.dataset.ver === v));
  $('blurb').innerHTML = BLURB[v];
  rebuildStone();
}
function bindUI() {
  document.querySelectorAll('#vers button').forEach(b => b.addEventListener('click', () => setVersion(b.dataset.ver)));
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  $('melody').addEventListener('click', () => { synth.ensure(); mel.on = !mel.on; $('melody').classList.toggle('on', mel.on); });
  $('melody').classList.toggle('on', mel.on);
  $('presetSave').addEventListener('click', () => {
    const n = prompt('Preset name'); if (!n) return;
    store.presets[n] = JSON.parse(JSON.stringify(P)); save(); buildPanel(); $('presetSel').value = n; toast('Saved: ' + n);
  });
  $('presetLoad').addEventListener('click', () => { const n = $('presetSel').value; if (n && store.presets[n]) { load(store.presets[n]); toast('Loaded: ' + n); } });
  $('presetDel').addEventListener('click', () => { const n = $('presetSel').value; if (n && confirm('Delete ' + n + '?')) { delete store.presets[n]; save(); buildPanel(); } });
  $('resetAll').addEventListener('click', () => { if (confirm('Back to the defaults?')) load({}); });
  $('exportAll').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ nombre: 'HangLab', guardado: new Date().toISOString(), P, pads: pads.map(p => ({
      note: p.name, freq: +p.freq.toFixed(3), center_cm: p.O.map(v => +v.toFixed(3)), axis: p.n.map(v => +v.toFixed(4)),
      sphereR_cm: +p.Rb.toFixed(3), sphereDepth_cm: +p.c.toFixed(3), across_cm: +(2 * p.a).toFixed(2), nest_cm: +p.rhoO.toFixed(3) })) }, null, 1)], { type: 'application/json' });
    const a = el('a'); a.href = URL.createObjectURL(blob); a.download = 'hang-lab.json'; a.click();
  });
  // canvas: click a button = play it; drag elsewhere = look around
  let drag = null;
  canvas.addEventListener('pointerdown', ev => {
    const h = pick(ev);
    if (h) { strike(h.i, h.obj, (ev.shiftKey ? 0.45 : 0.62) + 0.3 * h.crown, h.hp); return; }
    drag = { x: ev.clientX, y: ev.clientY }; canvas.setPointerCapture(ev.pointerId);
  });
  canvas.addEventListener('pointermove', ev => {
    if (drag) {
      goal.az -= (ev.clientX - drag.x) * 0.3; goal.el = Math.max(-5, Math.min(89, goal.el + (ev.clientY - drag.y) * 0.3));
      drag = { x: ev.clientX, y: ev.clientY };
      document.querySelectorAll('#views button').forEach(b => b.classList.remove('on'));
    } else canvas.style.cursor = pick(ev) ? 'pointer' : 'grab';
  });
  canvas.addEventListener('pointerup', () => { drag = null; });
  canvas.addEventListener('wheel', ev => { ev.preventDefault(); goal.dist = Math.max(0.25, Math.min(2, goal.dist * Math.exp(ev.deltaY * 0.001))); }, { passive: false });
  window.addEventListener('keydown', ev => {
    if (ev.target.tagName === 'INPUT' || ev.target.tagName === 'SELECT') return;
    if (/^[1-9]$/.test(ev.key)) { const a = Math.random() * 6.28, s = Math.random() * 0.3; strike(+ev.key - 1, V3.norm([Math.cos(a) * s, 1, Math.sin(a) * s]), 0.8); }
    else if (ev.code === 'Space') { ev.preventDefault(); $('melody').click(); }
    else if (ev.key === 'v' || ev.key === 'V') { const ks = Object.keys(VIEWS); const cur = document.querySelector('#views button.on')?.dataset.v; setView(ks[(ks.indexOf(cur) + 1) % ks.length]); }
  });
}

// ---------------------------------------------------------------- the package for Unreal (gen_hang2.py reads this)
// The stone at export density, split by piece, with its color BAKED per vertex (the lab's fs_stone, version A, at rest,
// all buttons in place, the view of the player for the two view-dependent terms, without the hairline joints, which go
// as strips of geometry), the joints as polylines, the buttons, the entrance's timeline.
function matteDiffuseJS(N, L, V, rough, wrap) {
  const s2 = rough * rough, A = 1 - 0.5 * s2 / (s2 + 0.33), B = 0.45 * s2 / (s2 + 0.09);
  const nl = V3.dot(N, L), nv = Math.min(1, Math.max(0, V3.dot(N, V)));
  const ti = Math.acos(Math.min(1, Math.max(0, nl))), tr = Math.acos(nv);
  const lp = V3.norm(V3.add(V3.sub(L, V3.scale(N, nl)), [1e-5, 0, 0])), vp = V3.norm(V3.add(V3.sub(V, V3.scale(N, nv)), [1e-5, 0, 0]));
  const cphi = Math.max(0, V3.dot(lp, vp));
  const on = A + B * cphi * Math.sin(Math.max(ti, tr)) * Math.min(Math.tan(Math.min(ti, tr)), 4);
  const w = Math.min(1, Math.max(0, (nl + wrap) / (1 + wrap)));
  return Math.min(1, Math.max(0, w * on / (A + 0.25 * B)));
}
const sstp = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const mix3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const mul3 = (a, b) => [a[0] * b[0], a[1] * b[1], a[2] * b[2]];
function stoneColorAt(pd, eye, p, N, kind, dep, jd, pid, empty = false) {
  if (empty && dep > 0.005) {          // an empty nest: shaded with the dome's smooth normal (a quiet hollow, no streaks)
    const g0 = geomOf(P); N = V3.norm([p[0], p[1] - g0.S0Y * 0.01, p[2]]);
  }
  const az = P.lightAz * Math.PI / 180, el_ = P.lightEl * Math.PI / 180;
  const L = [Math.cos(el_) * Math.sin(az), Math.sin(el_), Math.cos(el_) * Math.cos(az)];
  const V = V3.norm(V3.sub(eye, p));
  const dif = matteDiffuseJS(N, L, V, P.rough, P.wrap);
  let base = mix3(P.sFace, P.sBack, sstp(1, 1.6, kind));
  base = mix3(base, P.sJoint, 1 - sstp(0.25, 0.6, Math.abs(kind - 1)));
  const hh = Math.sin(pid * 12.9898 + 4.1) * 43758.5453;
  base = V3.scale(base, 1 + P.pieceTone * ((hh - Math.floor(hh)) * 2 - 1));
  if (!empty) base = mix3(base, P.sGap, sstp(0.02, 0.3, dep));
  let c = mul3(base, mix3(P.sShadow, [1, 1, 1], dif));
  let ao = 1;
  for (const q of (empty ? [] : pd)) {
    const bc = V3.scale(V3.add(q.O, V3.scale(q.n, 0.35 * q.h)), 0.01), bw = 0.8 * q.a * 0.01;
    const dd = V3.sub(bc, p), l = Math.max(V3.len ? V3.len(dd) : Math.hypot(...dd), 1e-4);
    ao *= 1 - P.ao * Math.min(1, Math.max(0, V3.dot(N, V3.scale(dd, 1 / l)))) * Math.min(1, bw * bw / (l * l));
  }
  c = V3.scale(c, ao * (1 - P.jointAO * Math.exp(-jd / 0.35)) * (empty ? 1 - sstp(0.3, 2.5, dep) * 0.25 : 1 - sstp(0.3, 2.5, dep) * 0.7));
  if (dep > 0.005 && !empty) {
    let kb = 0, bd = 1e9;
    pd.forEach((q, i) => { const bc = V3.scale(V3.add(q.O, V3.scale(q.n, 0.35 * q.h)), 0.01); const dd = Math.hypot(...V3.sub(p, bc)); if (dd < bd) { bd = dd; kb = i; } });
    const lit = Math.min(1, Math.max(0, P.chanRest));
    const band = sstp(0.02, 0.25, dep) * (1 - sstp(0.6, 2.2, dep));
    c = mix3(c, mixc(P.cGlow, hslLin(noteHue(kb), 0.85, 0.76), P.glowTint), lit * band);
  }
  const r = Math.pow(1 - Math.min(1, Math.max(0, V3.dot(N, V))), 3) * P.stoneVelvet;
  const lu = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  c = mix3(c, V3.scale(mix3([lu, lu, lu], c, 0.6), 1.08), Math.min(1, Math.max(0, r)));
  return [c, dif];
}
async function exportPackage(name = 'hang2_export.json', NT = 384) {
  const pd = padLayout(P);
  const s0 = buildStone(P, pd, NT);
  const sp = splitPieces(s0.data, s0.idx);
  const ST = 12, d = sp.data, nv = d.length / ST;
  const v = VIEWS.player, el_ = v.el * Math.PI / 180, az = v.az * Math.PI / 180;
  const eye = V3.add([0, v.ty, 0], V3.scale([Math.cos(el_) * Math.sin(az), Math.sin(el_), Math.cos(el_) * Math.cos(az)], v.dist));
  const pos = new Float32Array(nv * 3), col = new Float32Array(nv * 3), col0 = new Float32Array(nv * 3), pc = new Uint8Array(nv), btn = new Int8Array(nv), nest = new Uint8Array(nv);
  const bcs = pd.map(q => V3.scale(V3.add(q.O, V3.scale(q.n, 0.35 * q.h)), 0.01));
  for (let i = 0; i < nv; i++) {
    const o = i * ST, p = [d[o], d[o + 1], d[o + 2]], N = [d[o + 3], d[o + 4], d[o + 5]];
    const [c] = stoneColorAt(pd, eye, p, N, d[o + 6], d[o + 7], d[o + 8], Math.round(d[o + 9]));
    const [c0] = stoneColorAt(pd, eye, p, N, d[o + 6], d[o + 7], d[o + 8], Math.round(d[o + 9]), true);
    pos.set(p, i * 3); col.set(c, i * 3); col0.set(c0, i * 3); pc[i] = Math.round(d[o + 9]);
    let kb = 0, bd = 1e9; bcs.forEach((bc, k) => { const dd = Math.hypot(...V3.sub(p, bc)); if (dd < bd) { bd = dd; kb = k; } });
    btn[i] = kb;
    const q = pd[kb], vv = V3.sub(V3.scale(p, 100), q.O), w = V3.dot(vv, q.n), rho = Math.hypot(...V3.sub(vv, V3.scale(q.n, w)));
    nest[i] = rho < q.rhoO + P.lip + 0.6 ? 1 : 0;
  }
  // the joints: two circles and the 8 turning joints of the petals, on the stone (in their groove), out of the nests
  const g = geomOf(P);
  const onStone = (x, z) => {         // cm -> point (m) and normal on the top with its terraces and grooves
    const r = Math.hypot(x, z), y = g.S0Y + Math.sqrt(g.R * g.R - r * r), n = V3.norm([x, y - g.S0Y, z]);
    const o0 = terrOff(P, r);
    return { p: V3.scale(V3.add([x, y, z], V3.scale(n, o0)), 0.01), n };
  };
  const inNest = (pt) => pd.some(q => {
    const vv = V3.sub(V3.scale(pt, 100), q.O), w = V3.dot(vv, q.n), u = V3.sub(vv, V3.scale(q.n, w));
    return Math.hypot(...u) < q.rhoO + P.lip + 0.25;
  });
  const lines = [];
  const addLine = (pts, piece) => {
    const P_ = [], N_ = [], C_ = [];
    for (const [x, z] of pts) {
      const s = onStone(x, z);
      if (inNest(s.p)) { if (P_.length > 1) lines.push({ piece, p: P_.splice(0), n: N_.splice(0), c: C_.splice(0) }); P_.length = 0; N_.length = 0; C_.length = 0; continue; }
      const [cs, dif] = stoneColorAt(pd, eye, s.p, s.n, 0, 0, 0, piece);
      const ink = mul3(P.sJoint, mix3(P.sShadow, [1, 1, 1], dif));
      P_.push(s.p); N_.push(s.n); C_.push(mix3(cs, ink, P.jointInk));
    }
    if (P_.length > 1) lines.push({ piece, p: P_, n: N_, c: C_ });
  };
  for (const [R0, piece] of [[P.centerR, 0], [P.ringR2, 9]]) {
    const pts = []; for (let k = 0; k <= 720; k++) { const t = 2 * Math.PI * k / 720; pts.push([R0 * Math.sin(t), R0 * Math.cos(t)]); }
    addLine(pts, piece);
  }
  const tw = P.twist * Math.PI / 180, span = P.ringR2 - P.centerR, Q8 = Math.PI / 4;
  for (let m = 0; m < 8; m++) {
    const pts = [];
    for (let k = 0; k <= 80; k++) { const r = P.centerR + span * k / 80, th = m * Q8 + tw * (r - P.ringR) / span; pts.push([r * Math.sin(th), r * Math.cos(th)]); }
    addLine(pts, 1 + (m % 8));
  }
  const gm = geomOf(P);
  const out = {
    P, NT, stone: { pos: Array.from(pos), col: Array.from(col), col0: Array.from(col0), btn: Array.from(btn), nest: Array.from(nest), piece: Array.from(pc), idx: Array.from(sp.idx) },
    lines: lines.map(l => ({ piece: l.piece, p: l.p.flat(), n: l.n.flat(), c: l.c.flat() })),
    pads: pd.map((q, i) => ({ i, name: q.name, freq: q.freq, ding: q.ding, O: q.O, n: q.n, a: q.a, h: q.h, Rb: q.Rb, c: q.c, rhoO: q.rhoO, cut: BUTTON_CUT,
      hue: noteHue(i), glow: mixc(P.cGlow, hslLin(noteHue(i), 0.85, 0.76), P.glowTint), cl: mixc(P.cLight, hslLin(noteHue(i), 0.55, 0.86), P.tintRest),
      cm: mixc(P.cMid, hslLin(noteHue(i), 0.5, 0.56), P.tintRest), bloom: ASMT.btn(i) })),
    timeline: { rim: ASMT.rim, back: ASMT.back, center: ASMT.center, petals: [1, 2, 3, 4, 5, 6, 7, 8].map(k => ASMT.petal(k)), end: ASM_END },
    pivots: { petalR_m: P.ringR * 0.01, petalY_m: (gm.S0Y + Math.sqrt(gm.R * gm.R - P.ringR * P.ringR) + terrOff(P, P.ringR)) * 0.01,
      centerY_m: (gm.Y_TOP + terrOff(P, 0)) * 0.01, rimY_m: (P.bottomH + P.bandH) * 0.01 },
    eye,
  };
  const txt = JSON.stringify(out);
  const b64 = btoa(unescape(encodeURIComponent(txt)));
  const res = await fetch('http://127.0.0.1:8790/save?name=' + name, { method: 'POST', body: 'data:application/json;base64,' + b64 });
  return res.status + ' ' + txt.length + ' verts ' + nv + ' tris ' + sp.idx.length / 3 + ' lines ' + lines.length;
}
function asmGo(dir, sound = true) {
  if (dir > 0) { if (ASM.t >= ASM_END) ASM.t = 0; ASM.sounded = new Set(); ASM.sound = sound; }
  ASM.dir = dir;
}
$('asmIn')?.addEventListener('click', () => { synth.ensure(); asmGo(1); });
$('asmOut')?.addEventListener('click', () => asmGo(-1));
window.__hang = { ASM, ASM_END, asmGo, exportPackage, strike: (i, v = 0.8) => strike(i, [0.15, 1, 0.1], v), P, pads: () => pads, blobs, setView, mel,
  // for checking frames when the page is throttled: pause the clock, then advance it by hand
  pause: (v = true) => { paused = v; }, advance: (sec) => { for (let t = 0; t < sec; t += 1 / 60) tick(1 / 60); render(); } };
(async () => {
  try {
    await initGPU();
    if (qs.get('v') === 'A' || qs.get('v') === 'B') P.version = qs.get('v');
    buildPanel(); bindUI(); syncKeys();
    setVersion(P.version || 'A');
    setView(qs.get('view') || 'player');
    requestAnimationFrame(frame);
  } catch (e) { fail(String(e && e.message || e)); console.error(e); }
})();
