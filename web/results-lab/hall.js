// hall.js — the Hall (web/hall-lab, version B "Bowl", Beltrán's values) drawn inside the Results Lab, unchanged: the same
// geometry (room.js, base.js), the same shader and the same uniforms as hall-lab's render(). Only the room, the base, the
// glass of the oculus, the beam and the dust are drawn (no entrance, no portal, no Alma, no scan platform).
// If this browser has the Hall Lab's values saved (hallLab.v10, same origin), it uses them; otherwise the B defaults.
import { defaults } from '../hall-lab/schema.js';
import { uniformLayout, shaderCode } from '../hall-lab/shaders.js';
import { buildRoom } from '../hall-lab/room.js';
import { buildBase, BASE as BDIM, plateY0 } from '../hall-lab/base.js';
import { entranceFrame } from '../hall-lab/entrance.js';
import { defaults as portalDefaults } from '../portal-lab/schema.js';

export let HP = defaults('B');
try { const s = JSON.parse(localStorage.getItem('hallLab.v10') || 'null'); if (s && s.V && s.V.B) HP = { ...defaults('B'), ...s.V.B, ver: 'B' }; } catch (e) { }
let PP = portalDefaults();
try { const s = JSON.parse(localStorage.getItem('portalLab.v1') || 'null'); if (s && s.P) PP = { ...PP, ...s.P }; } catch (e) { }

// Alma and the scan platform are not drawn here, but the shader's uniforms want values (hall-lab's constants)
const ALMA = { shapeAmp: 0.12, shapeFreq: 2.2, shapeSpeed: 0.55, detail: 0.73, lightAz: -69, lightEl: 28, wrap: 0.25,
  midPos: 0.55, termPos: 0.3, termWidth: 0.15, termStr: 0.45, rimPow: 4.05, rimStr: 0.32, ambAmt: 0.12, floatAmt: 0.032, floatSpeed: 0.32,
  cols: [[0.6654, 0.7758, 1], [0.2747, 0.4342, 0.855], [0.0762, 0.1022, 0.5841], [0.2582, 0.2016, 0.8714], [0.7157, 0.8308, 1], [0.6584, 0.7758, 1], [0.1878, 0.227, 0.6308]] };

