// main.js — Hall Lab: the Hall redesigned in the new language (white and cool, plates with fine joints, the oculus
// and its beam), the base (separate: it appears and leaves) and the portal (it assembles by pieces at the end; you walk
// into its bowl and everything fades to white). The portal is the one of web/portal-lab (same geometry, its saved knobs).
import { GROUPS, defaults, GEO_KEYS, MOTE_KEYS, TITLE_KEYS } from './schema.js';
import { buildEntrance, entranceFrame, titleLevels } from './entrance.js';
import { uniformLayout, shaderCode } from './shaders.js';
import { buildRoom, VERSIONS } from './room.js';
import { buildBase, BASE as BDIM, plateY0 } from './base.js';
import { buildPortal } from '../portal-lab/body.js';
import { defaults as portalDefaults } from '../portal-lab/schema.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';

const STORE = 'hallLab.v10';
const $ = id => document.getElementById(id);
const qs = new URLSearchParams(location.search);
// in the headset's browser (or with ?log) the page reports what happens to the PC's server log (the console can't be seen there)
const RLOG_ON = qs.has('log') || /OculusBrowser|Quest/i.test(navigator.userAgent);
const RLOG = msg => { if (!RLOG_ON) return; try { fetch('/__log?' + encodeURIComponent(String(msg).slice(0, 700)), { cache: 'no-store' }).catch(() => { }); } catch (e) { } };
window.addEventListener('error', e => RLOG('error: ' + e.message + ' @' + (e.filename || '').split('/').pop() + ':' + e.lineno));
window.addEventListener('unhandledrejection', e => RLOG('rejection: ' + ((e.reason && (e.reason.stack || e.reason.message)) || e.reason)));
RLOG('start ' + navigator.userAgent);
// ?dump: send what this device has saved (the Bowl's values) to the PC's server log, in numbered pieces
if (qs.has('dump')) {
  (async () => {
    let raw = '';
    try { const s = JSON.parse(localStorage.getItem('hallLab.v10') || 'null'); raw = JSON.stringify(s && s.V && s.V.B || {}); } catch (e) { raw = '{}'; }
    const n = Math.ceil(raw.length / 450);
    for (let i = 0; i < n; i++) { await fetch('/__log?' + encodeURIComponent('dump ' + i + '/' + n + ' ' + raw.slice(i * 450, (i + 1) * 450)), { cache: 'no-store' }).catch(() => { }); }
  })();
}
// each version keeps its own values
let store = { ver: 'A', V: {}, presets: {} };
try {
  const s = JSON.parse(localStorage.getItem(STORE) || 'null');
  if (s) { store.ver = s.ver || 'A'; store.presets = s.presets || {}; for (const [k, v] of Object.entries(s.V || {})) store.V[k] = { ...defaults(k), ...v, ver: k }; }
} catch (e) { }
const verOf = v => store.V[v] || (store.V[v] = defaults(v));
store.ver = 'B';                              // only the Bowl is worked on now (24-11)
if (qs.has('fresh')) store.V = {};            // ?fresh: start from the defaults (what was saved on this device is dropped)
if (qs.has('fresh') || qs.has('dump')) history.replaceState(null, '', location.pathname);   // a reload must never drop your changes
let P = verOf(store.ver);
let PP = portalDefaults();
try { const s = JSON.parse(localStorage.getItem('portalLab.v1') || 'null'); if (s && s.P) PP = { ...PP, ...s.P }; } catch (e) { }
let saveH = 0;
const save = () => { clearTimeout(saveH); saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(store)); } catch (e) { } }, 300); };

const V3 = {
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  scale: (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  lerp: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t],
  len: a => Math.hypot(a[0], a[1], a[2]),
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
  return m;
}
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };

const canvas = $('c');
let baseClassic = null, baseLayers = null;
let device, ctx, format, pipes, layout, msaaTex, depthTex, inst, room = null, base = null, portal = null, pinfo = {}, roomInfo = null, motes = null, ent = null, titleTex = null, sampler = null;
const SAMPLES = 4;
function fail(msg) { const e = $('err'); e.style.display = 'block'; e.textContent = msg; RLOG('fail: ' + msg); }
async function initGPU() {
  if (!navigator.gpu) throw new Error('This browser has no WebGPU. Use a recent Chrome or Edge.');
  const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
  device = await adapter.requestDevice();
  ctx = canvas.getContext('webgpu'); format = navigator.gpu.getPreferredCanvasFormat();
  ctx.configure({ device, format, alphaMode: 'opaque' });
  layout = uniformLayout();
  const code = shaderCode(layout.wgsl);
  const module = device.createShaderModule({ code });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('WGSL:\n' + errs.map(m => `line ${m.lineNum}:${m.linePos} ${m.message}\n  ${code.split('\n')[m.lineNum - 1]}`).join('\n'));
  const bgl = device.createBindGroupLayout({ entries: [
    { binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } },
    { binding: 1, visibility: GPUShaderStage.FRAGMENT, texture: {} },
    { binding: 2, visibility: GPUShaderStage.FRAGMENT, sampler: {} },
    { binding: 3, visibility: GPUShaderStage.FRAGMENT, texture: {} }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
  const over = { color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  const vbuf = [{ arrayStride: 48, attributes: [
    { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
    { shaderLocation: 2, offset: 24, format: 'float32x4' }, { shaderLocation: 3, offset: 40, format: 'float32x2' }] }];
  const mk = (vs, fs, buffers, o = {}) => device.createRenderPipeline({
    layout: pl, multisample: { count: SAMPLES },
    vertex: { module, entryPoint: vs, buffers },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.nodw, depthCompare: o.bg ? 'always' : 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', [], { bg: true, nodw: true }),
    fade: mk('vs_bg', 'fs_fade', [], { bg: true, nodw: true, blend: over }),
    main: mk('vs_main', 'fs_main', vbuf),
    glass: mk('vs_main', 'fs_glass', vbuf, { blend: over, nodw: true }),
    beam: mk('vs_main', 'fs_beam', vbuf, { blend: over, nodw: true }),
    mote: mk('vs_mote', 'fs_mote', [{ arrayStride: 32, stepMode: 'instance', attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x4' }, { shaderLocation: 1, offset: 16, format: 'float32x4' }] }], { blend: over, nodw: true }),
  };
  const data = new Float32Array(layout.floats);
  const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  sampler = device.createSampler({ magFilter: 'linear', minFilter: 'linear', mipmapFilter: 'linear', maxAnisotropy: 8 });
  titleTex = device.createTexture({ size: [2048, 512], format: 'rgba8unorm', mipLevelCount: 10, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.RENDER_ATTACHMENT });
  inst = { data, buf, bind: device.createBindGroup({ layout: bgl, entries: [
    { binding: 0, resource: { buffer: buf } }, { binding: 1, resource: titleTex.createView() }, { binding: 2, resource: sampler },
    { binding: 3, resource: (await loadHands()).createView() }] }) };
}
const vbOf = a => { const b = device.createBuffer({ size: a.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(b, 0, a); return b; };
const ibOf = a => { const b = device.createBuffer({ size: Math.max(4, a.byteLength), usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); if (a.byteLength) device.queue.writeBuffer(b, 0, a); return { ib: b, count: a.length }; };
function rebuildRoom() {
  const r = buildRoom(P);
  room?.vb.destroy();
  room = { vb: vbOf(r.data), main: ibOf(r.idx), glass: ibOf(r.glass), beam: ibOf(r.beam), tris: r.tris };
  roomInfo = r;
  rebuildMotes();
  rebuildEntrance();
  $('info').textContent = `${P.ver} · Ø ${(2 * P.roomR).toFixed(1)} m · oculus Ø ${(2 * P.oculusR).toFixed(1)} m at ${r.oc.top.toFixed(1)} m · ${(r.tris / 1000).toFixed(0)}k tris (lab)`
    + (r.apexFit ? ` · vault raised to ${r.apexFit.toFixed(2)} m: the door needs it` : '');
}
function rebuildEntrance() {
  if (!device) return;
  const e = buildEntrance(P);
  ent?.vb.destroy();
  ent = { vb: vbOf(e.data), main: ibOf(e.idx), frame: e.frame, data: e.data, idx: e.idx };
}
async function drawTitle() {
  try { await document.fonts.load('64px Microgramma'); } catch (e) { }
  const lv = titleLevels(P);
  lv.forEach((cv, m) => device.queue.copyExternalImageToTexture({ source: cv }, { texture: titleTex, mipLevel: m, premultipliedAlpha: false }, [cv.width, cv.height]));
}
// dust motes: [x, y, z, phase, size rnd, kind (0 room, 1 beam), rnd, rnd]
function rebuildMotes() {
  if (!roomInfo || !device) return;
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const nR = Math.round(P.motes), nB = Math.round(P.beamMotes), n = nR + nB;
  const d = new Float32Array(Math.max(1, n) * 8);
  const Rr = P.roomR - 1.4, H = Math.min(roomInfo.oc.top - 1.0, 5.0), Rb = roomInfo.oc.Rc * 0.95;
  for (let i = 0; i < n; i++) {
    const beam = i >= nR, R = beam ? Rb : Rr, a = rnd() * Math.PI * 2, rr = R * Math.sqrt(rnd());
    d.set([rr * Math.cos(a), rnd() * (beam ? roomInfo.oc.top : H), rr * Math.sin(a), rnd(), rnd(), beam ? 1 : 0, rnd(), rnd()], i * 8);
  }
  motes?.vb.destroy();
  motes = { vb: vbOf(d), count: n };
}
function rebuildPortal() {
  // the hall's knobs for its frame: width; thickness = the back's depth, the white part keeps its share, the joint under it
  if (P.pFrameW) PP.width = P.pFrameW;
  if (P.pFrameT) { const f = PP.depthFront / Math.max(PP.depthBack, 1e-3); PP.depthBack = P.pFrameT; PP.depthFront = Math.max(0.03, P.pFrameT * Math.min(0.9, f)); PP.jointZ = Math.min(PP.jointZ, PP.depthFront * 0.7); }
  const b = buildPortal(PP);
  const d0 = b.data, N = Math.max(1, Math.round(PP.pieces)), TAU = Math.PI * 2;
  const rLens = PP.diam / 2 - PP.inset - 0.005;
  for (let i = 0; i < d0.length; i += 12) {
    d0[i + 7] += 20;                                                     // portal pieces → 20..24
    // the lens that closes the back belongs with the bowl (it must not fly with the frame's pieces)
    if (d0[i + 7] === 22 && Math.hypot(d0[i], d0[i + 1]) < rLens) d0[i + 7] = 25;
  }
  // a triangle that spans two moving groups (two frame pieces, or the frame and the bowl) gets its own vertices, all in
  // one group (otherwise it stretches between groups that fly apart): the centroid's frame piece, or its first vertex
  const I = b.idx, extra = [], idx = new Uint32Array(I.length);
  let nv = d0.length / 12;
  const isFrame = k => d0[k * 12 + 7] >= 20 && d0[k * 12 + 7] <= 22;
  const key = k => (isFrame(k) ? 'F' + d0[k * 12 + 11] : 'B');
  for (let t = 0; t < I.length; t += 3) {
    const v = [I[t], I[t + 1], I[t + 2]];
    const ks = v.map(key);
    if (ks[0] === ks[1] && ks[1] === ks[2]) { idx[t] = v[0]; idx[t + 1] = v[1]; idx[t + 2] = v[2]; continue; }
    const rep = v[0];
    let piece = d0[rep * 12 + 7], seg = d0[rep * 12 + 11];
    if (isFrame(rep)) {
      const cx = v.reduce((a, k) => a + d0[k * 12], 0), cy = v.reduce((a, k) => a + d0[k * 12 + 1], 0);
      let ang = Math.atan2(cy, cx); if (ang < 0) ang += TAU;
      seg = Math.floor(ang / TAU * N) % N;
    }
    for (let j = 0; j < 3; j++) {
      const copy = Array.from(d0.subarray(v[j] * 12, v[j] * 12 + 12));
      copy[7] = piece; copy[11] = seg; extra.push(...copy); idx[t + j] = nv++;
    }
  }
  const d = new Float32Array(d0.length + extra.length); d.set(d0); d.set(extra, d0.length);
  portal?.vb.destroy();
  portal = { vb: vbOf(d), main: ibOf(idx), data: d, idx };
  pinfo = b;
}
// the scan platform's hands (a distance texture) and its mesh (scan.bin: tools/scan_to_bin.py from its FBX)
async function loadHands() {
  const bmp = await createImageBitmap(await (await fetch('./scan_hands.png')).blob(), { colorSpaceConversion: 'none' });
  const t = device.createTexture({ size: [bmp.width, bmp.height], format: 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.RENDER_ATTACHMENT });
  device.queue.copyExternalImageToTexture({ source: bmp }, { texture: t }, [bmp.width, bmp.height]);
  return t;
}
let scanMesh = null, almaMesh = null;
async function loadScene() {
  const f = new Float32Array(await (await fetch('./scan.bin')).arrayBuffer());
  const n = f.length / 10, d = new Float32Array(n * 12), I = new Uint32Array(n);
  for (let v = 0; v < n; v++) {
    const o = v * 10, w = v * 12;
    d.set(f.subarray(o, o + 6), w);
    d[w + 6] = 1; d[w + 7] = 12; d[w + 8] = f[o + 8]; d[w + 9] = f[o + 9]; d[w + 10] = f[o + 6]; d[w + 11] = f[o + 7];
    I[v] = v;
  }
  scanMesh = { vb: vbOf(d), main: ibOf(I) };
  // Alma: a unit sphere (the shader gives her the skin)
  const NA = 160, MA = 96, av = [], ai = [];
  for (let i = 0; i <= MA; i++) for (let j = 0; j <= NA; j++) {
    const th = Math.PI * i / MA, ph = 2 * Math.PI * j / NA;
    const x = Math.sin(th) * Math.cos(ph), y = Math.cos(th), z = Math.sin(th) * Math.sin(ph);
    av.push(x, y, z, x, y, z, 1, 13, 0, 1, 0, 0);
  }
  for (let i = 0; i < MA; i++) for (let j = 0; j < NA; j++) { const a = i * (NA + 1) + j, b = a + 1, c2 = a + NA + 1, e = c2 + 1; ai.push(a, c2, b, b, c2, e); }
  almaMesh = { vb: vbOf(new Float32Array(av)), main: ibOf(new Uint32Array(ai)) };
}
// Alma's look: Beltrán's preset of 21-11 (web/alma-lab/presets/alma-lab-settings_Beltran_2026-11-21.json), linear colors
const ALMA = { shapeAmp: 0.12, shapeFreq: 2.2, shapeSpeed: 0.55, detail: 0.73, lightAz: -69, lightEl: 28, wrap: 0.25,
  midPos: 0.55, termPos: 0.3, termWidth: 0.15, termStr: 0.45, rimPow: 4.05, rimStr: 0.32, ambAmt: 0.12, floatAmt: 0.032, floatSpeed: 0.32,
  cols: [[0.6654, 0.7758, 1], [0.2747, 0.4342, 0.855], [0.0762, 0.1022, 0.5841], [0.2582, 0.2016, 0.8714], [0.7157, 0.8308, 1], [0.6584, 0.7758, 1], [0.1878, 0.227, 0.6308]] };
// the scan platform's colors (piezas.json, sRGB -> linear) and its distances
const hexLin = h => [1, 3, 5].map(i => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
const SCAN = { tilt: 18.5, trayD: 1.908, dFoot: 2.008, cols: ['#F4F2EE', '#EFECE7', '#4A4744', '#B9CBE6', '#E7ECF6', '#C8D2EA', '#8A90A8', '#B9CDFF'].map(hexLin) };
async function loadBase() {
  const info = await (await fetch('./base.json')).json();
  const bin = await (await fetch('./base.bin')).arrayBuffer();
  const V = new Float32Array(bin, 0, info.nv * 6), I = new Uint32Array(bin, info.nv * 24, info.ni);
  const d = new Float32Array(info.nv * 12);
  for (let v = 0; v < info.nv; v++) {
    d.set(V.subarray(v * 6, v * 6 + 6), v * 12);
    d[v * 12 + 6] = 1; d[v * 12 + 7] = 10;
  }
  baseClassic = { vb: vbOf(d), main: ibOf(I) };
  const b = buildBase();
  baseLayers = { vb: vbOf(b.data), main: ibOf(b.idx) };
  base = baseLayers;
}
let rebuildH = 0;
const scheduleRebuild = () => { clearTimeout(rebuildH); rebuildH = setTimeout(rebuildRoom, 80); };
function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.max(2, Math.floor(canvas.clientWidth * dpr)), h = Math.max(2, Math.floor(canvas.clientHeight * dpr));
  if (canvas.width === w && canvas.height === h && msaaTex) return;
  canvas.width = w; canvas.height = h;
  msaaTex?.destroy(); depthTex?.destroy();
  msaaTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format, usage: GPUTextureUsage.RENDER_ATTACHMENT });
  depthTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format: 'depth24plus', usage: GPUTextureUsage.RENDER_ATTACHMENT });
}

// ---------------------------------------------------------------- camera: first person (you are seated, the director carries you)
const VIEWS = {
  over: { pos: [4.3, 3.0, 4.3], yaw: 225, pitch: -14 },
  door: { pos: [0, 1.6, 6.6], yaw: 180, pitch: -4 },
  back: { pos: [0.6, 1.5, -2.4], yaw: 8, pitch: -3 },
};
// outside: aimed from a position at a target (relative to the entrance)
function aim(pos, tg) { const d = V3.sub(tg, pos); return { pos, yaw: Math.atan2(d[0], d[2]) * 180 / Math.PI, pitch: Math.atan2(d[1], Math.hypot(d[0], d[2])) * 180 / Math.PI }; }
const OUT = {
  outFar: () => { const f = entranceFrame(P); return aim([f.L * 0.35, 1.65, f.zF + 17], [f.L * 0.42, f.cy, f.zF]); },
  outNear: () => { const f = entranceFrame(P); return aim([-1.6, 1.6, f.zF + 7.2], [f.L * 0.45, f.cy - 0.1, f.zF]); },
  out34: () => { const f = entranceFrame(P); return aim([f.L + 3.2, 1.25, f.zF + 5.6], [f.L * 0.25, f.cy, f.zF - 0.2]); },
  outThresh: () => { const f = entranceFrame(P); return aim([0, 1.55, f.zF + 2.4], [0, 1.5, 0]); },
};
for (const k of Object.keys(OUT)) Object.defineProperty(VIEWS, k, { get: OUT[k], enumerable: true });
// the seat and the look up: where the visitor's eyes are (the knob 'Your eyes')
Object.defineProperty(VIEWS, 'seat', { get: () => ({ pos: [0, P.eyeH ?? 1.2, P.seatZ ?? 2.6], yaw: 180, pitch: 2 }), enumerable: true });
Object.defineProperty(VIEWS, 'up', { get: () => ({ pos: [0, P.eyeH ?? 1.2, P.seatZ ?? 2.6], yaw: 180, pitch: 62 }), enumerable: true });
const DOOR = { s: 0, dir: 0, slide() { const t = this.s; const e = t * t * (3 - 2 * t); return e * (2 * P.doorR + 0.35); } };
const ARRIVE = { on: false, t: 0 };
const cam = { ...JSON.parse(JSON.stringify(VIEWS.seat)) }, goal = JSON.parse(JSON.stringify(VIEWS.seat));
const fwd = (yaw, pitch) => { const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return [Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)]; };
// fly like the Unreal viewport: W A S D (arrows) move along the view, Q E down / up, right button + mouse to look,
// wheel with the right button held = speed, Shift = 3x. Look is immediate; the movement eases in and out.
const FLY = { keys: new Set(), speed: 2, vel: [0, 0, 0] };
const flyKeys = { KeyW: 1, KeyA: 1, KeyS: 1, KeyD: 1, KeyQ: 1, KeyE: 1, ArrowUp: 1, ArrowDown: 1, ArrowLeft: 1, ArrowRight: 1, PageUp: 1, PageDown: 1, ShiftLeft: 1, ShiftRight: 1 };
function flyStep(dt) {
  const h = c => FLY.keys.has(c) ? 1 : 0;
  const f = Math.min(1, h('KeyW') + h('ArrowUp')) - Math.min(1, h('KeyS') + h('ArrowDown'));
  const r = Math.min(1, h('KeyD') + h('ArrowRight')) - Math.min(1, h('KeyA') + h('ArrowLeft'));
  const u = Math.min(1, h('KeyE') + h('PageUp')) - Math.min(1, h('KeyQ') + h('PageDown'));
  const sp = FLY.speed * (h('ShiftLeft') || h('ShiftRight') ? 3 : 1);
  const F = fwd(cam.yaw, cam.pitch), R = V3.norm(V3.cross(F, [0, 1, 0]));
  const k = 1 - Math.exp(-dt * 12);
  for (let i = 0; i < 3; i++) FLY.vel[i] += ((F[i] * f + R[i] * r + (i === 1 ? u : 0)) * sp - FLY.vel[i]) * k;
  if (f || r || u) { if (WALK.on || ARRIVE.on) { WALK.on = false; ARRIVE.on = false; } clearViewButtons(); }
  if (Math.hypot(...FLY.vel) < 1e-4) return;
  for (let i = 0; i < 3; i++) { const d = FLY.vel[i] * dt; cam.pos[i] += d; goal.pos[i] += d; }
}
function clearViewButtons() { document.querySelectorAll('#views button.on').forEach(b => b.classList.remove('on')); }
function showSpeed() { const e = document.getElementById('flySpeed'); if (e) e.textContent = FLY.speed.toFixed(FLY.speed < 1 ? 2 : 1) + ' m/s'; }
function setView(k) { WALK.on = false; Object.assign(goal, JSON.parse(JSON.stringify(VIEWS[k]))); document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b.dataset.v === k)); }

// ---------------------------------------------------------------- the moment: the base, the portal, the walk
const BASE = { s: 0, dir: 1 }, PORT = { t: -1, dir: 0 }, WALK = { on: false, t: 0, from: null };
const portalPos = () => [P.pX || 0, P.pY, -P.pDist];
const portalAxis = () => { const a = (P.pYaw || 0) * Math.PI / 180; return [-Math.sin(a), 0, -Math.cos(a)]; };   // into the portal
function portalProgress() {
  // it is born at its center and grows into itself: the ring opens out of a point, its pieces unfolding like an iris
  // (each a hair after the one before, around), the bowl grows inside it a moment later and, at the end, deepens
  // into the hollow while its light comes up
  const N = Math.max(1, Math.round(PP.pieces)), T = P.portalTime;
  const u = PORT.t / T;
  const seg = [];
  for (let k = 0; k < 12; k++) seg.push(k < N ? clamp01((u - 0.06 * k / N) / 0.74) : 0);
  const bowl = clamp01((u - 0.1) / 0.74);
  return { seg, bowl };
}

// ---------------------------------------------------------------- draw
function put(name, vals, idx = 0) { inst.data.set(vals, layout.off[name] + idx * 4); }
let last = performance.now(), fpsN = 0, fpsT = 0, time = 0, paused = false;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  fpsN++; fpsT += dt; if (fpsT > 0.5) { $('fps').textContent = Math.round(fpsN / fpsT) + ' fps'; fpsN = 0; fpsT = 0; }
  if (XR.session) { requestAnimationFrame(frame); return; }     // the headset drives the frames
  if (!paused) tick(dt);
  render();
  gzDraw();
  requestAnimationFrame(frame);
}
function tick(dt) {
  time += dt;
  BASE.s = clamp01(BASE.s + dt / P.baseTime * BASE.dir);
  DOOR.s = clamp01(DOOR.s + dt / P.doorTime * DOOR.dir);
  if (ARRIVE.on) {
    // arriving: from far away to the threshold; the door opens on the way
    ARRIVE.t += dt;
    const T = 9, e = clamp01(ARRIVE.t / T), s = e * e * (3 - 2 * e);
    const a = VIEWS.outFar, b = VIEWS.outThresh;
    goal.pos = V3.lerp(a.pos, b.pos, s); goal.yaw = a.yaw + (b.yaw - a.yaw) * s; goal.pitch = a.pitch + (b.pitch - a.pitch) * s;
    Object.assign(cam, JSON.parse(JSON.stringify(goal)));
    if (e > 0.45 && DOOR.dir <= 0) DOOR.dir = 1;
    if (ARRIVE.t > T + 0.5) ARRIVE.on = false;
  }
  if (PORT.dir !== 0) { PORT.t = Math.max(-1e-3, Math.min(P.portalTime, PORT.t + dt * PORT.dir * (PORT.dir < 0 ? 1.25 : 1))); if (PORT.t <= 0 && PORT.dir < 0) { PORT.dir = 0; PORT.t = -1; } }
  if (WALK.on) { WALK.t += dt; if (WALK.t > P.enterTime + 1.6) { WALK.on = false; WALK.t = 0; Object.assign(goal, JSON.parse(JSON.stringify(VIEWS.seat))); Object.assign(cam, JSON.parse(JSON.stringify(VIEWS.seat))); } }
  flyStep(dt);
  const k = 1 - Math.exp(-dt * 6);
  for (let i = 0; i < 3; i++) cam.pos[i] += (goal.pos[i] - cam.pos[i]) * k;
  cam.yaw += (goal.yaw - cam.yaw) * k; cam.pitch += (goal.pitch - cam.pitch) * k;
}
function camera() {
  let eye = cam.pos, f = fwd(cam.yaw, cam.pitch);
  if (WALK.on && WALK.from) {
    const e = clamp01(WALK.t / P.enterTime), s = e * e * (3 - 2 * e);
    const pp = portalPos(), ax = portalAxis(), end = V3.add(pp, V3.scale(ax, PP.throat + PP.bowlDepth - 0.2));
    eye = V3.lerp(WALK.from, end, s);
    f = V3.norm(V3.lerp(fwd(cam.yaw, cam.pitch), portalAxis(), smooth(0, 0.4, e)));
  }
  const v = lookAt(eye, V3.add(eye, f), [0, 1, 0]);
  const right = V3.norm(V3.cross(f, [0, 1, 0])), up = V3.cross(right, f);
  return { eye, right, up, vp: mul4(perspective(P.fov * Math.PI / 180, canvas.width / canvas.height, 0.02, 80), v) };
}
function render(xv) {
  if (!room || !base || !portal) return;
  if (!xv) resize();
  const cb = xv || camera();
  put('viewProj', cb.vp); put('cam', [...cb.eye, time]);
  put('camR', [...cb.right, 0]); put('camU', [...cb.up, 0]);
  put('screen', xv ? [xv.w, xv.h, xv.focal, 0] : [canvas.width, canvas.height, canvas.height / 2 / Math.tan(P.fov * Math.PI / 360), 0]);
  put('mote', [P.moteAlpha, P.moteSize * 0.01, P.moteSpeed, P.moteRise]); put('mote2', [P.beamGlow, P.bokeh, 0, 0]);
  put('haze', [P.haze, P.hazeDist, 0, 0]);
  const ef = entranceFrame(P);
  const titleH = P.titleSize / 0.21, titleW = titleH * 4;
  put('ent', [ef.zF, DOOR.slide(), ef.L, ef.Rp]); put('ent2', [ef.DR, ef.cy, P.entPieces, P.entPlates]);
  put('ent3', [ef.Rp + P.titleGap, ef.cy + 0.53 * titleH, titleW, titleH]); put('ent4', [P.titleStr, P.poolI, P.poolSpread, P.extKey]);
  put('col3', [...P.cTitle, 1], 0); put('col3', [...P.cGround, 1], 1);
  const ri = roomInfo;
  // the base's baked loop: the plate's tilt goes around once, the ring turns back one piece, six breaths
  {
    const L = Math.max(5, P.baseLoop), ph = (P.baseMove ? time : 6) / L, N = Math.max(3, Math.round(P.basePieces));
    const tilt = P.baseTilt * Math.PI / 180, br = P.baseBreath * 0.0005 * (1 - Math.cos(2 * Math.PI * 6 * ph));
    put('baseA', [-(2 * Math.PI / N) * ph, tilt, 2 * Math.PI * ph, plateY0(tilt, br)]);
    put('baseB', [N, P.baseTwist * Math.PI / 180, P.baseJoint * 0.0005, BDIM.Rn]);
    put('baseC', [BDIM.Rp, BDIM.rJ, P.baseDesign === 'classic' ? 0 : 1, BDIM.R]);
    base = P.baseDesign === 'classic' ? baseClassic : baseLayers;
  }
  {
    const az = ALMA.lightAz * Math.PI / 180, el = ALMA.lightEl * Math.PI / 180;
    put('alma', [P.almaX || 0, P.almaY + ALMA.floatAmt * Math.sin(time * ALMA.floatSpeed * 2 * Math.PI * 0.25), -(P.almaZ || 0), P.almaSize / 2]);
    put('almaS', [ALMA.shapeAmp, ALMA.shapeFreq, time * ALMA.shapeSpeed, ALMA.detail]);
    put('almaL', [Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az), ALMA.wrap]);
    put('almaR', [ALMA.midPos, ALMA.termPos, ALMA.termWidth, ALMA.termStr]);
    put('almaR2', [ALMA.rimPow, ALMA.rimStr, ALMA.ambAmt, 0]);
    ALMA.cols.forEach((col, k) => put('almaC', [...col, 1], k));
    put('scanP', [P.scanX || 0, P.scanY, VIEWS.seat.pos[2] - P.scanD, (P.scanTilt ?? SCAN.tilt) * Math.PI / 180]);
    put('scan2', [(P.scanYaw || 0) * Math.PI / 180, SCAN.trayD, SCAN.dFoot, 0]);
    SCAN.cols.forEach((col, k) => put('scanC', [...col, 1], k));
  }
  put('room', [P.roomR, ri.oc.top, ri.oc.rIn, ri.oc.Rc]); put('room2', [P.doorR, P.doorY, P.doorMargin, 'ABCD'.indexOf(P.ver)]);
  put('merid', [P.mFloor, P.mWall, P.mVault, P.floorStart]); put('mer2', [P.stagger ? 1 : 0, ri.rings.length, ri.glows.length, P.plateVar]);
  put('jnt', [P.jointW * 0.0005, P.jointStr, 0, 0]);
  const rg = new Float32Array(32); rg.set(ri.rings.slice(0, 32));
  for (let k = 0; k < 8; k++) put('rings', rg.subarray(k * 4, k * 4 + 4), k);
  for (let k = 0; k < 9; k++) put('ringN', ri.ringN.subarray(k * 4, k * 4 + 4), k);
  put('plate', [P.plateMode ? 1 : 0, P.plateGap * 0.005, P.plateRad, P.gapFill]);
  put('glows', [...ri.glows, 0, 0, 0, 0].slice(0, 4)); put('glowP', [P.wash ?? 0, P.washSpread ?? 0.5, P.glowI ?? 1, 0]);   // (light lines: only version D had them)
  put('light', [P.amb, P.skyGain, P.pool, P.beamA]); put('vol', [P.aoStr, P.hemiStr, P.baseShadow, 0]);
  ['cFloor', 'cWall', 'cVault', 'cRim', 'cReveal', 'cGlass', 'cSky', 'cBeam', 'cJoint', 'shadeTint', 'cBase', 'bgCol'].forEach((k, i) => put('col', [...P[k], 1], i));
  ['cCara', 'cCanto', 'cEspalda', 'cGarganta'].forEach((k, i) => put('col', [...PP[k], 1], 12 + i));
  put('col2', [...PP.cCuenco, 1], 0); put('col2', [...PP.cCuencoRim, 1], 1); put('col2', [...PP.cGlow, 1], 2); put('col2', [...PP.cJunta, 1], 3);
  put('col2', [...P.cSetIn, 1], 4); put('col2', [...(P.cGlowLine || [1, 1, 1]), 1], 5); put('col2', [...P.cMote, 1], 6); put('col2', [...P.cHaze, 1], 7);
  const pr = portalProgress();
  const e = WALK.on ? clamp01(WALK.t / P.enterTime) : 0;
  const glow = PP.glowRest * pr.bowl + (PP.glowMax - PP.glowRest) * smooth(0.25, 0.9, e);
  const fade = WALK.on ? (WALK.t <= P.enterTime ? smooth(P.fadeStart, 1, e) : 1 - smooth(P.enterTime + 1.0, P.enterTime + 1.6, WALK.t)) : 0;
  put('anim', [BASE.s, PORT.t < 0 ? 0 : pr.bowl, glow, fade]);
  const pp = portalPos();
  put('portal', [pp[0], pp[1], pp[2], Math.max(1, Math.round(PP.pieces))]); put('portal2', [(P.pYaw || 0) * Math.PI / 180, 0, 0, 0]);
  put('room3', [P.ver === 'B' && P.benchH > 0.05 ? P.benchH : 0, ri.benchLineS ?? -1, 0, 0]);
  const sg = PORT.t < 0 ? new Array(12).fill(0) : pr.seg;
  for (let i = 0; i < 3; i++) put('pseg', sg.slice(i * 4, i * 4 + 4), i);
  put('pgeo', [pinfo.ra, PP.diam / 2, PP.width, -PP.jointZ]);
  put('pbowl', [PP.bowlPow, PP.bowlGraze, PP.cutW * 0.0005, PP.jointW * 0.0005]);
  device.queue.writeBuffer(inst.buf, 0, inst.data);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: (xv ? xv.msaa : msaaTex).createView(), resolveTarget: (xv ? xv.resolve : ctx.getCurrentTexture()).createView(), loadOp: 'clear', storeOp: 'discard', clearValue: [0, 0, 0, 1] }],
    depthStencilAttachment: { view: (xv ? xv.depth : depthTex).createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
  });
  pass.setBindGroup(0, inst.bind);
  pass.setPipeline(pipes.bg); pass.draw(3);
  pass.setPipeline(pipes.main);
  pass.setVertexBuffer(0, room.vb); pass.setIndexBuffer(room.main.ib, 'uint32'); pass.drawIndexed(room.main.count);
  if (BASE.s > 0.001) { pass.setVertexBuffer(0, base.vb); pass.setIndexBuffer(base.main.ib, 'uint32'); pass.drawIndexed(base.main.count); }
  if (scanMesh && P.showScan) { pass.setVertexBuffer(0, scanMesh.vb); pass.setIndexBuffer(scanMesh.main.ib, 'uint32'); pass.drawIndexed(scanMesh.main.count); }
  if (almaMesh && P.showAlma) { pass.setVertexBuffer(0, almaMesh.vb); pass.setIndexBuffer(almaMesh.main.ib, 'uint32'); pass.drawIndexed(almaMesh.main.count); }
  if (PORT.t >= 0) { pass.setVertexBuffer(0, portal.vb); pass.setIndexBuffer(portal.main.ib, 'uint32'); pass.drawIndexed(portal.main.count); }
  if (ent && P.entOn) { pass.setVertexBuffer(0, ent.vb); pass.setIndexBuffer(ent.main.ib, 'uint32'); pass.drawIndexed(ent.main.count); }
  pass.setPipeline(pipes.glass); pass.setVertexBuffer(0, room.vb); pass.setIndexBuffer(room.glass.ib, 'uint32'); pass.drawIndexed(room.glass.count);
  pass.setPipeline(pipes.beam); pass.setIndexBuffer(room.beam.ib, 'uint32'); pass.drawIndexed(room.beam.count);
  if (motes && motes.count > 0) { pass.setPipeline(pipes.mote); pass.setVertexBuffer(0, motes.vb); pass.draw(6, motes.count); }
  if (fade > 0.001) { pass.setPipeline(pipes.fade); pass.draw(3); }
  pass.end();
  device.queue.submit([enc.finish()]);
}


