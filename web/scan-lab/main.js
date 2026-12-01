// main.js — Scan Lab: the floating platform where you lay your hands to be scanned.
// Hold the mouse on the platform (or "Hands on", or H) = hands on: it lights up, scans, emits rings of light.
import { GROUPS, defaults, GEO_KEYS } from './schema.js';
import { uniformLayout, shaderCode } from './shaders.js';
import { buildPlatform, buildRings, eff } from './body.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';

const STORE = 'scanLab.v3';   // v3: Beltrán's values as defaults (presets/Beltran_2026-11-23.json) + darker hands
// a saved value equal to the OLD default was never touched: it takes the new one
const OLD_DEFAULTS = { sWell: [0.7529, 0.7991, 0.9047], frame: 1 };
const $ = id => document.getElementById(id);
const qs = new URLSearchParams(location.search);

let store = { P: defaults(), presets: {} };
try {
  let s = JSON.parse(localStorage.getItem(STORE) || 'null');
  if (!s) {
    s = JSON.parse(localStorage.getItem('scanLab.v2') || 'null');
    if (s && s.P) for (const [k, v] of Object.entries(OLD_DEFAULTS)) {
      const cur = s.P[k];
      if (Array.isArray(cur) ? cur.every((x, i) => Math.abs(x - v[i]) < 2e-3) : cur === v) delete s.P[k];
    }
  }
  if (s) store = { P: { ...defaults(), ...(s.P || {}) }, presets: s.presets || {} };
} catch (e) { }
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

