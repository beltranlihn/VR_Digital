// main.js — HUD Lab: the HUD and the loose container rebuilt with care (gen_hud4.py), shown with the SAME meshes and
// the SAME unlit material that go to Unreal. No lights: the volume is the pieces + the baked occlusion.
// Three options for the charge (A channel, B segments, C lines), in the HUD and in the loose container.
import { GROUPS, defaults, ALMA, ALMA_BLUE, ALMA_WARM } from './schema.js';
import { uniformLayout, shaderCode } from './shaders.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';

const STORE = 'hudLab.v4';
const $ = id => document.getElementById(id);
const qs = new URLSearchParams(location.search);
let store = { P: defaults(), presets: {}, obj: 'hud', vari: 'B' };
try { const s = JSON.parse(localStorage.getItem(STORE) || 'null'); if (s) store = { ...store, ...s, P: { ...defaults(), ...(s.P || {}) } }; } catch (e) { }
const P = store.P;
let saveH = 0;
const save = () => { clearTimeout(saveH); saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(store)); } catch (e) { } }, 300); };
if (qs.get('obj')) store.obj = qs.get('obj');
if (qs.get('opt')) store.vari = qs.get('opt');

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
  return m;
}

const canvas = $('c');
let device, ctx, format, pipes, layout, msaaTex, depthTex, inst, sph = null;
const MESHES = {};
let cur = null;
const SAMPLES = 4;
function fail(msg) { const e = $('err'); e.style.display = 'block'; e.textContent = msg; }
async function initGPU() {
  if (!navigator.gpu) throw new Error('This browser has no WebGPU. Use a recent Chrome or Edge.');
  const adapter = await navigator.gpu.requestAdapter();
  device = await adapter.requestDevice();
  ctx = canvas.getContext('webgpu'); format = navigator.gpu.getPreferredCanvasFormat();
  ctx.configure({ device, format, alphaMode: 'opaque' });
  layout = uniformLayout();
  const code = shaderCode(layout.wgsl);
  const module = device.createShaderModule({ code });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('WGSL:\n' + errs.map(m => `line ${m.lineNum}:${m.linePos} ${m.message}\n  ${code.split('\n')[m.lineNum - 1]}`).join('\n'));
  const bgl = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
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
    primitive: { topology: 'triangle-list', cullMode: o.cull || 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.nodw, depthCompare: o.bg ? 'always' : 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', [], { bg: true, nodw: true }),
    body: mk('vs_body', 'fs_body', body),
    sheet: mk('vs_body', 'fs_sheet', body, { blend: true, nodw: true }),
    alma: mk('vs_alma', 'fs_alma', [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }]),
  };
  const data = new Float32Array(layout.floats);
  const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  inst = { data, buf, bind: device.createBindGroup({ layout: bgl, entries: [{ binding: 0, resource: { buffer: buf } }] }) };
  // a dense sphere for the souls (Alma's body is displaced in the vertex shader)
  const pos = [], idx = [], NU = 128, NV = 64;
  for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) {
    const t = Math.PI * j / NV, p = 2 * Math.PI * i / NU; pos.push(Math.sin(t) * Math.cos(p), Math.cos(t), Math.sin(t) * Math.sin(p));
  }
  for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) { const a = j * (NU + 1) + i, b = a + 1, c = a + NU + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
  sph = upload(new Float32Array(pos), new Uint32Array(idx));
}
function upload(vdata, idx) {
  const vb = device.createBuffer({ size: vdata.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, vdata);
  const ib = device.createBuffer({ size: idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, idx);
  return { vb, ib, count: idx.length };
}
async function getMesh(name) {
  if (MESHES[name]) return MESHES[name];
  const info = await (await fetch(`./${name}.json?` + Date.now())).json();
  const bin = await (await fetch(`./${name}.bin?` + Date.now())).arrayBuffer();
  const V = new Float32Array(bin, 0, info.nv * info.stride), I = new Uint32Array(bin, info.nv * info.stride * 4, info.ni);
  const opq = [], sh = [];
  for (const isl of info.islands) { const dst = isl.piece === 'lamina' ? sh : opq; for (let k = 0; k < isl.ni; k++) dst.push(I[isl.i0 + k]); }
  const vb = device.createBuffer({ size: V.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, V);
  // the assembly groups: one per island family (halves, cups, rings, each segment, the sheet), pivot = its center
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
  const gb = device.createBuffer({ size: gv.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(gb, 0, gv);
  const groups = names.map((n, i) => ({ name: n, pivot: [0, 1, 2].map(c => 0.5 * (piv[i][c] + piv[i][c + 3])) }));
  const mk = a => { if (!a.length) return null; const x = new Uint32Array(a); const ib = device.createBuffer({ size: x.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, x); return { ib, count: x.length }; };
  return (MESHES[name] = { info, vb, gb, groups, opq: mk(opq), sheet: mk(sh) });
}
const OPT_NAMES = { A: 'A · a ribbon in a channel', B: 'B · stone segments', C: 'C · lines drawn with light' };
async function select(obj, vari) {
  store.obj = obj; store.vari = vari; save();
  cur = await getMesh(`${obj}_${vari}`);
  document.querySelectorAll('#objs button').forEach(b => b.classList.toggle('on', b.dataset.o === obj));
  document.querySelectorAll('#vars button').forEach(b => b.classList.toggle('on', b.dataset.v === vari));
  const i = cur.info;
  $('info').textContent = `${obj === 'hud' ? 'HUD' : 'Loose container'} · ${OPT_NAMES[vari]} · ${i.box_cm[0]} × ${i.box_cm[1]} × ${i.box_cm[2]} cm · ${Math.round(i.tris / 100) / 10}k tris`;
  setView(document.querySelector('#views button.on')?.dataset.v || 'player', true);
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

// ---------------------------------------------------------------- camera (cm)
const VIEWS = {
  hud: { player: { az: 0, el: 6, dist: 42 }, three: { az: 34, el: 16, dist: 44 }, close: { az: 22, el: 10, dist: 22 }, top: { az: 0, el: 86, dist: 46 }, side: { az: 90, el: 2, dist: 40 } },
  cont: { player: { az: 0, el: 6, dist: 17 }, three: { az: 34, el: 18, dist: 18 }, close: { az: 18, el: 14, dist: 10.5 }, top: { az: 0, el: 86, dist: 18 }, side: { az: 90, el: 2, dist: 16 } },
};
const cam = { az: 0, el: 6, dist: 42 }, goal = { ...cam };
const TG = { o: null };
const target = () => TG.o || (store.obj === 'hud' ? [0, 0, 0.8] : [0, 0, 0.35]);
function camera() {
  const e = cam.el * Math.PI / 180, az = cam.az * Math.PI / 180, t = target();
  const eye = V3.add(t, V3.scale([Math.cos(e) * Math.sin(az), Math.sin(e), Math.cos(e) * Math.cos(az)], cam.dist));
  const v = lookAt(eye.map(x => x * 0.01), t.map(x => x * 0.01), cam.el > 80 ? [0, 0, -1] : [0, 1, 0]);
  return { eye, vp: mul4(perspective(34 * Math.PI / 180, canvas.width / canvas.height, 0.005, 20), v) };
}
function setView(k, keep) {
  Object.assign(goal, VIEWS[store.obj][k]);
  document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b.dataset.v === k));
}
function bendPt(p) {
  const R = store.obj === 'hud' ? P.bend : 0; if (R < 1) return p;
  const th = p[0] / R, d = R - p[2]; return [d * Math.sin(th), p[1], R - d * Math.cos(th)];
}

// ---------------------------------------------------------------- ASSEMBLY (the family's way): a clock 0..ASM_END
// every group: [start, end] (s of the clock), from (cm), turn axis, turn (deg). Scale back(p,1.25), travel back(p,0.55),
// turn back(p,0.9) — the curves of the sensor, the controller and the scan platform. The sheet grows like the panel's
// window; then the charge colors come in and the soul arrives. Disassembly = the clock backwards in 80 % of the time.
function groupOf(name) {
  const g = name.replace(/^pod_/, 'espalda_');
  const m = g.match(/_seg(\d)$/); if (m) return 'seg' + m[1];
  return g;
}
const ASM_END = 1.5;
const ASM = { T: ASM_END, dir: 0 };
const SEGS = k => ({ t: [0.86 + 0.07 * k, 1.18 + 0.07 * k], from: [0, 0, 1.0], axis: [0, 0, 1], ang: -30 });
const TABLE = {
  hud: {
    cara_L: { t: [0.00, 0.50], from: [-3, 0, 3], axis: [0, 1, 0], ang: -30 },
    cara_R: { t: [0.06, 0.56], from: [3, 0, 3], axis: [0, 1, 0], ang: 30 },
    marco_L: { t: [0.18, 0.66], from: [-1.2, 0, 2.4], axis: [0, 1, 0], ang: -22 },
    marco_R: { t: [0.22, 0.70], from: [1.2, 0, 2.4], axis: [0, 1, 0], ang: 22 },
    canto_L: { t: [0.28, 0.76], from: [-4, 1.2, -1.2], axis: [0, 0, 1], ang: -26 },
    canto_R: { t: [0.32, 0.80], from: [4, 1.2, -1.2], axis: [0, 0, 1], ang: 26 },
    espalda_L: { t: [0.40, 0.90], from: [-4, -1.2, -2.5], axis: [0, 0, 1], ang: 32 },
    espalda_R: { t: [0.44, 0.94], from: [4, -1.2, -2.5], axis: [0, 0, 1], ang: -32 },
    membrana_L: { t: [0.50, 0.92], from: [0, 0, -1.2], axis: [0, 0, 1], ang: 0 },
    membrana_R: { t: [0.54, 0.96], from: [0, 0, -1.2], axis: [0, 0, 1], ang: 0 },
    aro_L: { t: [0.60, 1.02], from: [0, 0, 0.9], axis: [0, 0, 1], ang: 40 },
    aro_R: { t: [0.64, 1.06], from: [0, 0, 0.9], axis: [0, 0, 1], ang: -40 },
    seg0: SEGS(0), seg1: SEGS(1), seg2: SEGS(2), seg3: SEGS(3), seg4: SEGS(4),
    _sheet: [0.70, 1.15], _charge: [1.20, 1.50], _soul: [1.05, 1.40],
  },
  cont: {
    cara: { t: [0.00, 0.50], from: [0, 0.8, 1.8], axis: [1, 0, 0], ang: 20 },
    canto: { t: [0.12, 0.60], from: [0, -1.0, -1.2], axis: [1, 0, 0], ang: -22 },
    espalda: { t: [0.24, 0.72], from: [0, 0, -2.4], axis: [1, 0, 0], ang: 28 },
    membrana: { t: [0.36, 0.82], from: [0, 0, -0.8], axis: [0, 0, 1], ang: 0 },
    aro: { t: [0.46, 0.90], from: [0, 0, 0.6], axis: [0, 0, 1], ang: 50 },
    seg0: { ...SEGS(0), t: [0.70, 1.05], from: [0, 0, 0.8] }, seg1: { ...SEGS(1), t: [0.78, 1.13], from: [0, 0, 0.8] },
    seg2: { ...SEGS(2), t: [0.86, 1.21], from: [0, 0, 0.8] }, seg3: { ...SEGS(3), t: [0.94, 1.29], from: [0, 0, 0.8] },
    seg4: { ...SEGS(4), t: [1.02, 1.37], from: [0, 0, 0.8] },
    _sheet: [0, 0], _charge: [1.15, 1.45], _soul: [0.95, 1.35],
  },
};
const back = (p, k) => p <= 0 ? 0 : 1 + (k + 1) * Math.pow(p - 1, 3) + k * Math.pow(p - 1, 2);
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
function quat(axis, deg) { const a = deg * Math.PI / 360, s = Math.sin(a); const l = Math.hypot(...axis) || 1; return [axis[0] / l * s, axis[1] / l * s, axis[2] / l * s, Math.cos(a)]; }
function playAsm(dir) { if (dir > 0 && ASM.T >= ASM_END) ASM.T = 0; ASM.dir = dir; }

// ---------------------------------------------------------------- the charge (panel values, or the simulation)
const sim = { on: false, t: 0 };
function charges() {
  if (!sim.on) return [P.c0, P.c1, P.c2, P.c3, P.c4];
  return [0, 1, 2, 3, 4].map(k => Math.min(1, Math.max(0, (sim.t - k * 1.35) / 1.15)));
}

// ---------------------------------------------------------------- draw
function put(name, vals, idx = 0) { inst.data.set(vals, layout.off[name] + idx * 4); }
let last = performance.now(), fpsN = 0, fpsT = 0, time = 0, aTime = 0, paused = false;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  fpsN++; fpsT += dt; if (fpsT > 0.5) { $('fps').textContent = Math.round(fpsN / fpsT) + ' fps'; fpsN = 0; fpsT = 0; }
  if (!paused) tick(dt);
  render();
  requestAnimationFrame(frame);
}
function tick(dt) {
  time += dt; aTime += dt * P.aSpeed;
  if (sim.on && sim.t >= 0) sim.t += dt;
  if (ASM.dir !== 0) {
    const rate = ASM_END / Math.max(0.1, P.asmTime);
    ASM.T = Math.min(ASM_END, Math.max(0, ASM.T + dt * (ASM.dir > 0 ? rate : -rate / 0.8)));
    if (ASM.T <= 0 || ASM.T >= ASM_END) ASM.dir = 0;
  }
  const k = 1 - Math.exp(-dt * 8);
  for (const key of ['az', 'el', 'dist']) cam[key] += (goal[key] - cam[key]) * k;
}
function render() {
  if (!cur) return;
  resize();
  const cb = camera();
  const hud = store.obj === 'hud';
  put('viewProj', cb.vp); put('cam', [...cb.eye, time]); put('bend', [hud ? P.bend : 0, P.hFull * 0.1, P.hEmpty * 0.1, 0]);
  ['cCara', 'cMarco', 'cMembrana', 'cCanto', 'cEspalda'].forEach((k, i) => put('col', [...P[k], 1], i));
  put('col', [...P.cLamina, P.laminaA], 5); put('col', [...P.cJunta, 1], 6); put('col', [...P.shadeTint, 1], 7);
  put('col', [...P.cAro, 1], 8); put('col', [...P.cSeg, 1], 9); put('col', [...P.cPiso, 1], 10);
  put('vol', [P.aoStr, P.aoPow, P.hemiStr, P.faceStr]); put('key', [P.keyStr, 0, 0, 0]);
  put('jnt', [P.jointW * 0.05, P.jointStr, P.glow, P.eeg ? 1 : 0]);
  const ch = charges();
  put('chg', ch.slice(0, 4)); put('chg2', [ch[4], P.sat, P.restStr, 0]);
  put('eegCol', [...P.cEEG, 1]);
  put('seg', [P.segColor, P.segFoot, P.segSink * 0.1, P.inside]);
  const a = cur.info.ameba, s = cur.info.sister;
  // the soul fits its cradle: its radius shrinks with Alma's amplitude so the bumps never go through the cup
  const fit = 1 / (1 + 1.6 * P.aAmp);
  put('sph', [...bendPt(a.center_cm), P.spheres ? a.r_cm * fit : 0], 0);
  put('sph', s ? [...bendPt(s.center_cm), P.spheres ? s.r_cm * fit : 0] : [0, 0, 0, 0], 1);
  ALMA_BLUE.forEach((c, i) => put('aCol', [...c, 1], i));
  (P.sisterWarm ? ALMA_WARM : ALMA_BLUE).forEach((c, i) => put('aCol', [...c, 1], 7 + i));
  put('aShape', [P.aAmp, P.aFreq, ALMA.detail, ALMA.warp]); put('aTime', [aTime, 0, 0, 0]);
  const az = ALMA.lightAz * Math.PI / 180, el_ = ALMA.lightEl * Math.PI / 180;
  put('aLight', [Math.sin(az) * Math.cos(el_), Math.sin(el_), Math.cos(az) * Math.cos(el_), ALMA.wrap]);
  put('aRamp', [ALMA.midPos, ALMA.termPos, ALMA.termWidth, ALMA.termStr]);
  put('aSurf', [ALMA.cavity, ALMA.rimPow, ALMA.rimStr, ALMA.ambAmt]);
  put('aMat', [ALMA.rough, ALMA.normalSoft, ALMA.shadowLift, ALMA.grain]); put('aMat2', [ALMA.grainScale, ALMA.velvet, ALMA.sheen, 0]);
  put('bgTop', [...P.bgTop, 1]); put('bgBot', [...P.bgBot, 1]);
  // the assembly
  const TB = TABLE[store.obj], T = ASM.T;
  cur.groups.forEach((g, i) => {
    const e = TB[g.name];
    if (!e) { put('gq', [0, 0, 0, 1], i); put('go', [0, 0, 0, T > 0 ? 1 : 1e-4], i); put('gp', [...g.pivot, 0], i); return; }
    const p = clamp01((T - e.t[0]) / (e.t[1] - e.t[0])), k = 1 - back(p, 0.55);
    put('gq', quat(e.axis, e.ang * (1 - back(p, 0.9))), i);
    put('go', [e.from[0] * k, e.from[1] * k, e.from[2] * k, Math.max(1e-4, back(p, 1.25))], i);
    put('gp', [...g.pivot, 0], i);
  });
  put('asmv', [smooth(TB._charge[0], TB._charge[1], T), back(clamp01((T - TB._soul[0]) / (TB._soul[1] - TB._soul[0])), 1.1), 0, 0]);
  const pp = TB._sheet[1] > TB._sheet[0] ? clamp01((T - TB._sheet[0]) / (TB._sheet[1] - TB._sheet[0])) : 1;
  const ez = x => 1 - Math.pow(1 - clamp01(x), 3);
  put('lam', [2.6 * back(clamp01(pp / 0.38), 0.8), 3.0 * ez((pp - 0.32) / 0.38), smooth(0.62, 1, pp), smooth(0, 0.25, pp)]);
  device.queue.writeBuffer(inst.buf, 0, inst.data);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: [0, 0, 0, 1] }],
    depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
  });
  pass.setBindGroup(0, inst.bind);
  pass.setPipeline(pipes.bg); pass.draw(3);
  pass.setPipeline(pipes.body); pass.setVertexBuffer(0, cur.vb); pass.setVertexBuffer(1, cur.gb); pass.setIndexBuffer(cur.opq.ib, 'uint32'); pass.drawIndexed(cur.opq.count);
  if (P.spheres) { pass.setPipeline(pipes.alma); pass.setVertexBuffer(0, sph.vb); pass.setIndexBuffer(sph.ib, 'uint32'); pass.drawIndexed(sph.count, s ? 2 : 1); }
  if (cur.sheet) { pass.setPipeline(pipes.sheet); pass.setVertexBuffer(0, cur.vb); pass.setVertexBuffer(1, cur.gb); pass.setIndexBuffer(cur.sheet.ib, 'uint32'); pass.drawIndexed(cur.sheet.count); }
  pass.end();
  device.queue.submit([enc.finish()]);
}