let device, layout, pipes, inst, room = null, roomInfo = null, base = null, motes = null;
const vbOf = a => { const b = device.createBuffer({ size: a.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(b, 0, a); return b; };
const ibOf = a => { const b = device.createBuffer({ size: Math.max(4, a.byteLength), usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); if (a.byteLength) device.queue.writeBuffer(b, 0, a); return { ib: b, count: a.length }; };
const put = (name, vals, idx = 0) => inst.data.set(vals, layout.off[name] + idx * 4);

export async function init(dev, format, SAMPLES) {
  device = dev;
  layout = uniformLayout();
  const code = shaderCode(layout.wgsl);
  const module = device.createShaderModule({ code });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('Hall WGSL:\n' + errs.map(m => `line ${m.lineNum}: ${m.message}`).join('\n'));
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
    main: mk('vs_main', 'fs_main', vbuf),
    glass: mk('vs_main', 'fs_glass', vbuf, { blend: over, nodw: true }),
    beam: mk('vs_main', 'fs_beam', vbuf, { blend: over, nodw: true }),
    mote: mk('vs_mote', 'fs_mote', [{ arrayStride: 32, stepMode: 'instance', attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x4' }, { shaderLocation: 1, offset: 16, format: 'float32x4' }] }], { blend: over, nodw: true }),
  };
  const data = new Float32Array(layout.floats);
  const buf = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  const sampler = device.createSampler({ magFilter: 'linear', minFilter: 'linear' });
  const dummy = device.createTexture({ size: [1, 1], format: 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
  device.queue.writeTexture({ texture: dummy }, new Uint8Array([0, 0, 0, 0]), { bytesPerRow: 4 }, [1, 1]);
  inst = { data, buf, bind: device.createBindGroup({ layout: bgl, entries: [
    { binding: 0, resource: { buffer: buf } }, { binding: 1, resource: dummy.createView() }, { binding: 2, resource: sampler },
    { binding: 3, resource: dummy.createView() }] }) };
  // the room and the base
  const r = buildRoom(HP);
  room = { vb: vbOf(r.data), main: ibOf(r.idx), glass: ibOf(r.glass), beam: ibOf(r.beam), tris: r.tris };
  roomInfo = r;
  const b = buildBase();
  base = { vb: vbOf(b.data), main: ibOf(b.idx) };
  // the dust (hall-lab rebuildMotes, same seed)
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const nR = Math.round(HP.motes), nB = Math.round(HP.beamMotes), n = nR + nB;
  const d = new Float32Array(Math.max(1, n) * 8);
  const Rr = HP.roomR - 1.4, H = Math.min(r.oc.top - 1.0, 5.0), Rb = r.oc.Rc * 0.95;
  for (let i = 0; i < n; i++) {
    const beam = i >= nR, R = beam ? Rb : Rr, a = rnd() * Math.PI * 2, rr = R * Math.sqrt(rnd());
    d.set([rr * Math.cos(a), rnd() * (beam ? r.oc.top : H), rr * Math.sin(a), rnd(), rnd(), beam ? 1 : 0, rnd(), rnd()], i * 8);
  }
  motes = { vb: vbOf(d), count: n };
  return { eyeH: HP.eyeH, seatZ: HP.seatZ, fov: HP.fov, tris: r.tris };
}

// cb: { vp, eye, right, up, w, h, focal } · time (s) · o: { base: 0..1, motes: bool }
export function draw(pass, cb, time, o = {}) {
  const P = HP;
  put('viewProj', cb.vp); put('cam', [...cb.eye, time]);
  put('camR', [...cb.right, 0]); put('camU', [...cb.up, 0]);
  put('screen', [cb.w, cb.h, cb.focal, 0]);
  put('mote', [P.moteAlpha, P.moteSize * 0.01, P.moteSpeed, P.moteRise]); put('mote2', [P.beamGlow, P.bokeh, 0, 0]);
  put('haze', [P.haze, P.hazeDist, 0, 0]);
  const ef = entranceFrame(P);
  const titleH = P.titleSize / 0.21, titleW = titleH * 4;
  put('ent', [ef.zF, 0, ef.L, ef.Rp]); put('ent2', [ef.DR, ef.cy, P.entPieces, P.entPlates]);
  put('ent3', [ef.Rp + P.titleGap, ef.cy + 0.53 * titleH, titleW, titleH]); put('ent4', [P.titleStr, P.poolI, P.poolSpread, P.extKey]);
  put('col3', [...P.cTitle, 1], 0); put('col3', [...P.cGround, 1], 1);
  const ri = roomInfo;
  {
    const L = Math.max(5, P.baseLoop), ph = (P.baseMove ? time : 6) / L, N = Math.max(3, Math.round(P.basePieces));
    const tilt = P.baseTilt * Math.PI / 180, br = P.baseBreath * 0.0005 * (1 - Math.cos(2 * Math.PI * 6 * ph));
    put('baseA', [-(2 * Math.PI / N) * ph, tilt, 2 * Math.PI * ph, plateY0(tilt, br)]);
    put('baseB', [N, P.baseTwist * Math.PI / 180, P.baseJoint * 0.0005, BDIM.Rn]);
    put('baseC', [BDIM.Rp, BDIM.rJ, 1, BDIM.R]);
  }
  {
    const az = ALMA.lightAz * Math.PI / 180, el = ALMA.lightEl * Math.PI / 180;
    put('alma', [0, -50, 0, 0.01]);
    put('almaS', [ALMA.shapeAmp, ALMA.shapeFreq, time * ALMA.shapeSpeed, ALMA.detail]);
    put('almaL', [Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az), ALMA.wrap]);
    put('almaR', [ALMA.midPos, ALMA.termPos, ALMA.termWidth, ALMA.termStr]);
    put('almaR2', [ALMA.rimPow, ALMA.rimStr, ALMA.ambAmt, 0]);
    ALMA.cols.forEach((col, k) => put('almaC', [...col, 1], k));
    put('scanP', [0, -50, 0, 0]); put('scan2', [0, 1.908, 2.008, 0]);
  }
  put('room', [P.roomR, ri.oc.top, ri.oc.rIn, ri.oc.Rc]); put('room2', [P.doorR, P.doorY, P.doorMargin, 1]);
  put('merid', [P.mFloor, P.mWall, P.mVault, P.floorStart]); put('mer2', [P.stagger ? 1 : 0, ri.rings.length, ri.glows.length, P.plateVar]);
  put('jnt', [P.jointW * 0.0005, P.jointStr, 0, 0]);
  const rg = new Float32Array(32); rg.set(ri.rings.slice(0, 32));
  for (let k = 0; k < 8; k++) put('rings', rg.subarray(k * 4, k * 4 + 4), k);
  for (let k = 0; k < 9; k++) put('ringN', ri.ringN.subarray(k * 4, k * 4 + 4), k);
  put('plate', [P.plateMode ? 1 : 0, P.plateGap * 0.005, P.plateRad, P.gapFill]);
  put('glows', [...ri.glows, 0, 0, 0, 0].slice(0, 4)); put('glowP', [P.wash ?? 0, P.washSpread ?? 0.5, P.glowI ?? 1, 0]);
  put('light', [P.amb, P.skyGain, P.pool, P.beamA]); put('vol', [P.aoStr, P.hemiStr, P.baseShadow, 0]);
  ['cFloor', 'cWall', 'cVault', 'cRim', 'cReveal', 'cGlass', 'cSky', 'cBeam', 'cJoint', 'shadeTint', 'cBase', 'bgCol'].forEach((k, i) => put('col', [...P[k], 1], i));
  ['cCara', 'cCanto', 'cEspalda', 'cGarganta'].forEach((k, i) => put('col', [...PP[k], 1], 12 + i));
  put('col2', [...PP.cCuenco, 1], 0); put('col2', [...PP.cCuencoRim, 1], 1); put('col2', [...PP.cGlow, 1], 2); put('col2', [...PP.cJunta, 1], 3);
  put('col2', [...P.cSetIn, 1], 4); put('col2', [...(P.cGlowLine || [1, 1, 1]), 1], 5); put('col2', [...P.cMote, 1], 6); put('col2', [...P.cHaze, 1], 7);
  const bs = o.base ?? 1;
  put('anim', [bs, 0, 0, 0]);
  put('portal', [0, -50, 0, Math.max(1, Math.round(PP.pieces))]); put('portal2', [0, 0, 0, 0]);
  put('room3', [P.benchH > 0.05 ? P.benchH : 0, ri.benchLineS ?? -1, 0, 0]);
  for (let i = 0; i < 3; i++) put('pseg', [0, 0, 0, 0], i);
  put('pgeo', [1, PP.diam / 2, PP.width, -PP.jointZ]);
  put('pbowl', [PP.bowlPow, PP.bowlGraze, PP.cutW * 0.0005, PP.jointW * 0.0005]);
  device.queue.writeBuffer(inst.buf, 0, inst.data);
  pass.setBindGroup(0, inst.bind);
  pass.setPipeline(pipes.bg); pass.draw(3);
  pass.setPipeline(pipes.main);
  pass.setVertexBuffer(0, room.vb); pass.setIndexBuffer(room.main.ib, 'uint32'); pass.drawIndexed(room.main.count);
  if (bs > 0.001) { pass.setVertexBuffer(0, base.vb); pass.setIndexBuffer(base.main.ib, 'uint32'); pass.drawIndexed(base.main.count); }
  pass.setPipeline(pipes.glass); pass.setVertexBuffer(0, room.vb); pass.setIndexBuffer(room.glass.ib, 'uint32'); pass.drawIndexed(room.glass.count);
  pass.setPipeline(pipes.beam); pass.setIndexBuffer(room.beam.ib, 'uint32'); pass.drawIndexed(room.beam.count);
  if (o.motes !== false && motes && motes.count > 0) { pass.setPipeline(pipes.mote); pass.setVertexBuffer(0, motes.vb); pass.draw(6, motes.count); }
}