// ---------------------------------------------------------------- WebGPU
const canvas = $('c');
let device, ctx, format, pipes, layout, msaaTex, depthTex, inst, plat = null, rings = null, info = {}, HAND = null;
const SAMPLES = 4;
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
  const bgl = device.createBindGroupLayout({ entries: [
    { binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } },
    { binding: 1, visibility: GPUShaderStage.FRAGMENT, texture: { sampleType: 'float' } },
    { binding: 2, visibility: GPUShaderStage.FRAGMENT, sampler: { type: 'filtering' } }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
  const blend = { color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  const mk = (vs, fs, buffers, o = {}) => device.createRenderPipeline({
    layout: pl, multisample: { count: SAMPLES },
    vertex: { module, entryPoint: vs, buffers },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend ? blend : undefined }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.nodw, depthCompare: o.bg ? 'always' : 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', [], { bg: true, nodw: true }),
    plat: mk('vs_plat', 'fs_plat', [{ arrayStride: 40, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
      { shaderLocation: 2, offset: 24, format: 'float32x2' }, { shaderLocation: 3, offset: 32, format: 'float32x2' }] }]),
    ring: mk('vs_ring', 'fs_ring', [{ arrayStride: 16, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x4' }] }], { blend: true, nodw: true }),
  };
  const data = new Float32Array(layout.floats);
  const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  // the hand: a signed distance texture made from a real hand mesh (hand_sdf.bin / .json)
  HAND = await (await fetch('./hand_sdf.json')).json();
  const f32 = new Float32Array(await (await fetch('./hand_sdf.bin')).arrayBuffer());
  const h16 = new Uint16Array(f32.length);
  const fv = new Float32Array(1), iv = new Uint32Array(fv.buffer);
  for (let k = 0; k < f32.length; k++) {           // float32 -> float16
    fv[0] = f32[k]; const x = iv[0], sgn = (x >>> 16) & 0x8000, e = ((x >>> 23) & 0xff) - 112, m = x & 0x7fffff;
    h16[k] = e <= 0 ? sgn : e >= 31 ? (sgn | 0x7bff) : (sgn | (e << 10) | (m >>> 13));
  }
  const rowBytes = Math.ceil(HAND.w * 2 / 256) * 256, padded = new Uint8Array(rowBytes * HAND.h);
  for (let y = 0; y < HAND.h; y++) padded.set(new Uint8Array(h16.buffer, y * HAND.w * 2, HAND.w * 2), y * rowBytes);
  const tex = device.createTexture({ size: [HAND.w, HAND.h], format: 'r16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
  device.queue.writeTexture({ texture: tex }, padded, { bytesPerRow: rowBytes }, [HAND.w, HAND.h]);
  const smp = device.createSampler({ magFilter: 'linear', minFilter: 'linear' });
  inst = { data, buf, bind: device.createBindGroup({ layout: bgl, entries: [
    { binding: 0, resource: { buffer: buf } }, { binding: 1, resource: tex.createView() }, { binding: 2, resource: smp }] }) };
}
function upload(vdata, idx) {
  const vb = device.createBuffer({ size: vdata.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, vdata);
  const ib = device.createBuffer({ size: idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, idx);
  return { vb, ib, count: idx.length };
}
function rebuild() {
  const b = buildPlatform(P), r = buildRings(P, 18);
  plat?.vb.destroy(); plat?.ib.destroy(); rings?.vb.destroy(); rings?.ib.destroy();
  plat = upload(b.data, b.idx); rings = upload(r.data, r.idx);
  info = { tris: b.tris, h: (-b.bottom).toFixed(1), cz: b.cz };
  $('info').textContent = `${P.width} × ${P.depth} × ${info.h} cm · lab mesh ${Math.round(b.tris / 1000)}k tris`;
}
let rebuildH = 0;
const scheduleRebuild = () => { clearTimeout(rebuildH); rebuildH = setTimeout(rebuild, 100); };
function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.max(2, Math.floor(canvas.clientWidth * dpr)), h = Math.max(2, Math.floor(canvas.clientHeight * dpr));
  if (canvas.width === w && canvas.height === h && msaaTex) return;
  canvas.width = w; canvas.height = h;
  msaaTex?.destroy(); depthTex?.destroy();
  msaaTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format, usage: GPUTextureUsage.RENDER_ATTACHMENT });
  depthTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format: 'depth24plus', usage: GPUTextureUsage.RENDER_ATTACHMENT });
}

// ---------------------------------------------------------------- sound (own synthesis, no samples)
const A = { ctx: null };
function audio() {
  if (A.ctx) { if (A.ctx.state === 'suspended') A.ctx.resume(); return A.ctx; }
  const c = A.ctx = new (window.AudioContext || window.webkitAudioContext)();
  A.master = c.createGain(); A.master.gain.value = P.volume;
  const comp = c.createDynamicsCompressor(); comp.threshold.value = -18;
  A.master.connect(comp).connect(c.destination);
  // the hum while it scans: two soft sines through a low pass
  A.hum = c.createGain(); A.hum.gain.value = 0;
  const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900;
  for (const [f, g] of [[196, 0.6], [293.7, 0.35], [392.4, 0.12]]) { const o = c.createOscillator(); o.frequency.value = f; const gg = c.createGain(); gg.gain.value = g; o.connect(gg).connect(lp); o.start(); }
  lp.connect(A.hum).connect(A.master);
  return c;
}
function ping(freqs, gain, dec) {
  if (!A.ctx) return;
  const c = A.ctx, t = c.currentTime + 0.01;
  for (const f of freqs) {
    const o = c.createOscillator(); o.frequency.value = f;
    const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + 0.006); g.gain.setTargetAtTime(0, t + 0.006, dec / 4);
    o.connect(g).connect(A.master); o.start(t); o.stop(t + dec * 2);
  }
}

// ---------------------------------------------------------------- the scan
const S = { press: false, hold: false, tOn: 0, wake: 0, prog: 0, done: 0, flash: 0, ringT: 0, rings: [], doneFired: false, bob: 0, sink: 0, sinkV: 0, fade: 0 };
// the assembly (1.5 s) and disassembly (1.2 s): a clock T from 0 (nothing) to ASM_END (assembled)
const ASM_END = 1.5;
const ASM = { T: ASM_END, dir: 0 };
// HALF-pieces, like the sensor and the controller: [start, end] (s), where it comes from (cm), the axis it turns about
// and how much (deg), its pivot. The plane grows on its own (panel style). Then the hands are drawn and the light comes on.
const HALVES = [
  { t: [0.00, 0.55], from: [-7, -4, 0], axis: [0, 0, 1], ang: 38, note: 392 },     // base, left
  { t: [0.06, 0.61], from: [7, -4, 0], axis: [0, 0, 1], ang: -38, note: 440 },     // base, right
  { t: [0.14, 0.70], from: [0, -1.5, -7], axis: [1, 0, 0], ang: -34, note: 523.3 }, // edge and side, back
  { t: [0.20, 0.76], from: [0, -1.5, 7], axis: [1, 0, 0], ang: 34, note: 587.3 },   // edge and side, front
  { t: [0.38, 0.96], from: [-6, 4, 0], axis: [0, 0, 1], ang: -42, note: 659.3 },    // frame, left (comes down turning)
  { t: [0.44, 1.02], from: [6, 4, 0], axis: [0, 0, 1], ang: 42, note: 784 },        // frame, right
];
const PLANE_T = [0.58, 1.22];
const back = (p, k) => p <= 0 ? 0 : 1 + (k + 1) * Math.pow(p - 1, 3) + k * Math.pow(p - 1, 2);
const asmP = i => clamp01((ASM.T - HALVES[i].t[0]) / (HALVES[i].t[1] - HALVES[i].t[0]));
const quat = (ax, deg) => { const a = deg * Math.PI / 360, s = Math.sin(a), l = Math.hypot(...ax) || 1; return [ax[0] / l * s, ax[1] / l * s, ax[2] / l * s, Math.cos(a)]; };
const assembled = () => ASM.T >= ASM_END - 1e-6;
function playAsm(dir) {
  audio();
  if (dir > 0 && ASM.T >= ASM_END) ASM.T = 0;
  if (dir < 0) { S.press = false; setHold(false); }
  ASM.dir = dir;
}
const handsOn = () => S.press || S.hold;
function tick(dt) {
  time += dt;
  const ks = 1 - Math.exp(-dt * 5);
  for (const k of ['az', 'el', 'dist', 'ty']) cam[k] += (goal[k] - cam[k]) * ks;
  // assembly clock: forward 1.5 s, back in 1.2 s; a soft tick when each piece seats, a chord when the light comes on
  if (ASM.dir !== 0) {
    const T0 = ASM.T;
    // the clock is written in 1.5 s; it runs at the speed of the knob (disassembly in 80 % of the time)
    const rate = ASM_END / Math.max(0.1, P.asmTime);
    ASM.T = Math.min(ASM_END, Math.max(0, ASM.T + dt * (ASM.dir > 0 ? rate : -rate / 0.8)));
    if (ASM.dir > 0) {
      HALVES.forEach(pc => { const seat = pc.t[0] + (pc.t[1] - pc.t[0]) * 0.72; if (T0 < seat && ASM.T >= seat) ping([pc.note], 0.022 * P.volume, 0.3); });
      if (T0 < 1.2 && ASM.T >= 1.2) ping([523.3, 784, 1046.5], 0.025 * P.volume, 1.2);
    } else if (T0 > 1.0 && ASM.T <= 1.0) ping([392, 261.6], 0.02 * P.volume, 0.6);
    if (ASM.T <= 0 || ASM.T >= ASM_END) ASM.dir = 0;
  }
  const on = handsOn() && assembled();
  // letting go: everything fades out softly (the bar stays where it was and dims), nothing is cut
  S.wake = on ? Math.min(1, S.wake + dt / P.wakeTime) : Math.max(0, S.wake - dt / P.fadeOut);
  S.fade = on ? Math.min(1, S.fade + dt / 0.25) : Math.max(0, S.fade - dt / P.fadeOut);
  if (on) {
    S.tOn += dt;
    if (S.tOn > P.wakeTime * 0.7 && S.prog < 1) {
      S.prog = Math.min(1, S.prog + dt / P.scanTime);
      S.ringT += dt;
      if (S.ringT >= P.ringEvery) { S.ringT = 0; S.rings.unshift({ age: 0, str: 1 }); ping([1318.5], 0.018 * P.volume, 0.25); }
      if (S.prog >= 1 && !S.doneFired) {
        S.doneFired = true; S.flash = 1;
        S.rings.unshift({ age: 0, str: 1.4 }, { age: -0.18, str: 1 });
        ping([523.3, 784, 1046.5], 0.05 * P.volume, 1.8);
      }
    }
  } else {
    S.tOn = 0; S.ringT = P.ringEvery * 0.8;
    if (S.wake <= 0 && S.fade <= 0) { S.prog = 0; S.doneFired = false; }
  }
  S.done = S.doneFired ? Math.min(1, S.done + dt / 0.5) : Math.max(0, S.done - dt / 0.6);
  if (!on) S.done = Math.min(S.done, S.fade);
  S.flash = Math.max(0, S.flash - dt / 0.6);
  for (const r of S.rings) r.age += dt;
  while (S.rings.length && S.rings[S.rings.length - 1].age > 6) S.rings.pop();
  S.rings.length = Math.min(S.rings.length, 8);
  S.bob = P.floatAmp * Math.sin(time * 2 * Math.PI / P.floatPeriod);
  // the plane gives under the hands: a soft spring toward its sunk position
  const w = 2 * Math.PI * P.sinkHz, z = P.sinkDamp, target = on ? P.sinkDepth : 0;
  for (let k = 0; k < 4; k++) { const h = dt / 4; S.sinkV += (-w * w * (S.sink - target) - 2 * z * w * S.sinkV) * h; S.sink += S.sinkV * h; }
  if (A.ctx) A.hum.gain.setTargetAtTime(on && S.prog > 0 && S.prog < 1 ? 0.035 * P.volume : 0, A.ctx.currentTime, on ? 0.15 : P.fadeOut / 3);
  syncStatus();
}
function barZ() {
  const zw = P.depth / 2 - eff(P).trayD - 0.5;
  const ph = S.prog * P.passes, k = Math.floor(Math.min(ph, P.passes - 1e-6)), f = ph - k;
  return k % 2 === 0 ? zw - f * 2 * zw : -zw + f * 2 * zw;
}
function litZ() {          // the hand lines are lit beyond this z: they light up as the first pass goes over them
  if (S.prog <= 0) return 1000;
  if (S.prog * P.passes >= 1) return -1000;
  return barZ();
}

// ---------------------------------------------------------------- camera + picking
const VIEWS = {
  player: { az: 0, el: 48, dist: 0.78, ty: 0 },
  three: { az: 32, el: 26, dist: 0.9, ty: 0 },
  side: { az: 90, el: 4, dist: 0.85, ty: -0.01 },
  top: { az: 0, el: 89, dist: 0.9, ty: 0 },
};
const cam = { ...VIEWS[qs.get('view') || 'player'] }, goal = { ...cam };
let camB = null, time = 0;
function camera() {
  const e = cam.el * Math.PI / 180, az = cam.az * Math.PI / 180, target = [0, cam.ty, 0];
  const eye = V3.add(target, V3.scale([Math.cos(e) * Math.sin(az), Math.sin(e), Math.cos(e) * Math.cos(az)], cam.dist));
  const v = lookAt(eye, target, cam.el > 85 ? [0, 0, -1] : [0, 1, 0]);
  const fov = 38 * Math.PI / 180, aspect = canvas.width / canvas.height;
  return { eye, vp: mul4(perspective(fov, aspect, 0.01, 20), v.m), f: v.f, r: v.r, u: v.u, tf: Math.tan(fov / 2), aspect };
}
function setView(k) { Object.assign(goal, VIEWS[k]); document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b.dataset.v === k)); }
function modelM() {
  const a = P.tilt * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, S.bob * 0.01, 0, 1]);
}
function onPlatform(ev) {
  if (!camB) return false;
  const rc = canvas.getBoundingClientRect();
  const nx = ((ev.clientX - rc.left) / rc.width) * 2 - 1, ny = 1 - ((ev.clientY - rc.top) / rc.height) * 2;
  const d = V3.norm(V3.add(camB.f, V3.add(V3.scale(camB.r, nx * camB.tf * camB.aspect), V3.scale(camB.u, ny * camB.tf))));
  const a = P.tilt * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  // into the platform's frame (inverse of the tilt and the float), in cm
  const toL = v => [v[0], c * v[1] + s * v[2], -s * v[1] + c * v[2]];
  const o = toL(V3.sub(camB.eye, [0, S.bob * 0.01, 0])).map(x => x * 100), dl = toL(d);
  if (Math.abs(dl[1]) < 1e-6) return false;
  const t = (-P.trayDepth * 0.5 - o[1]) / dl[1];
  if (t <= 0) return false;
  const x = o[0] + dl[0] * t, z = o[2] + dl[2] * t;
  const aw = P.width / 2, zb = z + P.bend * (1 - Math.min(1, (x / aw) ** 2));
  return Math.pow(Math.abs(x) / aw, P.cornerN) + Math.pow(Math.abs(zb) / (P.depth / 2), P.cornerN) <= 1;
}