// ---------------------------------------------------------------- WebXR: the hall in a headset (PC VR: Quest Link / Air Link /
// SteamVR as the OpenXR runtime, in Chrome or Edge on this computer). Each eye is drawn with WebGPU (the same render),
// the two eyes go into one canvas, and WebGL hands it to the headset's layer. You stand where the lab's camera is,
// turned like it; W A S D still move you, and the controllers too (left stick: walk, right stick: turn 30°).
const XR = { session: null };
const toastLong = (msg, ms) => { toast(msg); const t = document.getElementById('toast'); if (t) { clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('on'), ms); } };
const m4T = (x, y, z) => { const m = new Float32Array(16); m[0] = m[5] = m[10] = m[15] = 1; m[12] = x; m[13] = y; m[14] = z; return m; };
const m4Ry = a => { const m = new Float32Array(16), c = Math.cos(a), s = Math.sin(a); m[0] = c; m[2] = -s; m[5] = 1; m[8] = s; m[10] = c; m[15] = 1; return m; };
function xrOrigin() {                       // the headset's space -> the hall: at the camera's place, turned to its heading
  const a = cam.yaw * Math.PI / 180 + Math.PI, y = (P.eyeH ?? 1.2) - (XR.headY0 ?? (XR.floor ? 1.2 : 0));
  return { O: mul4(m4T(cam.pos[0], y, cam.pos[2]), m4Ry(a)), Oi: mul4(m4Ry(-a), m4T(-cam.pos[0], -y, -cam.pos[2])) };
}
async function xrSupported() { try { return !!(navigator.xr && await navigator.xr.isSessionSupported('immersive-vr')); } catch (e) { return false; } }
function xrFail(where, e) {
  const msg = (e && (e.message || e.name)) || String(e);
  console.error('[XR] ' + where, e);
  toastLong('VR stopped (' + where + '): ' + msg, 6000);
  xrState('stopped (' + where + '): ' + msg);
  const s = XR.session || XR.pending; XR.session = null; XR.pending = null;
  try { s && s.end(); } catch (er) { }
  $('xrBtn').textContent = 'Enter VR';
}
async function enterXR() {
  if (XR.session || XR.pending) { try { (XR.session || XR.pending).end(); } catch (e) { } XR.session = XR.pending = null; $('xrBtn').textContent = 'Enter VR'; return; }
  if (!(await xrSupported())) { toast('No headset found (WebXR). Connect it with Link and open this page in Chrome or Edge.'); return; }
  let session;
  // where it is, on screen (the headset hides the console): asking, waiting for the headset, set up, drawing
  xrState('asking the headset…');
  XR.asked = performance.now();
  clearTimeout(XR.waitH);
  XR.waitH = setTimeout(() => { if (!XR.session && !XR.pending) xrState('the headset does not answer: is Link on (inside Link) and Meta Quest Link the OpenXR runtime?'); }, 12000);
  try { session = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor'] }); }
  catch (e) {
    xrState('did not start: ' + (e.message || e));
    const busy = /already an active/i.test(e && e.message || '');
    toastLong(busy ? 'A VR session is already open (this page or another tab, from an earlier try). Reload this page (F5) and press Enter VR again.'
      : 'The headset did not start: ' + (e.message || e), 7000);
    return;
  }
  XR.pending = session;
  xrState('session open (' + Math.round(performance.now() - XR.asked) + ' ms), setting up…');
  session.addEventListener('end', () => { if (XR.pending === session) XR.pending = null; xrState('session ended'); });
  try { await xrSetup(session); } catch (e) { xrFail('setup', e); }
}
function xrState(t) { const e = document.getElementById('xrState'); if (e) e.textContent = ' ' + t; console.info('[XR] ' + t); }
async function xrSetup(session) {
  console.info('[XR] session started');
  const glc = document.createElement('canvas');
  const gl = glc.getContext('webgl2', { xrCompatible: true, alpha: false, antialias: false, depth: false, powerPreference: 'high-performance' });
  await gl.makeXRCompatible();
  // in the headset's own browser (Quest) the GPU is a phone's: half the resolution unless asked otherwise
  const onQuest = /OculusBrowser|Quest/i.test(navigator.userAgent);
  const layer = new XRWebGLLayer(session, gl, { framebufferScaleFactor: onQuest ? Math.min(P.xrScale || 0.8, 0.55) : (P.xrScale || 0.8), antialias: false, depth: false });
  session.updateRenderState({ baseLayer: layer, depthNear: 0.02, depthFar: 80 });
  let ref;
  try { ref = await session.requestReferenceSpace('local-floor'); XR.floor = true; } catch (e) { ref = await session.requestReferenceSpace('local'); XR.floor = false; }
  // WebGL: one full-screen triangle that shows the canvas the eyes were drawn into
  const sh = (t, src) => { const o = gl.createShader(t); gl.shaderSource(o, src); gl.compileShader(o); return o; };
  const prog = gl.createProgram();
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, '#version 300 es\nout vec2 uv; void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); uv = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }'));
  gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float; in vec2 uv; uniform sampler2D t; out vec4 o; void main(){ o = texture(t, uv); }'));
  gl.linkProgram(prog);
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  // WebGPU: the canvas both eyes land in, and each eye's own targets
  const cv = document.createElement('canvas');
  cv.width = layer.framebufferWidth; cv.height = layer.framebufferHeight;
  const cx = cv.getContext('webgpu');
  cx.configure({ device, format, alphaMode: 'opaque', usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.COPY_DST });
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error('WebGL program: ' + gl.getProgramInfoLog(prog));
  Object.assign(XR, { session, gl, layer, ref, prog, tex, cv, cx, eyes: [], last: 0, turnLatch: false, warned: false, frames: 0, headY0: null });
  XR.pending = null;
  setView('seat'); Object.assign(cam, JSON.parse(JSON.stringify(goal)));   // in the headset you appear at the spawn (the seat)
  console.info('[XR] ready', layer.framebufferWidth + 'x' + layer.framebufferHeight, XR.floor ? 'local-floor' : 'local');
  session.addEventListener('end', () => { XR.session = null; $('xrBtn').textContent = 'Enter VR'; toast('Back from the headset'); });
  $('xrBtn').textContent = 'Exit VR';
  session.requestAnimationFrame(xrFrame);
}
function xrEyeTargets(i, w, h) {
  let e = XR.eyes[i];
  if (!e || e.w !== w || e.h !== h) {
    e?.msaa.destroy(); e?.depth.destroy(); e?.resolve.destroy();
    e = XR.eyes[i] = { w, h,
      msaa: device.createTexture({ size: [w, h], sampleCount: SAMPLES, format, usage: GPUTextureUsage.RENDER_ATTACHMENT }),
      depth: device.createTexture({ size: [w, h], sampleCount: SAMPLES, format: 'depth24plus', usage: GPUTextureUsage.RENDER_ATTACHMENT }),
      resolve: device.createTexture({ size: [w, h], format, usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.COPY_SRC }) };
  }
  return e;
}
function xrMove(dt, O) {                    // the controllers: left stick walks (where you look), right stick turns 30°
  for (const src of XR.session.inputSources) {
    const gp = src.gamepad; if (!gp || gp.axes.length < 2) continue;
    const sx = gp.axes.length >= 4 ? gp.axes[2] : gp.axes[0], sy = gp.axes.length >= 4 ? gp.axes[3] : gp.axes[1];
    if (src.handedness === 'left' && Math.hypot(sx, sy) > 0.15) {
      const f = V3.norm([-O[8], 0, -O[10]]), r = V3.norm([O[0], 0, O[2]]), v = 1.6 * dt;
      for (let i = 0; i < 3; i++) { const d = (r[i] * sx - f[i] * sy) * v; cam.pos[i] += d; goal.pos[i] += d; }
      WALK.on = false; ARRIVE.on = false;
    }
    if (src.handedness === 'right') {
      if (Math.abs(sx) > 0.7 && !XR.turnLatch) { const d = -Math.sign(sx) * 30; cam.yaw += d; goal.yaw += d; XR.turnLatch = true; }
      if (Math.abs(sx) < 0.3) XR.turnLatch = false;
    }
  }
}
function xrFrame(t, frame) {
  const s = XR.session; if (!s) return;
  s.requestAnimationFrame(xrFrame);
  try { xrDraw(t, frame, s); } catch (e) { xrFail('frame', e); }
}
function xrDraw(t, frame, s) {
  const dt = XR.last ? Math.min(0.05, (t - XR.last) / 1000) : 1 / 72; XR.last = t;
  if (!paused) tick(dt);
  const pose = frame.getViewerPose(XR.ref);
  if (pose && XR.headY0 == null) XR.headY0 = pose.transform.position.y;     // your real head height, once
  if (!pose || !room || !base || !portal) return;
  const layer = s.renderState.baseLayer, W = layer.framebufferWidth, H = layer.framebufferHeight;
  if (XR.cv.width !== W || XR.cv.height !== H) { XR.cv.width = W; XR.cv.height = H; }
  const { O, Oi } = xrOrigin();
  xrMove(dt, mul4(O, pose.transform.matrix));
  const target = XR.cx.getCurrentTexture();
  pose.views.forEach((view, i) => {
    const vpt = layer.getViewport(view);
    const M = mul4(O, view.transform.matrix);                       // this eye -> the hall
    const V = mul4(view.transform.inverse.matrix, Oi);
    const e = xrEyeTargets(i, vpt.width, vpt.height);
    render({ vp: mul4(view.projectionMatrix, V), eye: [M[12], M[13], M[14]], right: V3.norm([M[0], M[1], M[2]]), up: V3.norm([M[4], M[5], M[6]]),
      w: vpt.width, h: vpt.height, focal: view.projectionMatrix[5] * vpt.height / 2, msaa: e.msaa, depth: e.depth, resolve: e.resolve });
    const enc = device.createCommandEncoder();
    enc.copyTextureToTexture({ texture: e.resolve }, { texture: target, origin: [vpt.x, H - vpt.y - vpt.height] }, [vpt.width, vpt.height]);
    device.queue.submit([enc.finish()]);
  });
  const gl = XR.gl;
  gl.bindFramebuffer(gl.FRAMEBUFFER, layer.framebuffer);
  gl.viewport(0, 0, W, H);
  gl.bindTexture(gl.TEXTURE_2D, XR.tex);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, XR.cv); }
  catch (err) { if (!XR.warned) { XR.warned = true; toast('This browser cannot pass WebGPU to the headset: ' + (err.message || err)); } return; }
  gl.useProgram(XR.prog);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  if (++XR.frames === 1 || XR.frames % 120 === 0) xrState('drawing in the headset · ' + XR.frames + ' frames');
}

