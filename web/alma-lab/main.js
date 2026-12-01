// main.js — Alma lab: WebGPU renderer, state, camera, UI wiring.
import { PROPOSALS, POINTS, IN_STYLES, OUT_STYLES, MOVE_STYLES, GROUPS, GLOBAL_GROUPS, CURRENT_PRESETS,
  defaultsFor, globalDefaults, defaultSounds, linToHex } from './schema.js';
import { uniformLayout, shaderCode } from './shaders.js';
import { AudioEngine } from './audio.js';
import { Animator } from './anim.js';
import { buildGroups, el, toast } from './ui.js';

const STORE = 'almaLab.v2';
const SEAT = [0, 1.2, 0];
const $ = id => document.getElementById(id);

// ---------------------------------------------------------------- state
const fresh = () => ({
  sel: 1, view: 'single', agent: 'idle', point: 'front', vo: 'V6_03', voLoop: false, seq: false,
  P: [0, 1, 2, 3].map(defaultsFor), G: globalDefaults(), S: defaultSounds(), presets: {},
});
let state = fresh();
function load() {
  try {
    const s = JSON.parse(localStorage.getItem(STORE) || 'null');
    if (!s) return;
    const f = fresh();
    state = { ...f, ...s, P: f.P.map((d, i) => ({ ...d, ...(s.P?.[i] || {}) })), G: { ...f.G, ...(s.G || {}) }, S: { ...f.S, ...(s.S || {}) }, presets: s.presets || {} };
    state.seq = false;
  } catch (e) { /* private mode or corrupt: start fresh */ }
}
let saveH = 0;
function save() {
  clearTimeout(saveH);
  saveH = setTimeout(() => { try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { } }, 300);
}
load();

// ---------------------------------------------------------------- math
const V3 = {
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  scale: (a, s) => [a[0] * s, a[1] * s, a[2] * s],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: a => Math.hypot(a[0], a[1], a[2]),
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
};
function mul4(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
    o[c * 4 + r] = s;
  }
  return o;
}
function perspective(fovy, aspect, near, far) {
  const f = 1 / Math.tan(fovy / 2), m = new Float32Array(16);
  m[0] = f / aspect; m[5] = f; m[10] = far / (near - far); m[11] = -1; m[14] = near * far / (near - far);
  return m;
}
function lookAt(eye, target, up) {
  const f = V3.norm(V3.sub(target, eye)), r = V3.norm(V3.cross(f, up)), u = V3.cross(r, f);
  const m = new Float32Array(16);
  m[0] = r[0]; m[4] = r[1]; m[8] = r[2]; m[12] = -V3.dot(r, eye);
  m[1] = u[0]; m[5] = u[1]; m[9] = u[2]; m[13] = -V3.dot(u, eye);
  m[2] = -f[0]; m[6] = -f[1]; m[10] = -f[2]; m[14] = V3.dot(f, eye);
  m[15] = 1;
  return { m, r, u, f };
}
function axisAngle(ax, a) {   // column-major mat4 rotation
  const [x, y, z] = V3.norm(ax), c = Math.cos(a), s = Math.sin(a), t = 1 - c;
  return new Float32Array([t * x * x + c, t * x * y + s * z, t * x * z - s * y, 0,
    t * x * y - s * z, t * y * y + c, t * y * z + s * x, 0,
    t * x * z + s * y, t * y * z - s * x, t * z * z + c, 0, 0, 0, 0, 1]);
}
const tmul3 = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[4] * v[0] + m[5] * v[1] + m[6] * v[2], m[8] * v[0] + m[9] * v[1] + m[10] * v[2]]; // transpose(R)·v

// ---------------------------------------------------------------- mesh
function icosphere(level) {
  const t = (1 + Math.sqrt(5)) / 2;
  const v = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(V3.norm);
  let f = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let l = 0; l < level; l++) {
    const cache = new Map();
    const mid = (a, b) => {
      const k = a < b ? a * 1e6 + b : b * 1e6 + a;
      let i = cache.get(k); if (i !== undefined) return i;
      v.push(V3.norm(V3.scale(V3.add(v[a], v[b]), 0.5))); i = v.length - 1; cache.set(k, i); return i;
    };
    const nf = [];
    for (const [a, b, c] of f) { const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); }
    f = nf;
  }
  // make every face counter-clockwise seen from outside
  const [a, b, c] = f[0];
  const n = V3.cross(V3.sub(v[b], v[a]), V3.sub(v[c], v[a]));
  if (V3.dot(n, v[a]) < 0) f = f.map(([x, y, z]) => [x, z, y]);
  return { pos: Float32Array.from(v.flat()), idx: Uint32Array.from(f.flat()), nv: v.length, nt: f.length };
}

// ---------------------------------------------------------------- WebGPU
const canvas = $('c');
let device, ctx, format, pipes, meshes = {}, insts = [], msaaTex, depthTex, layout;
const SAMPLES = 4;

function fail(msg) { const e = $('err'); e.style.display = 'block'; e.textContent = msg; }

