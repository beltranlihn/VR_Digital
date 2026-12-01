// main.js — Neuron Lab: WebGPU, endless animation. Same split as Unreal:
//   CPU per frame  = the skeleton (neuron.js, ~90 primitives)  -> Unreal: BP / render-target pass
//   GPU per vertex = projection to the isosurface (shaders.js) -> Unreal: WPO Custom node of the material
//   GPU per pixel  = unlit matte shading                       -> Unreal: Emissive
import { PAR, NPRIM, NPIECE, NA, skeleton, buildMesh, prims, own, pieces, arms } from './neuron.js';
import { WGSL } from './shaders.js';
import { TUNNEL_WGSL, buildTunnelMesh, buildDropMesh } from './tunnel.js';
import { TUNNEL2_WGSL, loadTunnel2 } from './tunnel2.js';
import { SCAPE_DEFAULTS, SCAPE_PANEL, createScape } from './scape.js';

const $ = (id) => document.getElementById(id);
const canvas = $('c');
const S = {                                   // live settings (the panel writes here)
  mode: 'random', target: 0.35, smooth: 1.6, tempo: PAR.Tempo, pieces: false, paused: false,
  thickD: 0.9, delta: 0.08, tol: 0.004, oslack: 0.3, nTrace: 10, nBis: 10,
  light: [0.30, -0.55, 0.78], wrap: 0.35,
  thin: [0.47, 0.32, 0.70], lightLo: 0.32, thick: [0.15, 0.11, 0.44], lightAmt: 1.0,
  rim: [0.66, 0.44, 0.78], rimAmt: 0.50, rimPow: 1.8, thickLo: 0.25, thickHi: -0.60, thickMax: 0.85,
  smoothArms: true, blurR: 0.10, seamFix: true, seamReach: 0.06, shadeMode: 1, bright: 1.12, cLight: [0.9173, 0.8867, 1.0], cShadow: [0.0533, 0.0615, 0.2917], lightYaw: -54, lightPitch: 45,
  // tunnel (metres) - the activity opens it, smooths it, brightens it and speeds the flow a little
  // the BLENDER tunnel (tunnel2.js): baked poses blended by a wave that travels toward the viewer. Dark, foggy, deep shadows.
  tunMode: 'clearing', bWaveSpeed: 0.9, bWaveLen: 10, bGain: 2.2, bMorph: 0.03, bFog: 0.11, bFogStart: 1.0, bGamma: 2.0, bCav: 0.75,
  bBright: 1.0, bLit: [0.13, 0.085, 0.30], bShd: [0.003, 0.002, 0.010], bFogC: [0.012, 0.008, 0.030], bLaz: 35, bLaxis: 0.8,
  view: 'seat', tunOn: true, flow: 0.35, R0: 2.4, Lz: 1.5, small: 0.5, bubble: 1.0, bdepth: 0.85, tk: 0.36, wobble: 0.6, drops: 16, pixNormals: true, dropStretch: 1.0,
  fogD: 0.05, fogStart: 2.5, crev: 0.0, crevR: 0.45, glowJ: 0.55, glowR: 0.30, couple: 1.0, tBright: 1.0,
  tLit: [0.72, 0.62, 0.90], tShd: [0.10, 0.09, 0.42], tFog: [0.74, 0.66, 0.88], tGlow: [0.98, 0.84, 0.88], tL: [-0.85, 0.0, 0.30], tLaxis: 0.45,
  neuronAt: [2.3, 0, -0.12], neuronScale: 0.14,
  partOn: true, partCount: 2000, partAmount: 0.35, partSize: 0.03, partDist: 0.06, partTwinkle: 0.6,
};
Object.assign(S, SCAPE_DEFAULTS);                // the Clearing (scape.js): its knobs are the c* keys
const PMAX = 4000;
const cam = { yaw: 20, pitch: 12, dist: 14, tanh: 0.40, syaw: 0, spitch: -3, stanh: 0.85 };   // orbit + seat (VR) cameras
window.__cam = cam;
window.__S = S;

function fail(msg) { $('err').textContent = msg; $('err').style.display = 'block'; }