// ---------------------------------------------------------------- draw
function put(name, vals, idx = 0) { inst.data.set(vals, layout.off[name] + idx * 4); }
let last = performance.now(), fpsN = 0, fpsT = 0, paused = false;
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
  put('viewProj', cb.vp); put('model', modelM()); put('cam', [...cb.eye, time]);
  const az = P.lightAz * Math.PI / 180, e = P.lightEl * Math.PI / 180;
  put('lightDir', [Math.cos(e) * Math.sin(az), Math.sin(e), Math.cos(e) * Math.cos(az), P.wrap]);
  put('mat', [P.rough, P.grain, 2.6, P.velvet]);
  for (const k of ['sFace', 'sBand', 'sJoint', 'sBase', 'sShadow', 'sLam', 'sWell', 'cLight', 'cScan', 'bgTop', 'bgBot']) put(k, [...P[k], 1]);
  const E = eff(P);
  put('tray', [E.trayD, E.trayD - E.hairGap, P.hairW, P.ribbonW]);
  put('tray2', [P.glowRest, P.trayShade, P.handOuter, P.handOuterStr]);
  put('st3', [S.sink, P.glowOn, P.edgeGlow, S.fade]);
  // the halves: scale from 0 (back 1.25), travel in (back 0.55), turn into place (back 0.9); pivot = the half's center
  const Wh = P.width / 4, Dh = P.depth / 4, cz = info.cz || 0;
  const PIV = [[-Wh, -P.height * 0.85, cz], [Wh, -P.height * 0.85, cz], [0, -P.height * 0.4, cz - Dh], [0, -P.height * 0.4, cz + Dh], [-Wh, 0, cz], [Wh, 0, cz]];
  HALVES.forEach((pc, i) => {
    const p = asmP(i), k = 1 - back(p, 0.55);
    put('hq', quat(pc.axis, pc.ang * (1 - back(p, 0.9))), i);
    put('ho', [pc.from[0] * k, pc.from[1] * k, pc.from[2] * k, back(p, 1.25)], i);
    put('hp', [...PIV[i], p >= 1 ? 1 : 0], i);
  });
  // the plane: drop → disc → pill → corners (panel style)
  const pp = clamp01((ASM.T - PLANE_T[0]) / (PLANE_T[1] - PLANE_T[0]));
  const E0 = eff(P), R0 = Math.max(2, (P.depth / 2 - E0.trayD) * 0.82), HX = Math.max(0, P.width / 2 - E0.trayD - R0);
  const ez = x => 1 - Math.pow(1 - clamp01(x), 3);
  put('pg', [R0 * back(clamp01(pp / 0.38), 0.8), HX * ez((pp - 0.32) / 0.38), smooth(0.62, 1.0, pp), smooth(0.0, 0.25, pp)]);
  put('apr', [ASM.T, info.cz || 0, smooth(1.05, 1.42, ASM.T), smooth(1.1, 1.46, ASM.T)]);
  put('htex', [HAND.originCol, HAND.originRow, HAND.cmPerPx, 0]);
  put('htex2', [HAND.w, HAND.h, 0, 0]);
  put('hand', [P.handScale, P.handGap, P.handTurn * Math.PI / 180, P.handFwd]);
  put('hand2', [P.wellLook, P.lineW, P.lineRest, P.lineLit]);
  put('st', [S.wake, S.prog, S.done, litZ()]);
  put('st2', [barZ(), P.barW, S.flash, P.ribbonRest + (P.ribbonOn - P.ribbonRest) * S.wake]);
  put('ring', [P.ringSpeed, P.ringWidth, P.ringAlpha, P.ringFade]);
  for (let k = 0; k < 8; k++) { const r = S.rings[k]; put('rg', r && r.age >= 0 ? [r.age, r.str, 0, 0] : [0, 0, 0, 0], k); }
  device.queue.writeBuffer(inst.buf, 0, inst.data);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: [0, 0, 0, 1] }],
    depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
  });
  pass.setBindGroup(0, inst.bind);
  pass.setPipeline(pipes.bg); pass.draw(3);
  if (plat) { pass.setPipeline(pipes.plat); pass.setVertexBuffer(0, plat.vb); pass.setIndexBuffer(plat.ib, 'uint32'); pass.drawIndexed(plat.count); }
  if (rings && S.rings.length) { pass.setPipeline(pipes.ring); pass.setVertexBuffer(0, rings.vb); pass.setIndexBuffer(rings.ib, 'uint32'); pass.drawIndexed(rings.count); }
  pass.end();
  device.queue.submit([enc.finish()]);
}