// ---------------------------------------------------------------- the gizmo: select Alma, the hand sensor or the portal and
// move them by hand. Click an object to select it; drag it to slide it on the floor; drag an arrow to move along that
// axis (X red, Y up green, Z blue); drag the ring to turn it (sensor, portal). Esc lets go. Everything lands in the
// panel's values (saved), so the panel and the gizmo always agree.
const GZ = { sel: null, drag: null, hover: null, el: null };
const GZOBJ = {
  head: { name: 'You (eyes)', turn: false,
    get: () => ({ p: [0, P.eyeH ?? 1.2, P.seatZ ?? 2.6], yaw: 0, r: 0.14 }),
    set: (p) => { setQuiet('eyeH', p[1], 0.6, 2.1); setQuiet('seatZ', p[2], -6, 6); } },
  alma: { name: 'Alma', turn: false,
    get: () => ({ p: [P.almaX || 0, P.almaY, -(P.almaZ || 0)], yaw: 0, r: P.almaSize / 2 }),
    set: (p) => { setQuiet('almaX', p[0], -6, 6); setQuiet('almaY', p[1], 0.3, 5); setQuiet('almaZ', -p[2], -6, 6); } },
  scan: { name: 'Hand sensor', turn: true,
    get: () => ({ p: [P.scanX || 0, P.scanY, VIEWS.seat.pos[2] - P.scanD], yaw: P.scanYaw || 0, r: 0.34 }),
    set: (p, yaw) => { setQuiet('scanX', p[0], -6, 6); setQuiet('scanY', p[1], 0.2, 2.5); setQuiet('scanD', VIEWS.seat.pos[2] - p[2], -3, 9); if (yaw != null) setQuiet('scanYaw', yaw, -180, 180, 1); } },
  portal: { name: 'Portal', turn: true,
    get: () => ({ p: portalPos(), yaw: P.pYaw || 0, r: PP.diam / 2 }),
    set: (p, yaw) => { setQuiet('pX', p[0], -6, 6); setQuiet('pY', p[1], 1.25, 4); setQuiet('pDist', -p[2], -6, 7); if (yaw != null) setQuiet('pYaw', yaw, -180, 180, 1); } },
};
function setQuiet(k, v, lo, hi, step = 0.01) { P[k] = Math.round(Math.min(hi, Math.max(lo, v)) / step) * step; }
const gzShown = k => (k === 'head' ? P.showHead : k === 'alma' ? P.showAlma : k === 'scan' ? P.showScan : P.showPortal && PORT.t >= 0);
function gzRay(ev) {                          // the mouse's ray in the hall
  const rc = canvas.getBoundingClientRect(), cb = camera(), f = V3.norm(V3.cross(cb.up, cb.right));
  const x = ((ev.clientX - rc.left) / rc.width) * 2 - 1, y = 1 - ((ev.clientY - rc.top) / rc.height) * 2;
  const th = Math.tan(P.fov * Math.PI / 360), asp = rc.width / rc.height;
  return { o: cb.eye, d: V3.norm(V3.add(f, V3.add(V3.scale(cb.right, x * th * asp), V3.scale(cb.up, y * th)))) };
}
function gzProj(p) {                          // a point of the hall on the screen (css px), or null behind
  const rc = canvas.getBoundingClientRect(), m = camera().vp;
  const x = m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], y = m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
  if (w < 0.02) return null;
  return [(x / w * 0.5 + 0.5) * rc.width, (0.5 - y / w * 0.5) * rc.height];
}
function gzPick(ev) {                         // the nearest object under the mouse
  const { o, d } = gzRay(ev);
  let best = null, bt = 1e9;
  for (const k of Object.keys(GZOBJ)) {
    if (!gzShown(k)) continue;
    const g = GZOBJ[k].get(), oc = V3.sub(g.p, o), t = V3.dot(oc, d), d2 = V3.dot(oc, oc) - t * t;
    if (t > 0 && d2 < g.r * g.r && t < bt) { bt = t; best = k; }
  }
  return best;
}
function gzHandles() {                        // the selected object's handles, on screen
  if (!GZ.sel) return null;
  const g = GZOBJ[GZ.sel].get(), c0 = gzProj(g.p); if (!c0) return null;
  const L = 0.16 * V3.len(V3.sub(g.p, camera().eye));
  const axes = [['x', [1, 0, 0], '#e8888a'], ['y', [0, 1, 0], '#8fd19e'], ['z', [0, 0, 1], '#7fb4f0']].filter(([k]) => !(GZ.sel === 'head' && k === 'x')).map(([k, a, col]) => {
    const e = gzProj(V3.add(g.p, V3.scale(a, L))); return e ? { k, a, col, e, L } : null;
  }).filter(Boolean);
  let ring = null;
  if (GZOBJ[GZ.sel].turn) {
    const R = L * 0.75, pts = [];
    for (let i = 0; i <= 64; i++) { const t = 2 * Math.PI * i / 64, q = gzProj([g.p[0] + R * Math.cos(t), g.p[1], g.p[2] + R * Math.sin(t)]); if (q) pts.push(q); }
    ring = pts;
  }
  return { g, c0, axes, ring, L };
}
function gzHitHandle(ev) {
  const H = gzHandles(); if (!H) return null;
  const rc = canvas.getBoundingClientRect(), m = [ev.clientX - rc.left, ev.clientY - rc.top];
  const segD = (a, b) => { const ab = [b[0] - a[0], b[1] - a[1]], t = Math.max(0, Math.min(1, ((m[0] - a[0]) * ab[0] + (m[1] - a[1]) * ab[1]) / (ab[0] * ab[0] + ab[1] * ab[1] + 1e-6))); return Math.hypot(a[0] + ab[0] * t - m[0], a[1] + ab[1] * t - m[1]); };
  let best = null, bd = 9;
  for (const ax of H.axes) { const d = segD(H.c0, ax.e); if (d < bd) { bd = d; best = { type: 'axis', ax }; } }
  if (H.ring) for (let i = 0; i < H.ring.length - 1; i++) { const d = segD(H.ring[i], H.ring[i + 1]); if (d < bd) { bd = d; best = { type: 'ring' }; } }
  if (!best && gzPick(ev) === GZ.sel) best = { type: 'body' };
  return best ? { ...best, H } : null;
}
function gzStart(ev) {                        // pointer down: a handle or the selected body starts a move
  if (!GZ.sel) return false;
  const h = gzHitHandle(ev); if (!h) return false;
  const g = h.H.g, rc = canvas.getBoundingClientRect();
  GZ.drag = { type: h.type, ax: h.ax, p0: [...g.p], yaw0: g.yaw, m0: [ev.clientX, ev.clientY] };
  if (h.type === 'axis') { const e = h.ax.e, c0 = h.H.c0; GZ.drag.ds = [(e[0] - c0[0]) / h.ax.L, (e[1] - c0[1]) / h.ax.L]; }
  if (h.type === 'body') { const { o, d } = gzRay(ev), t = (g.p[1] - o[1]) / (Math.abs(d[1]) > 1e-4 ? d[1] : 1e-4); const hit = V3.add(o, V3.scale(d, t)); GZ.drag.off = V3.sub(g.p, hit); }
  return true;
}
function gzMove(ev) {
  const D = GZ.drag, O = GZOBJ[GZ.sel];
  const md = [ev.clientX - D.m0[0], ev.clientY - D.m0[1]];
  if (D.type === 'axis') {
    const t = (md[0] * D.ds[0] + md[1] * D.ds[1]) / (D.ds[0] * D.ds[0] + D.ds[1] * D.ds[1] + 1e-9);
    O.set(V3.add(D.p0, V3.scale(D.ax.a, t)));
  } else if (D.type === 'body') {
    const { o, d } = gzRay(ev);
    if (Math.abs(d[1]) > 1e-3) { const t = (D.p0[1] - o[1]) / d[1]; if (t > 0) { const hit = V3.add(o, V3.scale(d, t)); O.set([hit[0] + D.off[0], D.p0[1], hit[2] + D.off[2]]); } }
  } else if (D.type === 'ring') {
    let y = D.yaw0 - md[0] * 0.5; y = ((y + 180) % 360 + 360) % 360 - 180;
    O.set(D.p0, y);
  }
}
function gzEnd() { GZ.drag = null; save(); buildPanel(); }
// where the visitor's head goes (the seat, at 'Your eyes'): a point, a dotted line down to the floor, a ring on the
// floor and the height. Only on this screen (an overlay): never in the headset.
function headMarker(x) {
  const s = VIEWS.seat.pos, H = [s[0], s[1], s[2]], F = [s[0], 0, s[2]];
  const ph = gzProj(H), pf = gzProj(F);
  const col = '229,181,103';
  if (pf) {                                       // the ring on the floor, 25 cm around the seat
    x.beginPath();
    for (let i = 0, first = true; i <= 48; i++) {
      const t = 2 * Math.PI * i / 48, q = gzProj([s[0] + 0.25 * Math.cos(t), 0.002, s[2] + 0.25 * Math.sin(t)]);
      if (!q) { first = true; continue; }
      first ? x.moveTo(q[0], q[1]) : x.lineTo(q[0], q[1]); first = false;
    }
    x.strokeStyle = `rgba(${col},0.7)`; x.lineWidth = 1.5; x.stroke();
  }
  if (ph && pf) { x.beginPath(); x.setLineDash([4, 4]); x.moveTo(pf[0], pf[1]); x.lineTo(ph[0], ph[1]); x.strokeStyle = `rgba(${col},0.8)`; x.lineWidth = 1.5; x.stroke(); x.setLineDash([]); }
  if (!ph) return;
  // the head itself: its size on screen (a head is about 20 cm wide), with the point of the eyes in the middle
  const side = gzProj([H[0] + 0.1, H[1], H[2]]), rr = side ? Math.max(5, Math.hypot(side[0] - ph[0], side[1] - ph[1])) : 8;
  x.beginPath(); x.arc(ph[0], ph[1], rr, 0, 2 * Math.PI); x.fillStyle = `rgba(${col},0.18)`; x.fill(); x.strokeStyle = `rgba(${col},0.9)`; x.lineWidth = 1.5; x.stroke();
  x.beginPath(); x.arc(ph[0], ph[1], 3.5, 0, 2 * Math.PI); x.fillStyle = '#ffffff'; x.fill();
  const lab = 'your eyes · ' + (P.eyeH ?? 1.2).toFixed(2) + ' m';
  x.font = '500 12px Inter, system-ui, sans-serif';
  const tw = x.measureText(lab).width;
  x.fillStyle = 'rgba(20,24,36,0.85)'; x.fillRect(ph[0] + rr + 8, ph[1] - 10, tw + 14, 20);
  x.fillStyle = '#f2e3c4'; x.fillText(lab, ph[0] + rr + 15, ph[1] + 4);
}
function gzDraw() {                           // the overlay: the selected object's name, its arrows and its ring
  if (!GZ.el) {
    GZ.el = document.createElement('canvas');
    Object.assign(GZ.el.style, { position: 'fixed', pointerEvents: 'none', zIndex: 5 });
    document.body.appendChild(GZ.el);
  }
  const rc = canvas.getBoundingClientRect(), dpr = devicePixelRatio || 1, el = GZ.el;
  if (el.width !== Math.round(rc.width * dpr) || el.height !== Math.round(rc.height * dpr)) { el.width = Math.round(rc.width * dpr); el.height = Math.round(rc.height * dpr); }
  Object.assign(el.style, { left: rc.left + 'px', top: rc.top + 'px', width: rc.width + 'px', height: rc.height + 'px' });
  const x = el.getContext('2d'); x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, rc.width, rc.height);
  if (P.showHead && !XR.session) headMarker(x);
  if (!GZ.sel || XR.session || !gzShown(GZ.sel)) return;
  const H = gzHandles(); if (!H) return;
  const act = GZ.drag || GZ.hover;
  x.lineCap = 'round';
  if (H.ring) {
    x.beginPath(); H.ring.forEach((q, i) => (i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1])));
    x.strokeStyle = act && act.type === 'ring' ? '#f2cf8a' : 'rgba(229,181,103,0.8)'; x.lineWidth = act && act.type === 'ring' ? 3 : 2; x.stroke();
  }
  for (const ax of H.axes) {
    const on = act && act.type === 'axis' && act.ax && act.ax.k === ax.k;
    x.beginPath(); x.moveTo(H.c0[0], H.c0[1]); x.lineTo(ax.e[0], ax.e[1]); x.strokeStyle = ax.col; x.lineWidth = on ? 4 : 2.5; x.stroke();
    x.beginPath(); x.arc(ax.e[0], ax.e[1], on ? 7 : 5.5, 0, 2 * Math.PI); x.fillStyle = ax.col; x.fill();
  }
  x.beginPath(); x.arc(H.c0[0], H.c0[1], act && act.type === 'body' ? 6 : 4.5, 0, 2 * Math.PI); x.fillStyle = '#ffffff'; x.fill();
  x.font = '500 12px Inter, system-ui, sans-serif'; x.fillStyle = 'rgba(20,24,36,0.85)';
  const g = H.g, lab = GZOBJ[GZ.sel].name + '  ' + g.p.map(v => v.toFixed(2)).join(' · ') + (GZOBJ[GZ.sel].turn ? '  ' + Math.round(g.yaw) + '°' : '');
  const tw = x.measureText(lab).width;
  x.fillRect(H.c0[0] + 12, H.c0[1] + 10, tw + 14, 20); x.fillStyle = '#e8ecf6'; x.fillText(lab, H.c0[0] + 19, H.c0[1] + 24);
}
// ---------------------------------------------------------------- UI
function setParam(k, v) { P[k] = v; save(); if (k === 'pFrameW' || k === 'pFrameT') rebuildPortal(); if (k === 'eyeH') { goal.pos[1] = v; cam.pos[1] = v; } if (k === 'seatZ' && document.querySelector('#views button.on')?.dataset.v === 'seat') setView('seat'); if (k === 'showPortal') { if (v) { if (PORT.t < 0) PORT.t = 0; PORT.dir = 1; } else PORT.dir = -1; } if (GEO_KEYS.has(k)) scheduleRebuild(); else if (MOTE_KEYS.has(k)) rebuildMotes(); if (TITLE_KEYS.has(k)) drawTitle(); }
function buildPanel() {
  buildGroups($('groups'), GROUPS, k => P[k], setParam);
  const sel = $('presetSel'); sel.innerHTML = '';
  for (const n of Object.keys(store.presets)) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function load(obj) { Object.assign(P, defaults(P.ver), obj, { ver: P.ver }); save(); buildPanel(); rebuildRoom(); }
function setVer(v) {
  store.ver = v; P = verOf(v); save(); buildPanel(); rebuildRoom();
  document.querySelectorAll('#vers button').forEach(b => b.classList.toggle('on', b.dataset.ver === v));
}
function bindUI() {
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  document.querySelectorAll('#vers button').forEach(b => b.addEventListener('click', () => setVer(b.dataset.ver)));
  $('baseIn').addEventListener('click', () => { BASE.dir = 1; });
  $('baseOut').addEventListener('click', () => { BASE.dir = -1; });
  $('portalIn').addEventListener('click', () => { if (PORT.t < 0) PORT.t = 0; PORT.dir = 1; });
  $('portalOut').addEventListener('click', () => { PORT.dir = -1; });
  $('doorOpen').addEventListener('click', () => { DOOR.dir = 1; });
  $('doorClose').addEventListener('click', () => { DOOR.dir = -1; });
  $('arrive').addEventListener('click', () => { DOOR.s = 0; DOOR.dir = 0; ARRIVE.on = true; ARRIVE.t = 0; WALK.on = false; });
  $('xrBtn').addEventListener('click', enterXR);
  device.addEventListener?.('uncapturederror', ev => { console.error('[GPU]', ev.error && ev.error.message); if (XR.session && !XR.gpuWarned) { XR.gpuWarned = true; toastLong('GPU error in VR: ' + (ev.error && ev.error.message), 7000); } });
  xrSupported().then(ok => { $('xrBtn').title = ok ? 'Put on the headset (Link / Air Link) and press' : 'No headset found yet: connect it with Link, then reload'; if (!ok) $('xrBtn').classList.add('dim'); });
  $('walkIn').addEventListener('click', () => { if (PORT.t < 0) { PORT.t = P.portalTime; } WALK.on = true; WALK.t = 0; WALK.from = [...cam.pos]; });
  $('presetSave').addEventListener('click', () => { const n = prompt('Preset name'); if (!n) return; store.presets[n] = JSON.parse(JSON.stringify(P)); save(); buildPanel(); $('presetSel').value = n; toast('Saved: ' + n); });
  $('presetLoad').addEventListener('click', () => { const n = $('presetSel').value; if (n && store.presets[n]) { load(store.presets[n]); toast('Loaded: ' + n); } });
  $('presetDel').addEventListener('click', () => { const n = $('presetSel').value; if (n && confirm('Delete ' + n + '?')) { delete store.presets[n]; save(); buildPanel(); } });
  $('resetAll').addEventListener('click', () => { if (confirm('Back to the defaults of this version?')) load({}); });
  $('exportAll').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ nombre: 'HallLab', guardado: new Date().toISOString(), version: P.ver, P, todas: store.V, portal: PP }, null, 1)], { type: 'application/json' });
    const a = el('a'); a.href = URL.createObjectURL(blob); a.download = 'hall-lab.json'; a.click();
  });
  let drag = null;
  canvas.addEventListener('contextmenu', ev => ev.preventDefault());
  canvas.addEventListener('pointerdown', ev => {
    if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur();   // the keys fly, not the panel
    canvas.setPointerCapture(ev.pointerId);
    if (ev.button === 0 && gzStart(ev)) return;                        // a handle or the selected object: move it
    drag = { x: ev.clientX, y: ev.clientY, b: ev.button, x0: ev.clientX, y0: ev.clientY };
  });
  canvas.addEventListener('pointermove', ev => {
    if (GZ.drag) { gzMove(ev); return; }
    if (!drag) { const h = GZ.sel ? gzHitHandle(ev) : null; GZ.hover = h; canvas.style.cursor = h ? (h.type === 'body' ? 'move' : 'grab') : ''; return; }
    const dy = (ev.clientX - drag.x) * 0.2, dp = (ev.clientY - drag.y) * 0.2;
    goal.yaw -= dy; goal.pitch = Math.max(-80, Math.min(85, goal.pitch - dp));
    cam.yaw = goal.yaw; cam.pitch = goal.pitch;
    drag.x = ev.clientX; drag.y = ev.clientY;
    clearViewButtons();
  });
  const up = ev => {
    if (GZ.drag) { gzEnd(); return; }
    if (drag && ev && ev.type === 'pointerup' && drag.b === 0 && Math.hypot(ev.clientX - drag.x0, ev.clientY - drag.y0) < 5) GZ.sel = gzPick(ev);   // a click selects (or lets go)
    drag = null;
  };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', ev => {
    ev.preventDefault();
    if (drag && drag.b === 2) {                 // Unreal: right button + wheel = camera speed
      FLY.speed = Math.max(0.25, Math.min(20, FLY.speed * (ev.deltaY < 0 ? 1.25 : 0.8))); showSpeed(); return;
    }
    const f = fwd(goal.yaw, goal.pitch), s = -ev.deltaY * 0.004;
    for (let i = 0; i < 3; i++) goal.pos[i] += f[i] * s;
  }, { passive: false });
  // a text field keeps its keys; a fader or a toggle keeps only the arrows and Page keys (the letters still fly)
  const typing = (t, code) => {
    if (!t) return false;
    if (t.tagName === 'INPUT' && /^(range|checkbox|color|button)$/.test(t.type)) return !/^Key|^Shift/.test(code);
    return t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable;
  };
  window.addEventListener('keydown', ev => { if (ev.code === 'Escape') { GZ.sel = null; GZ.drag = null; } });
  window.addEventListener('keydown', ev => {
    if (!flyKeys[ev.code] || typing(ev.target, ev.code) || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    ev.preventDefault(); FLY.keys.add(ev.code);
  });
  window.addEventListener('keyup', ev => { FLY.keys.delete(ev.code); });
  window.addEventListener('blur', () => FLY.keys.clear());
  showSpeed();
  window.addEventListener('storage', ev => { if (ev.key === 'portalLab.v1') { try { PP = { ...portalDefaults(), ...JSON.parse(ev.newValue).P }; rebuildPortal(); } catch (e) { } } });
}