async function main() {
  if (!navigator.gpu) return fail('WebGPU is not available. Open this page in Chrome or Edge.');
  const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
  if (!adapter) return fail('No WebGPU adapter.');
  const canTime = adapter.features.has('timestamp-query');
  const device = await adapter.requestDevice({ requiredFeatures: canTime ? ['timestamp-query'] : [] });
  device.addEventListener('uncapturederror', (ev) => fail('WebGPU: ' + ev.error.message));   // never fail silently (black frame)
  const ctx = canvas.getContext('webgpu');
  const format = navigator.gpu.getPreferredCanvasFormat();
  ctx.configure({ device, format, alphaMode: 'opaque' });

  const mesh = buildMesh();
  const vbuf = device.createBuffer({ size: mesh.verts.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(vbuf, 0, mesh.verts);
  const ibuf = device.createBuffer({ size: mesh.idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(ibuf, 0, mesh.idx);
  $('stVerts').textContent = (mesh.verts.length / 4).toLocaleString('en');
  $('stTris').textContent = (mesh.idx.length / 3).toLocaleString('en');
  $('stPrims').textContent = NPRIM;

  const ubuf = device.createBuffer({ size: 336, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  const sb = (n) => device.createBuffer({ size: n, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
  const pBuf = sb(prims.byteLength), oBuf = sb(own.byteLength), qBuf = sb(pieces.byteLength), aBuf = sb(arms.byteLength);

  const module = device.createShaderModule({ code: WGSL });
  const info = await module.getCompilationInfo();
  const errs = info.messages.filter(m => m.type === 'error');
  if (errs.length) return fail('Shader: ' + errs.map(m => `${m.lineNum}:${m.linePos} ${m.message}`).join('\n'));
  const pipeline = device.createRenderPipeline({
    layout: 'auto',
    vertex: { module, entryPoint: 'vs', buffers: [{ arrayStride: 16, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x4' }] }] },
    fragment: { module, entryPoint: 'fs', targets: [{ format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' },
    multisample: { count: 4 },
  });
  const entries = [
    { binding: 0, resource: { buffer: ubuf } }, { binding: 1, resource: { buffer: pBuf } }, { binding: 2, resource: { buffer: oBuf } },
    { binding: 3, resource: { buffer: qBuf } }, { binding: 4, resource: { buffer: aBuf } }];
  const bind = device.createBindGroup({ layout: pipeline.getBindGroupLayout(0), entries });

  // contour particles: PMAX quads, each born from a random mesh vertex (4 corners share it), additive, depth-tested
  const pv = new Float32Array(PMAX * 4 * 8), pidx = new Uint32Array(PMAX * 6);
  let seedR = 12345; const rr = () => ((seedR = (seedR * 1664525 + 1013904223) >>> 0) / 4294967296);
  const nV = mesh.verts.length / 4, CORN = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (let i = 0; i < PMAX; i++) {
    const v = Math.floor(rr() * nV), sd = rr();
    for (let c = 0; c < 4; c++) {
      const o = (i * 4 + c) * 8;
      pv.set(mesh.verts.subarray(v * 4, v * 4 + 4), o); pv.set([CORN[c][0], CORN[c][1], sd, 0], o + 4);
    }
    pidx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6);
  }
  const pvb = device.createBuffer({ size: pv.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(pvb, 0, pv);
  const pib = device.createBuffer({ size: pidx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(pib, 0, pidx);
  const ppipe = device.createRenderPipeline({
    layout: 'auto',
    vertex: { module, entryPoint: 'vs_p', buffers: [{ arrayStride: 32, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x4' }, { shaderLocation: 1, offset: 16, format: 'float32x4' }] }] },
    fragment: { module, entryPoint: 'fs_p', targets: [{ format, blend: {
      color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'zero', dstFactor: 'one', operation: 'add' } } }] },   // translucent (premultiplied), not additive
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'less' },
    multisample: { count: 4 },
  });
  const pbind = device.createBindGroup({ layout: ppipe.getBindGroupLayout(0), entries });

  // ---- the tunnel: fixed tube mesh, its own pipeline and uniforms
  const tm = buildTunnelMesh();
  const tvb = device.createBuffer({ size: tm.verts.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(tvb, 0, tm.verts);
  const tib = device.createBuffer({ size: tm.idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(tib, 0, tm.idx);
  const tubuf = device.createBuffer({ size: 240, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  const tmod = device.createShaderModule({ code: TUNNEL_WGSL });
  const tinfo = await tmod.getCompilationInfo();
  const terrs = tinfo.messages.filter(mm => mm.type === 'error');
  if (terrs.length) return fail('Tunnel shader: ' + terrs.map(mm => `${mm.lineNum}:${mm.linePos} ${mm.message}`).join(' | '));
  const tpipe = device.createRenderPipeline({
    layout: 'auto',
    vertex: { module: tmod, entryPoint: 'vs_t', buffers: [{ arrayStride: 8, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x2' }] }] },
    fragment: { module: tmod, entryPoint: 'fs_t', targets: [{ format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' },
    multisample: { count: 4 },
  });
  let tbind = null;   // created below, once the drops buffer exists (the shared fragment shader reads the drops)
  // ---- the Blender tunnel
  let t2 = null, t2pipe = null, t2bind = null, t2phase = 0, t2morph = 0;
  const t2uni = new Float32Array(48);
  const t2buf = device.createBuffer({ size: 192, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  try {
    t2 = await loadTunnel2(device);
    const t2mod = device.createShaderModule({ code: TUNNEL2_WGSL });
    const ci = await t2mod.getCompilationInfo();
    const ce = ci.messages.filter(mm => mm.type === 'error');
    if (ce.length) throw new Error('Blender tunnel shader: ' + ce.map(mm => `${mm.lineNum}:${mm.linePos} ${mm.message}`).join(' | '));
    t2pipe = device.createRenderPipeline({
      layout: 'auto',
      vertex: { module: t2mod, entryPoint: 'vs_b', buffers: [t2.layout] },
      fragment: { module: t2mod, entryPoint: 'fs_b', targets: [{ format }] },
      primitive: { topology: 'triangle-list', cullMode: 'none' },
      depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' },
      multisample: { count: 4 },
    });
    t2bind = device.createBindGroup({ layout: t2pipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: t2buf } }] });
    $('stTverts').textContent = t2.head.n.toLocaleString('en') + ' (Blender)';
  } catch (err) { console.warn(err); if (S.tunMode === 'blender') S.tunMode = 'field'; $('t2msg').textContent = String(err.message || err); }
  // ---- the Clearing (scape.js): layered masses from Blender. If its data is missing, fall back to the tunnels.
  let sc = null;
  try { sc = await createScape(device, format); }
  catch (err) { console.warn(err); if (S.tunMode === 'clearing') S.tunMode = t2 ? 'blender' : 'field'; $('cmsg').textContent = String(err.message || err); }
  setTunMode(S.tunMode);

  // drops: their own little meshes
  const NDROP = 16;
  const dm = buildDropMesh(NDROP, 4);
  const dvb = device.createBuffer({ size: dm.verts.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(dvb, 0, dm.verts);
  const dib = device.createBuffer({ size: dm.idx.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(dib, 0, dm.idx);
  const dropData = new Float32Array(NDROP * 12);
  const dbuf = device.createBuffer({ size: dropData.byteLength, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
  const dpipe = device.createRenderPipeline({
    layout: 'auto',
    vertex: { module: tmod, entryPoint: 'vs_d', buffers: [{ arrayStride: 16, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x4' }] }] },
    fragment: { module: tmod, entryPoint: 'fs_d', targets: [{ format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    // drawn a hair BEHIND: where the drop's skin and the wall's coincide (the union has settled), the wall wins: no fringe.
    // In Unreal: push the drop's vertices ~2 mm/m away from the camera in the WPO (no pixel depth offset on Quest).
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less', depthBias: 600, depthBiasSlopeScale: 2.0 },
    multisample: { count: 4 },
  });
  const dbind = device.createBindGroup({ layout: dpipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: tubuf } }, { binding: 1, resource: { buffer: dbuf } }] });
  tbind = device.createBindGroup({ layout: tpipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: tubuf } }, { binding: 1, resource: { buffer: dbuf } }] });
  const DROPR = Array.from({ length: NDROP }, (_, i) => { const h = (k) => { const x = Math.sin((i + 1) * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
    // sizes: a few big round bubbles, many small ones; 'base' = how much it already sits out of the wall, 'amp' = how far it stretches
    return { x0: (i + h(1) * 0.8) * 36 / NDROP, th: h(2) * 6.283, r: 0.18 + 0.27 * h(3), sp: 0.7 + 0.6 * h(4), ph: h(5) * 6.283,
             base: 0.10 + 0.30 * h(6), amp: 0.35 + 0.65 * h(7) }; });
  if (!t2) $('stTverts').textContent = (tm.verts.length / 2).toLocaleString('en');
  const tvText = { clearing: sc ? sc.verts.toLocaleString('en') + ' (Clearing, ' + sc.tris.toLocaleString('en') + ' tris)' : '–',
    blender: t2 ? t2.head.n.toLocaleString('en') + ' (Blender)' : '–', field: (tm.verts.length / 2).toLocaleString('en') };
  let flowPhase = 0;
  const NCELLS = Math.max(6, Math.round(2 * Math.PI * S.R0 / S.Lz));   // fixed: changing it would re-cut the walls

  // timestamps: [0,1] tunnel pass, [2,3] neuron pass
  let qs, qRes, qRead, qBusy = false, gpuMs = 0, gpuT = 0;
  if (canTime) {
    qs = device.createQuerySet({ type: 'timestamp', count: 4 });
    qRes = device.createBuffer({ size: 32, usage: GPUBufferUsage.QUERY_RESOLVE | GPUBufferUsage.COPY_SRC });
    qRead = device.createBuffer({ size: 32, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ });
  } else $('stGpu').textContent = 'n/a';

  let msaa, depth, W = 0, H = 0;
  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.floor(canvas.clientWidth * dpr)), h = Math.max(1, Math.floor(canvas.clientHeight * dpr));
    if (w === W && h === H) return;
    W = w; H = h; canvas.width = w; canvas.height = h;
    msaa?.destroy(); depth?.destroy();
    msaa = device.createTexture({ size: [w, h], sampleCount: 4, format, usage: GPUTextureUsage.RENDER_ATTACHMENT });
    depth = device.createTexture({ size: [w, h], sampleCount: 4, format: 'depth24plus', usage: GPUTextureUsage.RENDER_ATTACHMENT });
  };

  // ---- activity: the sensor signal arrives 0..1, already smoothed; here a spring smooths the knob or the random signal
  let act = S.target, actV = 0, shapeT = 40, rndNext = 0, rndTarget = 0.5, last = performance.now(), frames = 0, fpsT = last;
  const uni = new Float32Array(84);
  const tuni = new Float32Array(60);

  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.1); last = now;
    resize();
    if (window.__setT !== undefined) { shapeT = window.__setT; window.__setT = undefined; }   // test hook: jump the shape clock
    if (!S.paused) {
      shapeT += dt * S.tempo;                               // integrated: changing Tempo never jumps
      if (S.mode === 'random') {
        if (now > rndNext) { rndTarget = Math.min(1, Math.max(0, 0.5 + (Math.random() - 0.5) * 1.15)); rndNext = now + 2000 + Math.random() * 4500; }
        S.target = rndTarget; $('act').value = rndTarget; $('actVal').textContent = rndTarget.toFixed(2);
      }
      const w = 2.0 / Math.max(S.smooth, 0.05);              // critically damped spring
      actV += ((S.target - act) * w * w - 2 * w * actV) * dt; act += actV * dt;
    }
    $('meter').style.width = (Math.min(Math.max(act, 0), 1) * 100).toFixed(1) + '%';
    $('actNow').textContent = act.toFixed(2);

    const t0 = performance.now();
    const Rc = skeleton(act, shapeT);
    const cpuMs = performance.now() - t0;
    device.queue.writeBuffer(pBuf, 0, prims); device.queue.writeBuffer(oBuf, 0, own);
    device.queue.writeBuffer(qBuf, 0, pieces); device.queue.writeBuffer(aBuf, 0, arms);

    // camera (Unreal axes: X forward, Z up; left-handed: right = up x forward)
    let eye, f, tanh;
    if (S.view === 'seat') {                               // seated in the tunnel; dragging = turning the head
      const y = cam.syaw * Math.PI / 180, p = cam.spitch * Math.PI / 180;
      eye = [0, 0, 0]; f = [Math.cos(p) * Math.cos(y), Math.cos(p) * Math.sin(y), Math.sin(p)]; tanh = cam.stanh;
    } else {
      const y = cam.yaw * Math.PI / 180, p = cam.pitch * Math.PI / 180;
      eye = [-cam.dist * Math.cos(p) * Math.cos(y), -cam.dist * Math.cos(p) * Math.sin(y), cam.dist * Math.sin(p)];
      f = norm3([-eye[0], -eye[1], -eye[2]]); tanh = cam.tanh;
    }
    const r = norm3(cross([0, 0, 1], f)), uu = cross(f, r);
    const asp = W / H, sx = 1 / (tanh * asp), sy = 1 / tanh, n = 0.05, fa = 120, A = fa / (fa - n), B = -fa * n / (fa - n);
    const rows = [[...r.map(x => x * sx), -dot3(r, eye) * sx], [...uu.map(x => x * sy), -dot3(uu, eye) * sy],
                  [...f.map(x => x * A), -A * dot3(f, eye) + B], [...f, -dot3(f, eye)]];
    for (let c = 0; c < 4; c++) for (let rr = 0; rr < 4; rr++) uni[c * 4 + rr] = rows[rr][c];
    uni.set([...eye, 0], 16);
    uni.set([NPRIM, S.thickD * Rc, S.delta, S.tol], 20);
    uni.set([S.oslack, S.diag ? 2 : (S.pieces ? 1 : 0), S.nTrace, S.nBis], 24);
    uni.set([...S.light, S.wrap], 28);
    uni.set([...S.thin, S.lightLo], 32);
    uni.set([...S.thick, S.lightAmt], 36);
    uni.set([...S.rim, S.rimAmt], 40);
    uni.set([S.rimPow, S.thickLo, S.thickHi, S.thickMax], 44);
    uni.set([...r, shapeT], 48);
    uni.set([...uu, S.partSize], 52);
    uni.set([S.partAmount, S.partDist, S.partTwinkle, S.seamReach], 56);
    uni.set([S.shadeMode, S.bright, S.smoothArms ? 1 : 0, S.seamFix ? 1 : 0], 60);
    uni.set([...S.cLight, 0], 64);
    uni.set([...S.cShadow, 0], 68);
    const ly = S.lightYaw * Math.PI / 180, lp = S.lightPitch * Math.PI / 180;
    uni.set([Math.cos(lp) * Math.cos(ly), Math.cos(lp) * Math.sin(ly), Math.sin(lp), 0], 72);
    uni.set([S.blurR, 0, 0, 0], 76);
    const seat = S.view === 'seat';
    uni.set(seat ? [...S.neuronAt, S.neuronScale] : [0, 0, 0, 1], 80);
    device.queue.writeBuffer(ubuf, 0, uni);

    // tunnel uniforms: the activity opens it, smooths it, brightens it and speeds the flow a little
    const ca = (act - 0.5) * S.couple;
    if (!S.paused) flowPhase += dt * S.flow * (1 + 0.35 * ca);
    tuni.set(uni.subarray(0, 16), 0);
    tuni.set([...eye, shapeT], 16);
    tuni.set([S.R0 * (1 + 0.22 * ca), S.Lz, NCELLS, flowPhase], 20);
    tuni.set([S.bubble * (1 - 0.25 * ca), S.bdepth, S.tk * (1 + 0.5 * ca), S.wobble], 24);
    tuni.set([S.fogD * (1 - 0.3 * ca), S.fogStart, 0, S.crevR], 28);
    tuni.set([...S.tLit, S.tBright * (1 + 0.12 * ca)], 32);
    tuni.set([...S.tShd, S.glowJ * (1 + 0.25 * ca)], 36);
    tuni.set([...S.tFog, S.glowR], 40);
    tuni.set([...S.tL, S.tLaxis], 44);
    tuni.set([...S.tGlow, S.small], 48);
    tuni.set([0, 0, 0, 0], 52);                                  // the seat (in Unreal: the head position)
    tuni.set([S.pixNormals ? 1 : 0, 0, 0, 0], 56);
    device.queue.writeBuffer(tubuf, 0, tuni);
    // drops: each slides with the flow (wrapping far ahead, in the fog), swells out of the wall, stretches a neck, almost lets go
    const R0e = S.R0 * (1 + 0.22 * ca);
    for (let i = 0; i < NDROP; i++) {
      const D = DROPR[i];
      const x = ((((D.x0 - flowPhase) % 36) + 36) % 36) - 6;
      const th = D.th + 0.25 * Math.sin(shapeT * 0.05 + D.ph);
      const cyc = 0.5 - 0.5 * Math.cos(shapeT * 0.09 * D.sp + D.ph);            // slow swell and return
      const e = (D.base + D.amp * Math.pow(cyc, 1.4)) * S.dropStretch * (0.8 + 0.4 * act);
      const rdr = D.r * (1 - 0.12 * e);
      const cr = R0e - rdr * (0.15 + 1.75 * e);                                  // centre radius: moves in from the wall
      const nr = 0.5 * (R0e + cr + rdr * 0.2), rn = rdr * (0.55 - 0.15 * e);    // the neck, between the drop and the wall
      const k = rdr * (0.55 + 0.25 * e);
      const cth = Math.cos(th), sth = Math.sin(th), xs = x + 0.15 * Math.sin(shapeT * 0.07 + D.ph);
      dropData.set([x, cr * cth, cr * sth, rdr, xs, nr * cth, nr * sth, rn, k, 0, 0, 0], i * 12);
    }
    device.queue.writeBuffer(dbuf, 0, dropData);
    // Blender tunnel uniforms: the wave travels toward the viewer; the activity speeds it up and opens the light a little
    if (t2) {
      if (!S.paused) { t2phase += dt * S.bWaveSpeed * (1 + 0.5 * ca); t2morph += dt * S.bMorph; }
      t2uni.set(uni.subarray(0, 16), 0);
      t2uni.set([...eye, shapeT], 16);
      t2uni.set([t2phase, S.bWaveLen, t2morph, S.bGain * (1 + 0.3 * ca)], 20);
      t2uni.set([...S.bLit, S.bBright * (1 + 0.15 * ca)], 24);
      t2uni.set([...S.bShd, S.bGamma], 28);
      t2uni.set([...S.bFogC, S.bFog * (1 - 0.25 * ca)], 32);
      const az = S.bLaz * Math.PI / 180;                 // side light: angle around the tunnel axis
      t2uni.set([0.25, 0.6 * Math.sin(az), 0.6 * Math.cos(az), S.bLaxis], 36);
      t2uni.set([S.bFogStart, S.bCav, 17.0, 0], 40);
      device.queue.writeBuffer(t2buf, 0, t2uni);
    }

    const clearing = seat && S.tunOn && S.tunMode === 'clearing' && sc;
    if (clearing) sc.update(uni.subarray(0, 16), eye, r, uu, f, tanh, asp, S, act, dt, S.paused);
    if (frames === 0) $('stTverts').textContent = tvText[S.tunMode] || '–';
    const enc = device.createCommandEncoder();
    const fogS = S.tFog.map(c => c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);
    const blender = !clearing && seat && S.tunOn && S.tunMode === 'blender' && t2;
    const fogB = S.bFogC.map(c => c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);
    const clear = blender ? { r: fogB[0], g: fogB[1], b: fogB[2], a: 1 } : seat && S.tunOn ? { r: fogS[0], g: fogS[1], b: fogS[2], a: 1 } : { r: 7 / 255, g: 8 / 255, b: 14 / 255, a: 1 };
    const tpass = enc.beginRenderPass({
      colorAttachments: [{ view: msaa.createView(), clearValue: clear, loadOp: 'clear', storeOp: 'store' }],
      depthStencilAttachment: { view: depth.createView(), depthClearValue: 1, depthLoadOp: 'clear', depthStoreOp: 'store' },
      ...(qs ? { timestampWrites: { querySet: qs, beginningOfPassWriteIndex: 0, endOfPassWriteIndex: 1 } } : {}),
    });
    if (clearing) {
      sc.draw(tpass, S);                                   // sky from the haze, the layers near to far, the motes
    } else if (blender) {
      tpass.setPipeline(t2pipe); tpass.setBindGroup(0, t2bind);
      tpass.setVertexBuffer(0, t2.vb); tpass.setIndexBuffer(t2.ib, 'uint32');
      tpass.drawIndexed(t2.count);
    } else if (seat && S.tunOn) {
      tpass.setPipeline(tpipe); tpass.setBindGroup(0, tbind);
      tpass.setVertexBuffer(0, tvb); tpass.setIndexBuffer(tib, 'uint32');
      tpass.drawIndexed(tm.idx.length);
      const nd = Math.min(NDROP, Math.round(S.drops));
      if (nd > 0) { tpass.setPipeline(dpipe); tpass.setBindGroup(0, dbind); tpass.setVertexBuffer(0, dvb); tpass.setIndexBuffer(dib, 'uint32'); tpass.drawIndexed(nd * dm.perDrop); }
    }
    tpass.end();
    const pass = enc.beginRenderPass({
      colorAttachments: [{ view: msaa.createView(), resolveTarget: ctx.getCurrentTexture().createView(), loadOp: 'load', storeOp: 'discard' }],
      depthStencilAttachment: { view: depth.createView(), depthLoadOp: 'load', depthStoreOp: 'discard' },
      ...(qs ? { timestampWrites: { querySet: qs, beginningOfPassWriteIndex: 2, endOfPassWriteIndex: 3 } } : {}),
    });
    pass.setPipeline(pipeline); pass.setBindGroup(0, bind);
    pass.setVertexBuffer(0, vbuf); pass.setIndexBuffer(ibuf, 'uint32');
    pass.drawIndexed(mesh.idx.length);
    if (S.partOn && S.partCount > 0) {
      pass.setPipeline(ppipe); pass.setBindGroup(0, pbind);
      pass.setVertexBuffer(0, pvb); pass.setIndexBuffer(pib, 'uint32');
      pass.drawIndexed(Math.min(PMAX, Math.round(S.partCount)) * 6);
    }
    pass.end();
    const readNow = qs && !qBusy && frames % 20 === 0;
    if (readNow) { enc.resolveQuerySet(qs, 0, 4, qRes, 0); enc.copyBufferToBuffer(qRes, 0, qRead, 0, 32); }
    device.queue.submit([enc.finish()]);
    if (window.__capNext) { const cb = window.__capNext; window.__capNext = null; canvas.toBlob(cb, 'image/png'); }   // Save image (same task as the draw)
    if (readNow) {
      qBusy = true;
      qRead.mapAsync(GPUMapMode.READ).then(() => {
        const t = new BigUint64Array(qRead.getMappedRange());
        const mt = Number(t[1] - t[0]) / 1e6, ms = Number(t[3] - t[2]) / 1e6;
        if (ms > 0 && ms < 1000) gpuMs = gpuMs ? gpuMs * 0.7 + ms * 0.3 : ms;
        if (mt >= 0 && mt < 1000) gpuT = gpuT ? gpuT * 0.7 + mt * 0.3 : mt;
        qRead.unmap(); qBusy = false; $('stGpu').textContent = gpuMs.toFixed(2) + ' ms'; $('stGpuT').textContent = gpuT.toFixed(2) + ' ms';
      }).catch(() => { qBusy = false; });
    }
    frames++;
    if (now - fpsT > 500) { $('stFps').textContent = (frames * 1000 / (now - fpsT)).toFixed(0); $('stCpu').textContent = cpuMs.toFixed(2) + ' ms'; frames = 0; fpsT = now; }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm3 = (a) => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };

// ---- panel
function setMode(m) {
  S.mode = m;
  document.querySelectorAll('[data-mode]').forEach(b => b.classList.toggle('on', b.dataset.mode === m));
  $('act').disabled = m === 'random';
}
function bindSlider(id, key, fmt = (v) => v.toFixed(2)) {
  const el = $(id), out = $(id + 'Val');
  const upd = () => { S[key] = parseFloat(el.value); if (out) out.textContent = fmt(S[key]); };
  el.addEventListener('input', upd); el.addEventListener('dblclick', () => { el.value = el.defaultValue; upd(); }); upd();
}
document.querySelectorAll('[data-mode]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));
$('act').addEventListener('input', () => { setMode('manual'); S.target = parseFloat($('act').value); $('actVal').textContent = S.target.toFixed(2); });
document.querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => {
  setMode('manual'); S.target = parseFloat(b.dataset.act); $('act').value = S.target; $('actVal').textContent = S.target.toFixed(2);
}));
bindSlider('smooth', 'smooth', v => v.toFixed(1) + ' s');
bindSlider('tempo', 'tempo', v => v.toFixed(2) + '×');
// ---- shading: two colours (Breath metaball) or thickness
const lin2hex = (c) => '#' + c.map(x => { x = Math.min(Math.max(x, 0), 1); const s = x <= 0.0031308 ? x * 12.92 : 1.055 * Math.pow(x, 1 / 2.4) - 0.055; return Math.round(s * 255).toString(16).padStart(2, '0'); }).join('');
const hex2lin = (h) => [1, 3, 5].map(i => { const s = parseInt(h.slice(i, i + 2), 16) / 255; return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); });
function setShade(m) {
  S.shadeMode = m;
  document.querySelectorAll('[data-shade]').forEach(b => b.classList.toggle('on', +b.dataset.shade === m));
  $('twoCol').style.display = m === 1 ? '' : 'none';
}
document.querySelectorAll('[data-shade]').forEach(b => b.addEventListener('click', () => setShade(+b.dataset.shade)));
for (const [id, key] of [['cLight', 'cLight'], ['cShadow', 'cShadow']]) {
  $(id).value = lin2hex(S[key]); $(id).defaultValue = $(id).value;
  $(id).addEventListener('input', () => { S[key] = hex2lin($(id).value); });
}
bindSlider('bright', 'bright');
bindSlider('lightYaw', 'lightYaw', v => v.toFixed(0) + '°');
bindSlider('lightPitch', 'lightPitch', v => v.toFixed(0) + '°');
$('resetCol').addEventListener('click', () => {
  S.cLight = [0.9173, 0.8867, 1.0]; S.cShadow = [0.0533, 0.0615, 0.2917];
  $('cLight').value = lin2hex(S.cLight); $('cShadow').value = lin2hex(S.cShadow);
  for (const id of ['bright', 'lightYaw', 'lightPitch']) { $(id).value = $(id).defaultValue; $(id).dispatchEvent(new Event('input')); }
});
setShade(1);
// ---- tunnel panel
function setView(v) {
  S.view = v;
  document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('on', b.dataset.view === v));
  $('tunBox').style.display = v === 'seat' ? '' : 'none';
}
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => setView(b.dataset.view)));
$('pixN').addEventListener('click', () => { S.pixNormals = !S.pixNormals; $('pixN').classList.toggle('on', S.pixNormals); });
$('tunOn').addEventListener('click', () => { S.tunOn = !S.tunOn; $('tunOn').classList.toggle('on', S.tunOn); $('tunOn').textContent = S.tunOn ? 'Tunnel on' : 'Tunnel off'; });
bindSlider('flow', 'flow', v => v.toFixed(2) + ' m/s');
bindSlider('R0', 'R0', v => v.toFixed(2) + ' m');
bindSlider('bubble', 'bubble');
bindSlider('bdepth', 'bdepth');
bindSlider('tk', 'tk', v => v.toFixed(2) + ' m');
bindSlider('fogD', 'fogD', v => v.toFixed(3));
bindSlider('glowJ', 'glowJ');
bindSlider('glowR', 'glowR');
bindSlider('small', 'small');
bindSlider('wobble', 'wobble');
bindSlider('drops', 'drops', v => v.toFixed(0));
bindSlider('dropStretch', 'dropStretch');
bindSlider('couple', 'couple');
bindSlider('tBright', 'tBright');
for (const [id, key] of [['tLit', 'tLit'], ['tShd', 'tShd'], ['tFog', 'tFog'], ['tGlow', 'tGlow']]) {
  $(id).value = lin2hex(S[key]); $(id).defaultValue = $(id).value;
  $(id).addEventListener('input', () => { S[key] = hex2lin($(id).value); });
}
setView('seat');
// ---- Blender tunnel panel
function setTunMode(v) {
  S.tunMode = v;
  document.querySelectorAll('[data-tun]').forEach(b => b.classList.toggle('on', b.dataset.tun === v));
  $('bBox').style.display = v === 'blender' ? '' : 'none'; $('fieldBox').style.display = v === 'field' ? '' : 'none';
  $('cBox').style.display = v === 'clearing' ? '' : 'none';
}
document.querySelectorAll('[data-tun]').forEach(b => b.addEventListener('click', () => setTunMode(b.dataset.tun)));
bindSlider('bWaveSpeed', 'bWaveSpeed', v => v.toFixed(2) + ' m/s');
bindSlider('bWaveLen', 'bWaveLen', v => v.toFixed(0) + ' m');
bindSlider('bGain', 'bGain', v => v.toFixed(2) + '×');
bindSlider('bMorph', 'bMorph', v => v.toFixed(3));
bindSlider('bFog', 'bFog', v => v.toFixed(3));
bindSlider('bGamma', 'bGamma');
bindSlider('bCav', 'bCav');
bindSlider('bBright', 'bBright');
bindSlider('bLaxis', 'bLaxis');
bindSlider('bLaz', 'bLaz', v => v.toFixed(0) + '°');
for (const [id, key] of [['bLitC', 'bLit'], ['bShdC', 'bShd'], ['bFogCC', 'bFogC']]) {
  $(id).value = lin2hex(S[key]); $(id).defaultValue = $(id).value;
  $(id).addEventListener('input', () => { S[key] = hex2lin($(id).value); });
}
// ---- Clearing panel: built from the spec in scape.js, same controls as the rest (bindSlider / colour pickers)
{
  const box = $('cKnobs');
  for (const [title, items] of SCAPE_PANEL) {
    const h = document.createElement('h3'); h.textContent = title; h.style.marginTop = '14px'; box.appendChild(h);
    let cols = null;
    for (const [kind, key, label, min, max, step, unit] of items) {
      if (kind === 'col') {
        if (!cols || cols.childElementCount >= 3) { cols = document.createElement('div'); cols.className = 'cols'; cols.style.marginTop = '6px'; box.appendChild(cols); }
        const lab = document.createElement('label'); lab.className = 'col';
        lab.innerHTML = `<span>${label}</span><input id="${key}" type="color">`; cols.appendChild(lab);
        const el = lab.querySelector('input'); el.value = lin2hex(S[key]); el.defaultValue = el.value;
        el.addEventListener('input', () => { S[key] = hex2lin(el.value); });
      } else {
        cols = null;
        const row = document.createElement('div'); row.className = 'row-top'; row.innerHTML = `<span>${label}</span><b id="${key}Val"></b>`; box.appendChild(row);
        const el = document.createElement('input'); el.type = 'range'; el.id = key; el.min = min; el.max = max; el.step = step;
        el.value = S[key]; el.defaultValue = el.value; box.appendChild(el);
        const dec = step >= 1 ? 0 : step >= 0.1 ? 1 : step >= 0.01 ? 2 : 3;
        bindSlider(key, key, v => v.toFixed(dec) + unit);
      }
    }
  }
  $('cMotesOn').addEventListener('click', () => { S.cMotesOn = !S.cMotesOn; $('cMotesOn').classList.toggle('on', S.cMotesOn); $('cMotesOn').textContent = S.cMotesOn ? 'Motes on' : 'Motes off'; });
  $('cReset').addEventListener('click', () => {
    Object.assign(S, SCAPE_DEFAULTS);
    for (const [, items] of SCAPE_PANEL) for (const [kind, key] of items) {
      if (kind === 'col') $(key).value = lin2hex(S[key]); else { $(key).value = S[key]; $(key).dispatchEvent(new Event('input')); }
    }
  });
}
setTunMode(S.tunMode);
$('smoothArms').addEventListener('click', () => { S.smoothArms = !S.smoothArms; $('smoothArms').classList.toggle('on', S.smoothArms); });
bindSlider('partCount', 'partCount', v => v.toFixed(0));
bindSlider('partAmount', 'partAmount');
bindSlider('partSize', 'partSize', v => v.toFixed(3));
bindSlider('partDist', 'partDist', v => v.toFixed(3));
bindSlider('partTwinkle', 'partTwinkle');
$('partOn').addEventListener('click', () => { S.partOn = !S.partOn; $('partOn').classList.toggle('on', S.partOn); $('partOn').textContent = S.partOn ? 'Particles on' : 'Particles off'; });
$('pieces').addEventListener('click', () => { S.pieces = !S.pieces; $('pieces').classList.toggle('on', S.pieces); });
$('save').addEventListener('click', () => {
  window.__capNext = (blob) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'neuron-' + Date.now() + '.png'; a.click(); };
});
$('pause').addEventListener('click', () => { S.paused = !S.paused; $('pause').classList.toggle('on', S.paused); $('pause').textContent = S.paused ? 'Play' : 'Pause'; });
window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  if (e.code === 'Space') { e.preventDefault(); $('pause').click(); }
  else if (e.key === 'p' || e.key === 'P') $('pieces').click();
  else if (e.key === 'r' || e.key === 'R') setMode('random');
  else if ('12345'.includes(e.key)) { const v = (parseInt(e.key) - 1) / 4; setMode('manual'); S.target = v; $('act').value = v; $('actVal').textContent = v.toFixed(2); }
});
// orbit camera
let drag = null;
canvas.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', (e) => {
  if (!drag) return;
  if (S.view === 'seat') { cam.syaw += (e.clientX - drag.x) * 0.15; cam.spitch = Math.max(-85, Math.min(85, cam.spitch - (e.clientY - drag.y) * 0.15)); }
  else { cam.yaw -= (e.clientX - drag.x) * 0.3; cam.pitch = Math.max(-80, Math.min(80, cam.pitch + (e.clientY - drag.y) * 0.3)); }
  drag = { x: e.clientX, y: e.clientY };
});
canvas.addEventListener('pointerup', () => { drag = null; });
canvas.addEventListener('wheel', (e) => { e.preventDefault(); if (S.view === 'seat') { cam.stanh = Math.max(0.35, Math.min(1.4, cam.stanh * Math.exp(e.deltaY * 0.001))); return; } cam.dist = Math.max(5, Math.min(40, cam.dist * Math.exp(e.deltaY * 0.001))); }, { passive: false });
canvas.addEventListener('dblclick', () => { cam.yaw = 20; cam.pitch = 12; cam.dist = 14; cam.syaw = 0; cam.spitch = -3; });
setMode('random');
main().catch(e => fail(String(e && e.stack || e)));
