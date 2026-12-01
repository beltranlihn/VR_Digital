// main.js — Portal Lab: the portal you walk into (a frame around a concave, luminous bowl). Ø 2.5 m. No lights
// (unlit, the volume is in the pieces and a shading fixed to the portal). "Walk in": the camera goes through the
// frame into the bowl, the bowl lights up and everything fades to white.
import { GROUPS, defaults, GEO_KEYS } from './schema.js';
import { uniformLayout, shaderCode } from './shaders.js';
import { buildPortal } from './body.js';
import { buildGroups, el, toast } from '../alma-lab/ui.js';

const STORE = 'portalLab.v1';
const $ = id => document.getElementById(id);
const qs = new URLSearchParams(location.search);
let store = { P: defaults(), presets: {} };
try { const s = JSON.parse(localStorage.getItem(STORE) || 'null'); if (s) store = { P: { ...defaults(), ...(s.P || {}) }, presets: s.presets || {} }; } catch (e) { }
const P = store.P;
let saveH = 0;
const save = () => { clearTimeout(saveH); saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(store)); } catch (e) { } }, 300); };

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
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };

const canvas = $('c');
let device, ctx, format, pipes, layout, msaaTex, depthTex, inst, mesh = null, info = {};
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
  const mk = (vs, fs, buffers, o = {}) => device.createRenderPipeline({
    layout: pl, multisample: { count: SAMPLES },
    vertex: { module, entryPoint: vs, buffers },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend ? blend : undefined }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.nodw, depthCompare: o.bg ? 'always' : 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', [], { bg: true, nodw: true }),
    fade: mk('vs_bg', 'fs_fade', [], { bg: true, nodw: true, blend: true }),
    body: mk('vs_body', 'fs_body', [{ arrayStride: 48, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
      { shaderLocation: 2, offset: 24, format: 'float32x4' }, { shaderLocation: 3, offset: 40, format: 'float32x2' }] }]),
  };
  const data = new Float32Array(layout.floats);
  const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  inst = { data, buf, bind: device.createBindGroup({ layout: bgl, entries: [{ binding: 0, resource: { buffer: buf } }] }) };
}
function rebuild() {
  const b = buildPortal(P);
  mesh?.vb.destroy(); mesh?.ib.destroy();
  const vb = device.createBuffer({ size: b.data.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, b.data);
  const ib = device.createBuffer({ size: b.idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, b.idx);
  mesh = { vb, ib, count: b.idx.length };
  info = b;
  $('info').textContent = `Ø ${P.diam.toFixed(2)} m · opening Ø ${(2 * b.ra).toFixed(2)} m · bowl ${(P.throat + P.bowlDepth).toFixed(2)} m deep · ${Math.round(b.tris / 1000)}k tris (lab)`;
}
let rebuildH = 0;
const scheduleRebuild = () => { clearTimeout(rebuildH); rebuildH = setTimeout(rebuild, 80); };
function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.max(2, Math.floor(canvas.clientWidth * dpr)), h = Math.max(2, Math.floor(canvas.clientHeight * dpr));
  if (canvas.width === w && canvas.height === h && msaaTex) return;
  canvas.width = w; canvas.height = h;
  msaaTex?.destroy(); depthTex?.destroy();
  msaaTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format, usage: GPUTextureUsage.RENDER_ATTACHMENT });
  depthTex = device.createTexture({ size: [w, h], sampleCount: SAMPLES, format: 'depth24plus', usage: GPUTextureUsage.RENDER_ATTACHMENT });
}

// ---------------------------------------------------------------- camera (m) and the walk in
const VIEWS = {
  front: { az: 0, el: 0, dist: 3.4 }, three: { az: 32, el: 10, dist: 3.6 }, side: { az: 90, el: 2, dist: 3.6 },
  close: { az: 20, el: 8, dist: 1.9 }, back: { az: 160, el: 10, dist: 3.8 },
};
const cam = { ...VIEWS.three }, goal = { ...cam };
const WALK = { on: false, t: 0, hold: 0 };
function camera() {
  let eye, target = [0, 0, -0.25];
  if (WALK.on) {
    const e = clamp01(WALK.t / P.enterTime), s = e * e * (3 - 2 * e);
    const zEnd = -(P.throat + P.bowlDepth) + 0.18;
    eye = [0, 0, P.startDist + (zEnd - P.startDist) * s];
    target = [0, 0, zEnd - 2];
  } else {
    const e = cam.el * Math.PI / 180, az = cam.az * Math.PI / 180;
    eye = V3.add(target, V3.scale([Math.cos(e) * Math.sin(az), Math.sin(e), Math.cos(e) * Math.cos(az)], cam.dist));
  }
  const v = lookAt(eye, target, Math.abs(cam.el) > 85 && !WALK.on ? [0, 0, -1] : [0, 1, 0]);
  return { eye, vp: mul4(perspective(P.fov * Math.PI / 180, canvas.width / canvas.height, 0.01, 60), v) };
}
function setView(k) { WALK.on = false; Object.assign(goal, VIEWS[k]); document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b.dataset.v === k)); }