// ---------------------------------------------------------------- UI
function syncStatus() {
  const t = !handsOn() && S.wake <= 0 ? 'Waiting for your hands' : S.doneFired ? 'Scan complete' : S.prog > 0 ? `Scanning ${Math.round(S.prog * 100)}%` : 'Hands detected';
  if ($('status').textContent !== t) $('status').textContent = t;
}
function setParam(k, v) { P[k] = v; save(); if (GEO_KEYS.has(k)) scheduleRebuild(); if (k === 'volume' && A.ctx) A.master.gain.value = v; }
function buildPanel() {
  buildGroups($('groups'), GROUPS, k => P[k], setParam);
  const sel = $('presetSel'); sel.innerHTML = '';
  for (const n of Object.keys(store.presets)) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function load(obj) { Object.assign(P, defaults(), obj); save(); buildPanel(); rebuild(); }
function setHold(v) { S.hold = v; $('hold').classList.toggle('on', v); if (v) audio(); }
function bindUI() {
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  $('hold').addEventListener('click', () => { if (assembled()) setHold(!S.hold); });
  $('asmIn').addEventListener('click', () => playAsm(1));
  $('asmOut').addEventListener('click', () => playAsm(-1));
  $('presetSave').addEventListener('click', () => { const n = prompt('Preset name'); if (!n) return; store.presets[n] = JSON.parse(JSON.stringify(P)); save(); buildPanel(); $('presetSel').value = n; toast('Saved: ' + n); });
  $('presetLoad').addEventListener('click', () => { const n = $('presetSel').value; if (n && store.presets[n]) { load(store.presets[n]); toast('Loaded: ' + n); } });
  $('presetDel').addEventListener('click', () => { const n = $('presetSel').value; if (n && confirm('Delete ' + n + '?')) { delete store.presets[n]; save(); buildPanel(); } });
  $('resetAll').addEventListener('click', () => { if (confirm('Back to the defaults?')) load({}); });
  $('exportAll').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ nombre: 'ScanLab', guardado: new Date().toISOString(), P }, null, 1)], { type: 'application/json' });
    const a = el('a'); a.href = URL.createObjectURL(blob); a.download = 'scan-lab.json'; a.click();
  });
  let drag = null;
  canvas.addEventListener('pointerdown', ev => {
    canvas.setPointerCapture(ev.pointerId);
    if (assembled() && onPlatform(ev)) { audio(); S.press = true; return; }
    drag = { x: ev.clientX, y: ev.clientY };
  });
  canvas.addEventListener('pointermove', ev => {
    if (drag) {
      goal.az -= (ev.clientX - drag.x) * 0.3; goal.el = Math.max(-30, Math.min(89, goal.el + (ev.clientY - drag.y) * 0.3));
      drag = { x: ev.clientX, y: ev.clientY };
      document.querySelectorAll('#views button').forEach(b => b.classList.remove('on'));
    } else if (!S.press) canvas.style.cursor = onPlatform(ev) ? 'pointer' : 'grab';
  });
  const up = () => { drag = null; S.press = false; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', ev => { ev.preventDefault(); goal.dist = Math.max(0.3, Math.min(2.5, goal.dist * Math.exp(ev.deltaY * 0.001))); }, { passive: false });
  window.addEventListener('keydown', ev => {
    if (ev.target.tagName === 'INPUT' || ev.target.tagName === 'SELECT') return;
    if (ev.key === 'h' || ev.key === 'H') setHold(!S.hold);
    else if (ev.key === 'v' || ev.key === 'V') { const ks = Object.keys(VIEWS); const cur = document.querySelector('#views button.on')?.dataset.v; setView(ks[(ks.indexOf(cur) + 1) % ks.length]); }
  });
}

window.__scan = { P, S, ASM, playAsm, setView, setHold, pause: (v = true) => { paused = v; }, advance: sec => { for (let t = 0; t < sec; t += 1 / 60) tick(1 / 60); render(); } };
(async () => {
  try {
    await initGPU();
    rebuild(); buildPanel(); bindUI();
    setView(qs.get('view') || 'player');
    requestAnimationFrame(frame);
  } catch (e) { fail(String(e && e.message || e)); console.error(e); }
})();