// the package for Unreal: everything the Blender script needs, exactly as the lab builds it
async function exportPackage(name = 'hall3_export.json', portalCols = 128) {
  const keepCols = PP.cols; PP.cols = portalCols; rebuildPortal();          // a lighter portal for Quest
  const r = roomInfo, pp = portalPos();
  const out = {
    P, PP, portalPos: pp, entFrame: entranceFrame(P),
    room: { strips: r.strips, rings: r.rings, ringN: Array.from(r.ringN), ringR: r.ringR, ringSkip: r.ringSkip, oc: r.oc },
    entrance: { data: Array.from(ent.data), idx: Array.from(ent.idx), frame: ent.frame },
    portal: { data: Array.from(portal.data), idx: Array.from(portal.idx), ra: pinfo.ra, R: pinfo.R, r0: pinfo.r0, zr: pinfo.zr, D: pinfo.D },
    benchLineS: r.benchLineS,
    frame: (() => {                     // the door's frame (the room's vertices with s = -10): positions, normals, pieces
      const d = r.data, I = r.idx, keep = new Map(), pos = [], nrm = [], pc = [], idx = [];
      const isF = v => d[v * 12 + 8] < -5;
      for (let t = 0; t < I.length; t += 3) {
        const a = I[t], b2 = I[t + 1], c2 = I[t + 2];
        if (!(isF(a) && isF(b2) && isF(c2))) continue;
        for (const v of [a, b2, c2]) {
          if (!keep.has(v)) { keep.set(v, pos.length / 3); pos.push(d[v * 12], d[v * 12 + 1], d[v * 12 + 2]); nrm.push(d[v * 12 + 3], d[v * 12 + 4], d[v * 12 + 5]); pc.push(d[v * 12 + 7]); }
          idx.push(keep.get(v));
        }
      }
      return { pos, nrm, piece: pc, idx };
    })(),
    base: (() => {                      // the new base (layers): its mesh, its sizes and its loop
      const b = buildBase(), tilt = P.baseTilt * Math.PI / 180;
      return { data: Array.from(b.data), idx: Array.from(b.idx), dims: BDIM, plateY0: plateY0(tilt, 0),
        loop: P.baseLoop, tilt: P.baseTilt, pieces: Math.max(3, Math.round(P.basePieces)), twist: P.baseTwist, breath: P.baseBreath, joint: P.baseJoint };
    })(),
    place: {                            // where things are in the hall (lab meters)
      seat: VIEWS.seat.pos, alma: [P.almaX || 0, P.almaY, -(P.almaZ || 0)], almaSize: P.almaSize,
      scan: [P.scanX || 0, P.scanY, VIEWS.seat.pos[2] - P.scanD], scanYaw: P.scanYaw || 0, scanTilt: P.scanTilt ?? 18.5,
      portal: pp, portalYaw: P.pYaw || 0,
    },
  };
  const txt = JSON.stringify(out);
  PP.cols = keepCols; rebuildPortal();
  const b64 = btoa(unescape(encodeURIComponent(txt)));
  const res = await fetch('http://127.0.0.1:8790/save?name=' + name, { method: 'POST', body: 'data:application/json;base64,' + b64 });
  return res.status + ' ' + txt.length;
}
window.__hall = { GZ, gzDraw, get P() { return P; }, setVer, exportPackage, DOOR, ARRIVE, drawTitle, PP: () => PP, BASE, PORT, WALK, goal, cam, setView, pause: (v = true) => { paused = v; }, advance: sec => { for (let t = 0; t < sec; t += 1 / 60) tick(1 / 60); render(); } };
(async () => {
  try {
    await initGPU(); rebuildRoom(); rebuildPortal(); await loadBase(); await loadScene(); await drawTitle();
    buildPanel(); bindUI(); setView(qs.get('view') || 'seat'); setVer(store.ver);
    Object.assign(cam, JSON.parse(JSON.stringify(goal)));
    BASE.s = 1;
    if (P.showPortal) { PORT.t = P.portalTime; PORT.dir = 0; }
    requestAnimationFrame(frame);
    RLOG('ready ' + canvas.width + 'x' + canvas.height + ' gpu ' + (device && device.adapterInfo ? device.adapterInfo.vendor + ' ' + device.adapterInfo.architecture : '?'));
    device.addEventListener?.('uncapturederror', ev => RLOG('gpu error: ' + (ev.error && ev.error.message)));
    device.lost?.then(i => RLOG('gpu lost: ' + i.reason + ' ' + i.message));
    setTimeout(() => RLOG('after 4 s: ' + $('fps').textContent + ' · ' + $('info').textContent.slice(0, 120)), 4000);
  } catch (e) { fail(String(e && e.message || e)); console.error(e); }
})();