// ---------------------------------------------------------------- draw
function put(name, vals, idx = 0) { inst.data.set(vals, layout.off[name] + idx * 4); }
let last = performance.now(), fpsN = 0, fpsT = 0, time = 0, paused = false;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  fpsN++; fpsT += dt; if (fpsT > 0.5) { $('fps').textContent = Math.round(fpsN / fpsT) + ' fps'; fpsN = 0; fpsT = 0; }
  if (!paused) tick(dt);
  render();
  requestAnimationFrame(frame);
}
function tick(dt) {
  time += dt;
  if (WALK.on) {
    WALK.t += dt;
    if (WALK.t > P.enterTime + 1.6) { WALK.on = false; WALK.t = 0; }      // white held a moment, then back
  }
  const k = 1 - Math.exp(-dt * 8);
  for (const key of ['az', 'el', 'dist']) cam[key] += (goal[key] - cam[key]) * k;
}
function render() {
  if (!mesh) return;
  resize();
  const cb = camera();
  put('viewProj', cb.vp); put('cam', [...cb.eye, time]);
  ['cCara', 'cCanto', 'cEspalda', 'cGarganta', 'cCuenco', 'cGlow', 'cJunta', 'shadeTint', 'cCuencoRim'].forEach((k, i) => put('col', [...P[k], 1], i));
  put('bowl', [P.bowlPow, P.bowlGraze, info.ra - 0.002, 0]);
  put('vol', [P.aoStr, P.aoPow, P.hemiStr, P.faceStr]); put('key', [P.keyStr, 0, 0, 0]);
  put('jnt', [P.jointW * 0.0005, P.jointStr, -P.jointZ, P.diam / 2]);
  const e = WALK.on ? clamp01(WALK.t / P.enterTime) : 0;
  const g = P.glowRest + (P.glowMax - P.glowRest) * smooth(0.25, 0.9, e);
  const fade = WALK.on ? (WALK.t <= P.enterTime ? smooth(P.fadeStart, 1, e) : 1 - smooth(P.enterTime + 1.0, P.enterTime + 1.6, WALK.t)) : 0;
  put('glow', [g, P.glowCenter, 0, fade]);
  put('bgTop', [...P.bgTop, 1]); put('bgBot', [...P.bgBot, 1]);
  device.queue.writeBuffer(inst.buf, 0, inst.data);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({
    colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: [0, 0, 0, 1] }],
    depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
  });
  pass.setBindGroup(0, inst.bind);
  pass.setPipeline(pipes.bg); pass.draw(3);
  pass.setPipeline(pipes.body); pass.setVertexBuffer(0, mesh.vb); pass.setIndexBuffer(mesh.ib, 'uint32'); pass.drawIndexed(mesh.count);
  if (fade > 0.001) { pass.setPipeline(pipes.fade); pass.draw(3); }
  pass.end();
  device.queue.submit([enc.finish()]);
}

// ---------------------------------------------------------------- UI
function setParam(k, v) { P[k] = v; save(); if (GEO_KEYS.has(k)) scheduleRebuild(); }
function buildPanel() {
  buildGroups($('groups'), GROUPS, k => P[k], setParam);
  const sel = $('presetSel'); sel.innerHTML = '';
  for (const n of Object.keys(store.presets)) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function load(obj) { Object.assign(P, defaults(), obj); save(); buildPanel(); rebuild(); }
function bindUI() {
  document.querySelectorAll('#views button').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  $('walkIn').addEventListener('click', () => { WALK.on = true; WALK.t = 0; });
  $('walkStop').addEventListener('click', () => { WALK.on = false; WALK.t = 0; });
  $('presetSave').addEventListener('click', () => { const n = prompt('Preset name'); if (!n) return; store.presets[n] = JSON.parse(JSON.stringify(P)); save(); buildPanel(); $('presetSel').value = n; toast('Saved: ' + n); });
  $('presetLoad').addEventListener('click', () => { const n = $('presetSel').value; if (n && store.presets[n]) { load(store.presets[n]); toast('Loaded: ' + n); } });
  $('presetDel').addEventListener('click', () => { const n = $('presetSel').value; if (n && confirm('Delete ' + n + '?')) { delete store.presets[n]; save(); buildPanel(); } });
  $('resetAll').addEventListener('click', () => { if (confirm('Back to the defaults?')) load({}); });
  $('exportAll').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify({ nombre: 'PortalLab', guardado: new Date().toISOString(), P }, null, 1)], { type: 'application/json' });
    const a = el('a'); a.href = URL.createObjectURL(blob); a.download = 'portal-lab.json'; a.click();
  });
  let drag = null;
  canvas.addEventListener('pointerdown', ev => { canvas.setPointerCapture(ev.pointerId); drag = { x: ev.clientX, y: ev.clientY }; WALK.on = false; });
  canvas.addEventListener('pointermove', ev => {
    if (!drag) return;
    goal.az -= (ev.clientX - drag.x) * 0.3; goal.el = Math.max(-80, Math.min(86, goal.el + (ev.clientY - drag.y) * 0.3));
    drag = { x: ev.clientX, y: ev.clientY };
    document.querySelectorAll('#views button').forEach(b => b.classList.remove('on'));
  });
  const up = () => { drag = null; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', ev => { ev.preventDefault(); goal.dist = Math.max(0.6, Math.min(20, goal.dist * Math.exp(ev.deltaY * 0.001))); }, { passive: false });
}

window.__portal = { P, WALK, goal, setView, rebuild, pause: (v = true) => { paused = v; }, advance: sec => { for (let t = 0; t < sec; t += 1 / 60) tick(1 / 60); render(); } };
(async () => {
  try {
    await initGPU(); rebuild(); buildPanel(); bindUI(); setView(qs.get('view') || 'three');
    Object.assign(cam, goal);
    requestAnimationFrame(frame);
  } catch (e) { fail(String(e && e.message || e)); console.error(e); }
})();