// ---------------------------------------------------------------- UI
function setParam(k, v) { P[k] = v; if (/^c[0-4]$/.test(k)) sim.on = false; save(); }
function buildPanel() {
  buildGroups($('groups'), GROUPS, k => P[k], setParam);
  const sel = $('presetSel'); sel.innerHTML = '';
  for (const n of Object.keys(store.presets)) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function load(obj) { Object.assign(P, defaults(), obj); save(); buildPanel(); }
function bindUI() {
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  document.querySelectorAll('#objs button').forEach(b => b.addEventListener('click', () => select(b.dataset.o, store.vari)));
  document.querySelectorAll('#vars button').forEach(b => b.addEventListener('click', () => select(store.obj, b.dataset.v)));
  $('simGo').addEventListener('click', () => { sim.on = true; sim.t = 0; });
  $('asmIn').addEventListener('click', () => playAsm(1));
  $('asmOut').addEventListener('click', () => playAsm(-1));
  $('simEmpty').addEventListener('click', () => { sim.on = true; sim.t = -1; });
  $('simPanel').addEventListener('click', () => { sim.on = false; });
  $('presetSave').addEventListener('click', () => { const n = prompt('Preset name'); if (!n) return; store.presets[n] = JSON.parse(JSON.stringify(P)); save(); buildPanel(); $('presetSel').value = n; toast('Saved: ' + n); });
  $('presetLoad').addEventListener('click', () => { const n = $('presetSel').value; if (n && store.presets[n]) { load(store.presets[n]); toast('Loaded: ' + n); } });
  $('presetDel').addEventListener('click', () => { const n = $('presetSel').value; if (n && confirm('Delete ' + n + '?')) { delete store.presets[n]; save(); buildPanel(); } });
  $('resetAll').addEventListener('click', () => { if (confirm('Back to the defaults?')) load({}); });
  $('exportAll').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ nombre: 'HudLab', guardado: new Date().toISOString(), obj: store.obj, opcion: store.vari, P }, null, 1)], { type: 'application/json' });
    const a = el('a'); a.href = URL.createObjectURL(blob); a.download = 'hud-lab.json'; a.click();
  });
  let drag = null;
  canvas.addEventListener('pointerdown', ev => { canvas.setPointerCapture(ev.pointerId); drag = { x: ev.clientX, y: ev.clientY }; });
  canvas.addEventListener('pointermove', ev => {
    if (!drag) return;
    goal.az -= (ev.clientX - drag.x) * 0.3; goal.el = Math.max(-80, Math.min(86, goal.el + (ev.clientY - drag.y) * 0.3));
    drag = { x: ev.clientX, y: ev.clientY };
    document.querySelectorAll('#views button').forEach(b => b.classList.remove('on'));
  });
  const up = () => { drag = null; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', ev => { ev.preventDefault(); goal.dist = Math.max(4, Math.min(120, goal.dist * Math.exp(ev.deltaY * 0.001))); }, { passive: false });
}

window.__hud = { P, store, sim, goal, VIEWS, TG, ASM, playAsm, select, setView, pause: (v = true) => { paused = v; }, advance: sec => { for (let t = 0; t < sec; t += 1 / 60) tick(1 / 60); render(); } };
(async () => {
  try {
    await initGPU();
    buildPanel(); bindUI();
    setView('player');
    await select(store.obj, store.vari);
    Object.assign(cam, goal);
    requestAnimationFrame(frame);
  } catch (e) { fail(String(e && e.message || e)); console.error(e); }
})();