async function initGPU() {
  if (!navigator.gpu) throw new Error('This browser has no WebGPU. Use a recent Chrome or Edge.');
  const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
  if (!adapter) throw new Error('No WebGPU adapter.');
  device = await adapter.requestDevice();
  device.lost.then(i => fail('WebGPU device lost: ' + i.message));
  ctx = canvas.getContext('webgpu');
  format = navigator.gpu.getPreferredCanvasFormat();
  ctx.configure({ device, format, alphaMode: 'opaque' });

  layout = uniformLayout();
  const code = shaderCode(layout.wgsl);
  const module = device.createShaderModule({ code });
  const info = await module.getCompilationInfo();
  const errs = info.messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('WGSL:\n' + errs.map(m => `line ${m.lineNum}:${m.linePos} ${m.message}\n  ${code.split('\n')[m.lineNum - 1]}`).join('\n'));

  const bgl = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
  const blend = { color: { srcFactor: 'src-alpha', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  const ms = { count: SAMPLES };
  const vbuf = [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }];
  const mk = (vs, fs, o) => device.createRenderPipeline({
    layout: pl, multisample: o.a2c ? { count: SAMPLES, alphaToCoverageEnabled: true } : ms,
    vertex: { module, entryPoint: vs, buffers: o.vb ? vbuf : [] },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend ? blend : undefined }] },
    primitive: { topology: 'triangle-list', cullMode: o.cull || 'none', frontFace: 'ccw' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !!o.dw, depthCompare: o.dc || 'less' },
  });
  pipes = {
    bg: mk('vs_bg', 'fs_bg', { dc: 'always' }),
    body: mk('vs_body', 'fs_body', { vb: true, dw: true, cull: 'back' }),
    legacy: mk('vs_body', 'fs_legacy', { vb: true, blend: true, cull: 'back' }),
    halo: mk('vs_halo', 'fs_halo', { blend: true }),
    mote: mk('vs_mote', 'fs_mote', { blend: true }),
    glyph: mk('vs_glyph', 'fs_glyph', { blend: true }),
    bead: mk('vs_mote', 'fs_bead', { dw: true, a2c: true }),
    moon: mk('vs_moon', 'fs_bead', { dw: true, a2c: true }),
    orbit: mk('vs_orbit', 'fs_tube', { dw: true }),
  };
  for (const lv of [4, 5, 6]) {
    const m = icosphere(lv);
    const vb = device.createBuffer({ size: m.pos.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
    device.queue.writeBuffer(vb, 0, m.pos);
    const ib = device.createBuffer({ size: m.idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
    device.queue.writeBuffer(ib, 0, m.idx);
    meshes[lv] = { vb, ib, count: m.idx.length, nv: m.nv, nt: m.nt };
  }
  for (let i = 0; i < 4; i++) {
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

// ---------------------------------------------------------------- live systems
const audio = new AudioEngine();
const anim = new Animator(POINTS[0]);
anim.onSound = key => {
  const s = state.S[key];
  if (s && s.id) audio.playSFX(s.id, s.vol, s.delay);
};
const integ = [0, 1, 2, 3].map(() => ({ shapeT: 0, ang: 0, legT: 0, floatT: 0, glyT: 0, ptT: 0 }));
const ripples = [];               // { age, str }
const agentW = { listen: 0, think: 0, speak: 0 };
const cam = { yaw: 0, pitch: 0, oyaw: 0, opitch: 0.06, dist: 2.3, target: POINTS[0].pos.slice() };
let time = 0, last = performance.now(), fpsAcc = 0, fpsN = 0, shotPending = false;

// ---------------------------------------------------------------- uniforms
function put(d, name, vals) { d.set(vals, layout.off[name]); }
function put4(d, name, a = 0, b = 0, c = 0, e = 0) { const o = layout.off[name]; d[o] = a; d[o + 1] = b; d[o + 2] = c; d[o + 3] = e; }
const col = (d, name, c) => put4(d, name, c[0], c[1], c[2], 1);
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

function cameraFor(aspect) {
  const G = state.G, o = anim.out;
  let eye, target;
  if (G.camMode === 'orbit') {
    target = cam.target;
    const cp = Math.cos(cam.pitch + cam.opitch), d = cam.dist;
    eye = [target[0] + Math.sin(cam.yaw + cam.oyaw) * cp * d, target[1] + Math.sin(cam.pitch + cam.opitch) * d, target[2] + Math.cos(cam.yaw + cam.oyaw) * cp * d];
  } else {
    eye = SEAT.slice();
    const dir = V3.norm(V3.sub(cam.target, eye));
    let yaw = Math.atan2(dir[0], -dir[2]) + cam.yaw, pitch = Math.asin(Math.max(-1, Math.min(1, dir[1]))) + cam.pitch;
    pitch = Math.max(-1.3, Math.min(1.3, pitch));
    target = V3.add(eye, [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)]);
  }
  const fov = G.fov * Math.PI / 180;
  const v = lookAt(eye, target, [0, 1, 0]);
  const p = perspective(fov, aspect, 0.03, 60);
  return { eye, vp: mul4(p, v.m), r: v.r, u: v.u, fov };
}

function fillUniforms(I, mode, C, aspect) {
  const d = I.data, P = state.P[mode], G = state.G, o = anim.out, f = audio.f, it = integ[mode];
  const legacy = mode === 0;
  put(d, 'viewProj', C.vp);
  put4(d, 'cam', C.eye[0], C.eye[1], C.eye[2], time);
  put4(d, 'camR', ...C.r); put4(d, 'camU', ...C.u);

  // voice drive (after the reaction multiplier)
  const react = legacy ? P.VOReact : P.react;
  const env = Math.min(1.6, f.env * react);
  const sfx = f.sfxEnv * G.sfxDrive;

  // float and sway (M_Alma formula; Unreal X fwd, Y right, Z up → web x right, y up, -z fwd)
  const T = it.floatT;
  const seed = legacy ? P.PhaseSeed : P.seed;
  const A = (legacy ? P.FloatAmount : P.floatAmt) / 100, FS = legacy ? P.FloatSpeed : P.floatSpeed;
  const ux = A * 0.99 * Math.sin(T * FS + seed), uy = A * 0.94 * Math.sin(T * FS * 1.37 + seed * 2.1), uz = A * 1.08 * Math.sin(T * FS * 0.73 + seed * 3.7);
  const RA = (legacy ? P.RotAmount : P.rotAmt) * 0.01745, RS = legacy ? P.RotSpeed : P.rotSpeed;
  const rv = [RA * 1.33 * Math.sin(T * RS * 0.83 + seed), RA * 0.83 * Math.sin(T * RS * 1.19 + seed * 1.6), RA * 0.83 * Math.sin(T * RS * 0.61 + seed * 2.4)];
  const ra = V3.len(rv);
  let model = ra > 1e-6 ? axisAngle(rv, ra) : axisAngle([0, 1, 0], 0);
  if (o.spin) model = mul4(axisAngle([0, 1, 0], o.spin), model);
  put(d, 'model', model);

  const center = [o.pos[0] + uy, o.pos[1] + uz, o.pos[2] - ux];
  let R = (legacy ? P.Size : P.size) / 2;
  let scale = o.scale;
  if (legacy) scale *= 1 + P.VOReactSize * env;
  put4(d, 'obj', center[0], center[1], center[2], R * scale);
  put4(d, 'obj2', R * (anim.pscale || 1), o.presence);
  const head = G.viewFx === 'seat' ? SEAT : C.eye;
  put4(d, 'head', head[0], head[1], head[2], it.shapeT);
  put4(d, 'vdir', ...tmul3(model, V3.norm(V3.sub(head, center))), 0);
  put4(d, 'vup', ...tmul3(model, [0, 1, 0]), 0);
  put4(d, 'stretch', ...tmul3(model, o.sdir), o.k);
  put4(d, 'lag', ...tmul3(model, o.ldir), o.lag);
  put4(d, 'anim', 0, o.excite + sfx * 0.8, o.flatten, o.lift);
  put4(d, 'anim2', 0, o.moteMode, o.moteProg, o.moteAmt);
  put4(d, 'audio', env, Math.min(1.5, f.low * react), Math.min(1.5, f.mid * react), Math.min(1.5, f.high * react));
  put4(d, 'audio2', sfx, f.onset * react, agentW.listen, agentW.think);
  put4(d, 'mode', mode);

  if (legacy) {
    const s = env;
    put4(d, 'lwob', P.WobbleAmount * (1 + P.VOReactWobble * s), P.WobbleFreq, P.WobbleSpeed, 0);
    put4(d, 'lsurf', P.FresnelPower, P.Brightness * (1 + P.VOReactBright * s), P.OpacityCore, P.OpacityRim);
    put4(d, 'lgrad', P.GradAmount, P.GradFreq, P.GradSpeed, P.EdgePower);
    put4(d, 'ledge', P.EdgeIntensity, P.DitherAmt, 0, it.legT);
    col(d, 'lCore', P.CoreColor); col(d, 'lGradA', P.GradColorA); col(d, 'lGradB', P.GradColorB);
    const w = Math.min(1, P.VOReactWarm * s);
    col(d, 'lRim', mixc(P.RimColor, P.VOWarmColor, w)); col(d, 'lEdge', mixc(P.EdgeColor, P.VOWarmColor, w));
    put4(d, 'mote', P.auraSize, P.AuraAlpha, 1, 0);
    put4(d, 'mote2', 0.08, 1, 1.32, 1.8);
    put4(d, 'pt', 1, 0, it.ptT, 0);
    col(d, 'cMote', P.auraColA); col(d, 'cMote2', P.auraColB);
    // same colored air as the proposals (from A), so the comparison is fair
    const PA = state.P[1];
    put4(d, 'bg', PA.glowAmt, PA.glowSize, aspect, 0); col(d, 'cBgGlow', PA.cGlow);
    put4(d, 'gly', 0, 0, 0.4, 0.05);
    put4(d, 'shape', 0.1, 1, 0, 0);
  } else {
    put4(d, 'shape', P.shapeAmp, P.shapeFreq, 0, P.detail);
    put4(d, 'shape2', P.warp, P.seed, 0, P.frontCalm ?? 0);
    put4(d, 'va', P.rippleAmp ?? 0, P.rippleSpeed ?? 1, P.rippleWidth ?? 0.3, P.rippleDecay ?? 1);
    put4(d, 'va2', P.frontBulge ?? 0, P.shiver ?? 0, P.shiverFreq ?? 20, P.bodySwell ?? 0);
    put4(d, 'vb', P.lowSwell ?? 0, P.midLobes ?? 0, P.lobeFreq ?? 2, P.highGrain ?? 0);
    put4(d, 'vb2', P.grainFreq ?? 8, P.bandColor ?? 0, 0, 0);
    put4(d, 'vc', P.rimDisp ?? 0, P.silPow ?? 1.5, P.histSpread ?? 1, P.rimVoice ?? 0);
    put4(d, 'st', it.ang, P.listenLean, P.thinkPulse, P.listenCalm);
    // ripples (A)
    const ro = layout.off.rip;
    for (let k = 0; k < 8; k++) { const r = ripples[k]; d[ro + k * 4] = r ? r.age : 0; d[ro + k * 4 + 1] = r ? r.str * react : 0; d[ro + k * 4 + 2] = r ? r.ox : 0; d[ro + k * 4 + 3] = r ? r.oy : 0; }
    // history (C)
    const ho = layout.off.hist, h = audio.hist;
    for (let k = 0; k < 64; k++) d[ho + k] = Math.min(1.6, h[k] * react);
    const az = P.lightAz * Math.PI / 180, el_ = P.lightEl * Math.PI / 180;
    put4(d, 'lightDir', Math.sin(az) * Math.cos(el_), Math.sin(el_), Math.cos(az) * Math.cos(el_), P.wrap);
    put4(d, 'ramp', P.midPos, P.termPos, P.termWidth, P.termStr);
    put4(d, 'surf', P.cavity, P.rimPow, P.rimStr, P.ambAmt);
    put4(d, 'surf2', P.sheen, P.dither, P.voiceTint, P.voiceRim);
    put4(d, 'mat', P.rough, P.normalSoft, P.shadowLift, P.grain);
    put4(d, 'mat2', P.grainScale, P.velvet, 0, 0);
    for (const k of ['cLight', 'cMid', 'cShadow', 'cTerm', 'cRim', 'cAmbTop', 'cAmbBot', 'cVoice']) col(d, k, P[k]);
    col(d, 'cLow', P.cLow || P.cShadow); col(d, 'cMidB', P.cMidB || P.cShadow); col(d, 'cHigh', P.cHigh || P.cShadow);
    put4(d, 'halo', P.haloSize, P.haloOn ? P.haloAlpha : 0, P.haloVoice, P.haloSoft);
    put4(d, 'halo2', P.haloRing, P.haloRingR, P.haloRingW, 0);
    col(d, 'cHalo', P.cHalo);
    put4(d, 'mote', P.moteSize, P.moteAlpha, P.moteVoice, P.moteSpread);
    put4(d, 'mote2', P.moteSpeed, 0, 1, 1);
    put4(d, 'pt', P.ptMode, P.ptLook, it.ptT, P.ptTrail);
    put4(d, 'pt2', 0, 0, 0, P.shellFront);
    put4(d, 'pt3', P.shellSpeed, P.shellDecay, P.swarmR, P.swarmThick);
    put4(d, 'gly4', P.glyRelief, P.glyReliefSoft, 0, 0);
    col(d, 'cMote', P.cMote); col(d, 'cMote2', P.cMote2);
    put4(d, 'bg', P.glowAmt, P.glowSize, aspect, P.glowVoice);
    col(d, 'cBgGlow', P.cGlow);
    put4(d, 'gly', P.glyStyle, P.glyPlace, P.glySize, P.glyWeight);
    put4(d, 'gly2', P.glyOpacity, P.glyIdle, P.glyReact, 0);
    put4(d, 'gly3', P.glyDepth, P.glySoft, P.glyGap, 0);
    col(d, 'cGly', P.cGly);
    const b = f.b;
    put4(d, 'gband', Math.min(1.5, b[0] * react), Math.min(1.5, b[1] * react), Math.min(1.5, b[2] * react), Math.min(1.5, b[3] * react));
    put4(d, 'gband2', Math.min(1.5, b[4] * react), agentW.speak, it.glyT, 0);
  }
  col(d, 'cBgTop', G.cBgTop); col(d, 'cBgBot', G.cBgBot);
  // Alma on screen (for the air glow)
  const c4 = [0, 1, 2, 3].map(r => C.vp[r] * center[0] + C.vp[4 + r] * center[1] + C.vp[8 + r] * center[2] + C.vp[12 + r]);
  const w = Math.max(c4[3], 0.01);
  put4(d, 'almaScreen', c4[0] / w, c4[1] / w, R / (w * Math.tan(C.fov / 2)), 0);
  device.queue.writeBuffer(I.buf, 0, d);
}

// ---------------------------------------------------------------- frame
function viewports() {
  const W = canvas.width, H = canvas.height;
  if (state.view !== 'compare') return [{ mode: state.sel, x: 0, y: 0, w: W, h: H }];
  const w = Math.floor(W / 2), h = Math.floor(H / 2);
  return [0, 1, 2, 3].map(m => ({ mode: m, x: (m % 2) * w, y: Math.floor(m / 2) * h, w, h }));
}

function step(dt) {
  const G = state.G, f = audio.update(dt, G);
  // syllables → ripples (A)
  for (const s of audio.takeOnsets()) {
    const a = Math.random() * Math.PI * 2, r = 0.12 + Math.random() * 0.3;
    ripples.unshift({ age: 0, str: s, ox: Math.cos(a) * r, oy: Math.sin(a) * r * 0.7 });
    if (ripples.length > 8) ripples.pop();
  }
  for (const r of ripples) r.age += dt;
  while (ripples.length && ripples[ripples.length - 1].age > 5) ripples.pop();
  // agent states ease in/out
  const sp = audio.speaking;
  const ease = (cur, tgt) => cur + (tgt - cur) * (1 - Math.exp(-dt / 0.45));
  agentW.listen = ease(agentW.listen, state.agent === 'listening' && !sp ? 1 : 0);
  agentW.think = ease(agentW.think, state.agent === 'thinking' && !sp ? 1 : 0);
  agentW.speak += ((sp ? 1 : 0) - agentW.speak) * (1 - Math.exp(-dt / 0.2));
  // per-proposal integrated clocks (speed changes never jump)
  for (let m = 0; m < 4; m++) {
    const P = state.P[m], it = integ[m];
    it.floatT += dt; it.legT += dt;
    if (m === 0) { it.ptT += dt * 0.08; continue; }
    it.glyT += dt * (P.glySpeed ?? 1);
    it.ptT += dt * (P.moteSpeed ?? 0.3) * (1 + f.env * P.react * (P.moteVoice ?? 1) * 0.6 + agentW.think * 1.5 - agentW.listen * 0.4);
    const env = f.env * P.react;
    const think = 1 + agentW.think * (P.thinkSpeed - 1);
    const calm = 1 - agentW.listen * P.listenCalm * 0.6;
    it.shapeT += dt * P.shapeSpeed * (1 + P.speedBoost * env) * think * calm + dt * f.sfxEnv * G.sfxDrive;
    if (m === 2) it.ang += dt * (P.lobeSpin ?? 0) * (0.25 + 1.5 * f.mid * P.react);
    if (m === 3) it.ang += dt * (P.contourSpin ?? 0);
  }
  anim.update(dt, state.P[state.sel]);
  // camera follows her softly
  const k = 1 - Math.exp(-dt / 0.7);
  cam.target = cam.target.map((v, i) => v + (anim.out.pos[i] - v) * k);
}

function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now; time += dt;
  fpsAcc += dt; fpsN++;
  if (fpsAcc > 0.5) { $('fps').textContent = Math.round(fpsN / fpsAcc) + ' fps'; fpsAcc = 0; fpsN = 0; }
  try {
    resize();
    step(dt);
    const vps = viewports();
    const enc = device.createCommandEncoder();
    const pass = enc.beginRenderPass({
      colorAttachments: [{ view: msaaTex.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'discard', clearValue: { r: 0.02, g: 0.02, b: 0.04, a: 1 } }],
      depthStencilAttachment: { view: depthTex.createView(), depthLoadOp: 'clear', depthStoreOp: 'discard', depthClearValue: 1 },
    });
    vps.forEach((v, i) => {
      const I = insts[i], P = state.P[v.mode], aspect = v.w / v.h;
      const C = cameraFor(aspect);
      fillUniforms(I, v.mode, C, aspect);
      pass.setViewport(v.x, v.y, v.w, v.h, 0, 1);
      pass.setScissorRect(v.x, v.y, v.w, v.h);
      pass.setBindGroup(0, I.bind);
      pass.setPipeline(pipes.bg); pass.draw(3);
      const visible = anim.out.scale > 0.0005;
      const mesh = meshes[v.mode === 0 ? 4 : (P.glyPlace === 3 && P.glyStyle > 0 && P.glyStyle < 5 ? 6 : (P.mesh || 5))];
      if (v.mode === 0) {
        if (visible) { pass.setPipeline(pipes.legacy); pass.setVertexBuffer(0, mesh.vb); pass.setIndexBuffer(mesh.ib, 'uint32'); pass.drawIndexed(mesh.count); }
        if (P.auraOn && anim.out.presence > 0.001) { pass.setPipeline(pipes.mote); pass.draw(6, 900); }
      } else {
        if (visible) { pass.setPipeline(pipes.body); pass.setVertexBuffer(0, mesh.vb); pass.setIndexBuffer(mesh.ib, 'uint32'); pass.drawIndexed(mesh.count); }
        if (P.haloOn && anim.out.presence > 0.001) { pass.setPipeline(pipes.halo); pass.draw(6); }
        if (P.glyStyle > 0 && P.glyStyle < 5 && P.glyPlace === 2 && visible) { pass.setPipeline(pipes.glyph); pass.draw(6); }
        if (P.glyStyle === 5 && visible) { pass.setPipeline(pipes.moon); pass.draw(6, 3); }
        if (P.glyStyle === 6 && visible) { pass.setPipeline(pipes.orbit); pass.draw(192 * 6 * 6, 3); }
        const motes = anim.out.moteMode ? Math.max(P.moteCount, 520) : (P.ptMode > 0 ? P.moteCount : 0);
        if (motes > 0 && (anim.out.presence > 0.001 || anim.out.moteMode)) { pass.setPipeline(P.ptLook === 1 ? pipes.bead : pipes.mote); pass.draw(6, motes); }
      }
    });
    pass.end();
    device.queue.submit([enc.finish()]);
    if (shotPending) { shotPending = false; canvas.toBlob(b => download(b, `alma-${PROPOSALS[state.sel].key}-${Date.now()}.png`), 'image/png'); }
    updateDockLive();
  } catch (e) { fail(String(e.stack || e)); return; }
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- voice + demo
let seqTimer = 0;
async function speak(id = state.vo) {
  audio.ensure();
  try {
    const dur = await audio.playVO(id, { loop: state.voLoop });
    const it = audio.lib.get(id);
    showSubs(it?.text || '');
    $('speak').classList.add('on'); $('speak').textContent = '■ Stop';
    return dur;
  } catch (e) { toast('Could not play: ' + e.message); return 0; }
}
function stopSpeak() { audio.stopVO(0.3); state.seq = false; clearTimeout(seqTimer); syncDock(); onVOEnd(); }
function onVOEnd() {
  $('speak').classList.remove('on'); $('speak').textContent = '▶ Speak'; showSubs('');
  if (state.seq) {
    const ids = [...audio.lib.values()].filter(x => x.kind === 'vo' && x.url && !x.id.startsWith('old:'));
    const i = ids.findIndex(x => x.id === state.vo);
    const next = ids[(i + 1) % ids.length];
    seqTimer = setTimeout(() => { if (!state.seq) return; state.vo = next.id; $('voSel').value = next.id; speak(); }, 900);
  }
}
audio.onVOEnd = onVOEnd;
function showSubs(t) {
  const s = $('subs');
  if (t && state.G.subs) { s.textContent = t.replace(/…/g, '…'); s.classList.add('on'); } else s.classList.remove('on');
}

let demoRun = 0;
const wait = (s, id) => new Promise(r => setTimeout(() => r(demoRun === id), s * 1000));
async function demo() {
  const id = ++demoRun;
  $('demo').classList.add('on'); $('demo').textContent = 'Demo ■';
  const G = state.G;
  const sayAndWait = async vo => { const d = await speak(vo); return wait(d + 0.8, id); };
  const pt = k => POINTS.find(p => p.key === k);
  while (demoRun === id) {
    setAgent('idle');
    if (!anim.present) { anim.appearAt(pt('front'), G.inStyle, G.inDur); if (!await wait(G.inDur + 0.6, id)) break; }
    if (!await sayAndWait('V6_03')) break;
    anim.moveTo(pt('left'), G.moveStyle, G.moveDur); if (!await wait(G.moveDur + 0.4, id)) break;
    if (!await sayAndWait('V6_10')) break;
    setAgent('listening'); if (!await wait(3.5, id)) break;
    setAgent('thinking'); if (!await wait(2.5, id)) break;
    setAgent('idle');
    anim.moveTo(pt('front'), G.moveStyle, G.moveDur); if (!await wait(G.moveDur + 0.3, id)) break;
    if (!await sayAndWait('V6_06')) break;
    anim.disappear(G.outStyle, G.outDur); if (!await wait(G.outDur + 1.5, id)) break;
  }
}
function stopDemo() { demoRun++; $('demo').classList.remove('on'); $('demo').textContent = 'Demo ▶'; }

// ---------------------------------------------------------------- UI
function setAgent(a) {
  state.agent = a;
  for (const b of document.querySelectorAll('#agent [data-a]')) b.classList.toggle('on', b.dataset.a === a);
}
function selectProposal(m) {
  state.sel = m; save();
  for (const b of $('props').children) b.classList.toggle('on', +b.dataset.m === m);
  const p = PROPOSALS[m];
  $('blurb').innerHTML = `<b>${p.name}</b> — ${p.blurb}`;
  buildLook(); buildUE(); buildPresets(); layoutLabels();
}
function buildLook() {
  const m = state.sel, P = state.P[m];
  const groups = GROUPS.filter(g => (g.m || [1, 2, 3]).includes(m));
  $('lookNote').innerHTML = m === 0
    ? 'These are the real parameter names of <b>M_Alma</b> and <b>BP_Alma_SC</b>. Pick a look below; it starts on the Obra instance (warm).'
    + '<br><span id="curPresets"></span>'
    : `Editing <b>${PROPOSALS[m].name}</b>. Double click a slider to reset it. Hover a row to see its Unreal name.`;
  if (m === 0) {
    const box = $('curPresets');
    for (const name of Object.keys(CURRENT_PRESETS)) {
      const b = el('button', 'chip', name); b.style.margin = '6px 6px 0 0';
      b.onclick = () => { state.P[0] = { ...defaultsFor(0), ...structuredClone(CURRENT_PRESETS[name]) }; save(); buildLook(); toast(name); };
      box.appendChild(b);
    }
  }
  buildGroups($('lookGroups'), groups, k => state.P[state.sel][k], (k, v) => {
    state.P[state.sel][k] = v; save(); buildUEDebounced();
  }, { visible: it => !it.m || it.m.includes(m), openState: lookOpen });
}
const lookOpen = {};
let ueH = 0; const buildUEDebounced = () => { clearTimeout(ueH); ueH = setTimeout(buildUE, 250); };

function buildGlobal() {
  const set = (k, v) => {
    state.G[k] = v; save(); audio.setLevels(state.G);
    if (k === 'presenceOn' || k === 'presenceVol') audio.setPresence(state.G.presenceOn && anim.present, state.S.presence.id, state.G);
    if (k === 'camMode') { cam.yaw = 0; cam.pitch = 0; }
  };
  buildGroups($('soundGroups'), GLOBAL_GROUPS.filter(g => g.key !== 'scene'), k => state.G[k], set, { openState: gOpen });
  buildGroups($('sceneGroups'), GLOBAL_GROUPS.filter(g => g.key === 'scene'), k => state.G[k], set, { openState: { scene: true } });
  buildSlots();
}
const gOpen = { anim: true, levels: false, analysis: false };

function audioOptions(sel, kind, current) {
  sel.innerHTML = '';
  const add = (label, items) => {
    if (!items.length) return;
    const g = el('optgroup'); g.label = label;
    for (const it of items) { const o = el('option', null, it.name + (it.dur ? `  ·  ${it.dur}s` : '')); o.value = it.id; g.appendChild(o); }
    sel.appendChild(g);
  };
  const all = [...audio.lib.values()];
  if (kind === 'vo') {
    add('Added', all.filter(x => x.kind === 'vo' && !x.url));
    add('V6 lines', all.filter(x => x.kind === 'vo' && x.url && !x.id.startsWith('old:')));
    add('Original voice overs', all.filter(x => x.id.startsWith('old:')));
  } else {
    const none = el('option', null, '— silent —'); none.value = ''; sel.appendChild(none);
    add('Added', all.filter(x => !x.url));
    add('Alma effects (ElevenLabs)', all.filter(x => x.kind === 'sfx' && x.url));
    add('Voice lines', all.filter(x => x.kind === 'vo' && x.url && !x.id.startsWith('old:')));
  }
  sel.value = current ?? '';
}
function buildVoSelect() {
  audioOptions($('voSel'), 'vo', state.vo);
  $('voSel').title = audio.lib.get(state.vo)?.text || '';
}
function buildSlots() {
  const box = $('slots'); box.innerHTML = '';
  const rows = [
    ...IN_STYLES.map(s => ['in:' + s.key, 'Entrance · ' + s.name, s.tip]),
    ...OUT_STYLES.map(s => ['out:' + s.key, 'Exit · ' + s.name, s.tip]),
    ...MOVE_STYLES.map(s => ['move:' + s.key, 'Travel · ' + s.name, s.tip]),
    ['presence', 'Presence hum (loop)', 'plays softly while she is in the scene, if enabled in Levels'],
  ];
  for (const [key, name, tip] of rows) {
    const S = state.S[key] || (state.S[key] = { id: '', vol: 1, delay: 0 });
    const d = el('div', 'slot'); d.title = tip;
    const nm = el('span', 'nm', name);
    const play = el('button', 'btn', '▶'); play.style.padding = '2px 9px';
    play.onclick = () => audio.playSFX(S.id, S.vol, 0);
    const sel = el('select'); audioOptions(sel, 'sfx', S.id);
    sel.onchange = () => { S.id = sel.value; save(); };
    const mr = el('div', 'mini-row');
    const mk = (label, min, max, step, k) => {
      const l = el('span', null, label); const r = el('input'); r.type = 'range'; r.min = min; r.max = max; r.step = step; r.value = S[k];
      const n = el('span', 'num', (+S[k]).toFixed(2)); r.oninput = () => { S[k] = +r.value; n.textContent = (+r.value).toFixed(2); save(); };
      mr.append(l, r, n);
    };
    mk('vol', 0, 2, 0.01, 'vol'); mk('delay', -0.5, 1.5, 0.01, 'delay');
    d.append(nm, play, sel, mr);
    box.appendChild(d);
  }
}

function buildUE() {
  const m = state.sel, P = state.P[m];
  const out = { proposal: PROPOSALS[m].name, material: m === 0 ? 'M_Alma (+ BP_Alma_SC)' : 'M_AlmaV2 (proposal)', params: {} };
  for (const g of GROUPS) for (const it of g.items) {
    if (!(g.m || [1, 2, 3]).includes(m) || (it.m && !it.m.includes(m)) || !it.ue || P[it.k] === undefined) continue;
    const v = P[it.k];
    out.params[it.ue + (out.params[it.ue] !== undefined ? '_' + it.k : '')] = Array.isArray(v) ? { r: +v[0].toFixed(4), g: +v[1].toFixed(4), b: +v[2].toFixed(4), a: 1 } : v;
  }
  if (m !== 0) {
    const az = P.lightAz * Math.PI / 180, e = P.lightEl * Math.PI / 180;
    // web (x right, y up, -z fwd) → Unreal (X fwd, Y right, Z up)
    const w = [Math.sin(az) * Math.cos(e), Math.sin(e), Math.cos(az) * Math.cos(e)];
    out.params.LightDir = { x: +(-w[2]).toFixed(4), y: +w[0].toFixed(4), z: +w[1].toFixed(4) };
    out.anim = { entrance: state.G.inStyle, entranceTime: state.G.inDur, exit: state.G.outStyle, exitTime: state.G.outDur, travel: state.G.moveStyle, travelTime: state.G.moveDur };
    out.analysis = { attack: state.G.attack, release: state.G.release, gain: state.G.gain };
  }
  $('ueOut').value = JSON.stringify(out, null, 1);
}
function buildPresets() {
  const sel = $('presetSel'); sel.innerHTML = '';
  const list = state.presets[state.sel] || {};
  const names = Object.keys(list);
  if (!names.length) { const o = el('option', null, '(no presets yet)'); o.value = ''; sel.appendChild(o); }
  for (const n of names) { const o = el('option', null, n); o.value = n; sel.appendChild(o); }
}
function download(blob, name) { const a = el('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }

const meterKeys = [['voice', 'env'], ['lows', 'low'], ['mids', 'mid'], ['highs', 'high'], ['syllable', 'onset'], ['effects', 'sfxEnv']];
function buildDock() {
  const props = $('props');
  for (const p of PROPOSALS) {
    const b = el('button'); b.dataset.m = p.id; b.innerHTML = `${p.name}<small>${p.sub}</small>`;
    b.onclick = () => selectProposal(p.id);
    props.appendChild(b);
  }
  const pts = $('points');
  for (const p of POINTS) {
    const b = el('button', 'chip', p.name); b.dataset.p = p.key;
    b.onclick = () => { audio.ensure(); state.point = p.key; anim.moveTo(p, state.G.moveStyle, state.G.moveDur); syncDock(); };
    pts.appendChild(b);
  }
  const mt = $('meters');
  for (const [n, k] of meterKeys) { mt.append(el('span', null, n)); const m = el('div', 'meter'); m.append(el('i')); m.dataset.k = k; mt.append(m); }
  $('speak').onclick = () => { audio.ensure(); if (audio.speaking) stopSpeak(); else speak(); };
  $('voSel').onchange = () => { state.vo = $('voSel').value; $('voSel').title = audio.lib.get(state.vo)?.text || ''; save(); if (audio.speaking) speak(); };
  $('voLoop').onclick = () => { state.voLoop = !state.voLoop; syncDock(); save(); };
  $('voSeq').onclick = () => { state.seq = !state.seq; syncDock(); if (state.seq && !audio.speaking) speak(); };
  $('appear').onclick = () => { audio.ensure(); anim.appearAt(POINTS.find(p => p.key === state.point) || POINTS[0], state.G.inStyle, state.G.inDur); };
  $('disappear').onclick = () => { audio.ensure(); anim.disappear(state.G.outStyle, state.G.outDur); };
  for (const b of document.querySelectorAll('#agent [data-a]')) b.onclick = () => setAgent(b.dataset.a);
  $('demo').onclick = () => { audio.ensure(); if ($('demo').classList.contains('on')) { stopDemo(); stopSpeak(); } else demo(); };
  for (const b of $('views').children) b.onclick = () => { state.view = b.dataset.v; syncDock(); layoutLabels(); save(); };
  for (const b of $('ptabs').children) b.onclick = () => {
    for (const x of $('ptabs').children) x.classList.toggle('on', x === b);
    for (const s of document.querySelectorAll('.ptab')) s.classList.toggle('on', s.id === 't-' + b.dataset.t);
  };
  // files
  const addFile = async (file, kind) => {
    try { const id = await audio.addFile(file, kind); toast('Added ' + file.name); buildVoSelect(); buildSlots(); if (kind === 'vo') { state.vo = id; $('voSel').value = id; } }
    catch (e) { toast('Could not read that file'); }
  };
  $('voFile').onchange = e => { const f = e.target.files[0]; if (f) addFile(f, 'vo'); e.target.value = ''; };
  $('sfxFile').onchange = e => { const f = e.target.files[0]; if (f) addFile(f, 'sfx'); e.target.value = ''; };
  const stage = $('view');
  stage.addEventListener('dragover', e => { e.preventDefault(); $('drop').classList.add('on'); });
  stage.addEventListener('dragleave', e => { if (e.target === $('drop')) $('drop').classList.remove('on'); });
  stage.addEventListener('drop', e => { e.preventDefault(); $('drop').classList.remove('on'); const f = e.dataTransfer.files[0]; if (f) addFile(f, 'vo'); });
  // save tab
  $('presetSave').onclick = () => {
    const n = prompt('Preset name'); if (!n) return;
    (state.presets[state.sel] ||= {})[n] = structuredClone(state.P[state.sel]); save(); buildPresets(); $('presetSel').value = n; toast('Saved ' + n);
  };
  $('presetLoad').onclick = () => { const n = $('presetSel').value, p = state.presets[state.sel]?.[n]; if (!p) return; state.P[state.sel] = { ...defaultsFor(state.sel), ...structuredClone(p) }; save(); buildLook(); buildUE(); toast('Loaded ' + n); };
  $('presetDel').onclick = () => { const n = $('presetSel').value; if (!n || !state.presets[state.sel]?.[n]) return; delete state.presets[state.sel][n]; save(); buildPresets(); };
  $('resetProp').onclick = () => { state.P[state.sel] = defaultsFor(state.sel); save(); buildLook(); buildUE(); toast('Proposal reset'); };
  $('resetAll').onclick = () => { if (!confirm('Reset every parameter, sound and preset?')) return; const keep = state.sel; state = fresh(); state.sel = keep; save(); rebuildAll(); toast('Everything reset'); };
  $('exportAll').onclick = () => download(new Blob([JSON.stringify(state, null, 1)], { type: 'application/json' }), 'alma-lab-settings.json');
  $('importAll').onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    try { const s = JSON.parse(await f.text()); const fr = fresh(); state = { ...fr, ...s, P: fr.P.map((d, i) => ({ ...d, ...(s.P?.[i] || {}) })), G: { ...fr.G, ...(s.G || {}) }, S: { ...fr.S, ...(s.S || {}) } }; save(); rebuildAll(); toast('Imported'); }
    catch (err) { toast('Not a lab settings file'); }
    e.target.value = '';
  };
  $('shot').onclick = () => { shotPending = true; };
  $('ueCopy').onclick = () => { navigator.clipboard?.writeText($('ueOut').value).then(() => toast('Copied'), () => { $('ueOut').select(); toast('Select and copy'); }); };
}
function syncDock() {
  document.body.classList.toggle('compare', state.view === 'compare');
  for (const b of $('views').children) b.classList.toggle('on', b.dataset.v === state.view);
  $('voLoop').classList.toggle('on', state.voLoop);
  $('voSeq').classList.toggle('on', state.seq);
  for (const b of $('points').children) b.classList.toggle('here', b.dataset.p === state.point);
}
let presentWas = false;
function updateDockLive() {
  const f = audio.f;
  for (const m of $('meters').querySelectorAll('.meter')) m.firstChild.style.width = Math.min(100, (f[m.dataset.k] || 0) * 100) + '%';
  if (anim.present !== presentWas) {
    presentWas = anim.present;
    audio.setPresence(state.G.presenceOn && anim.present, state.S.presence?.id, state.G);
  }
}
function layoutLabels() {
  const L = $('labels'); L.innerHTML = '';
  if (state.view !== 'compare') return;
  const r = canvas.getBoundingClientRect();
  for (let m = 0; m < 4; m++) {
    const d = el('div', 'vl' + (m === state.sel ? ' on' : ''), PROPOSALS[m].name);
    d.style.left = ((m % 2) * r.width / 2 + 12) + 'px';
    d.style.top = (Math.floor(m / 2) * r.height / 2 + (m < 2 ? 58 : 12)) + 'px';
    d.onclick = () => selectProposal(m);
    L.appendChild(d);
  }
}
function rebuildAll() { buildGlobal(); buildVoSelect(); selectProposal(state.sel); syncDock(); setAgent(state.agent); audio.setLevels(state.G); }

// camera drag
let drag = null, wheelH = 0;
canvas.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, yaw: cam.yaw, pitch: cam.pitch }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => {
  if (!drag) return;
  const s = state.G.camMode === 'orbit' ? 0.008 : 0.004;
  cam.yaw = drag.yaw + (state.G.camMode === 'orbit' ? -1 : 1) * (e.clientX - drag.x) * s;
  cam.pitch = Math.max(-1.2, Math.min(1.2, drag.pitch + (e.clientY - drag.y) * s * (state.G.camMode === 'orbit' ? 1 : -1)));
});
canvas.addEventListener('pointerup', () => { drag = null; });
canvas.addEventListener('dblclick', () => { cam.yaw = 0; cam.pitch = 0; cam.dist = 2.3; });
canvas.addEventListener('wheel', e => {
  e.preventDefault();
  if (state.G.camMode === 'orbit') cam.dist = Math.max(0.6, Math.min(8, cam.dist * Math.exp(e.deltaY * 0.001)));
  else { state.G.fov = Math.max(25, Math.min(100, state.G.fov + e.deltaY * 0.02)); clearTimeout(wheelH); wheelH = setTimeout(() => { buildGlobal(); save(); }, 250); }
}, { passive: false });
window.addEventListener('keydown', e => {
  if (e.target.matches('input, select, textarea')) return;
  const k = e.key.toLowerCase();
  if (k === ' ') { e.preventDefault(); $('speak').click(); }
  else if (k === 'a') $('appear').click();
  else if (k === 'd') $('disappear').click();
  else if (k === 'm') { const i = POINTS.findIndex(p => p.key === state.point); $('points').children[(i + 1) % POINTS.length].click(); }
  else if (k === 'c') { state.view = state.view === 'compare' ? 'single' : 'compare'; syncDock(); layoutLabels(); }
  else if ('1234'.includes(k)) selectProposal(+k - 1);
});
window.addEventListener('resize', layoutLabels);

// ---------------------------------------------------------------- boot
(async function boot() {
  try {
    await initGPU();
  } catch (e) { fail(String(e.message || e)); return; }
  try {
    const man = await fetch('./audio-manifest.json').then(r => r.json());
    audio.addLibrary(man);
  } catch (e) { toast('No audio manifest: run tools/alma_lab/build_manifest.py'); }
  buildDock(); rebuildAll();
  // she starts present at the front point, so the page never opens on an empty void
  anim.present = true; anim.out = anim.update(0.016, state.P[state.sel]);
  requestAnimationFrame(frame);
  window.almaLab = { get state() { return state; }, anim, audio, insts, layout, PROPOSALS, integ, ripples,
    scrub: s => { for (let i = 0; i < Math.round(s * 60); i++) { time += 1 / 60; step(1 / 60); } } };   // for debugging in the console
})();
