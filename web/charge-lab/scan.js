// scan.js — the hands platform of web/scan-lab (approved 23-11, Beltrán's preset c = its defaults) inside the Charge
// Lab: the same mesh, material, assembly and scan, driven by the lab's single clock (a pure function of t), plus
// your translucent hands coming down onto it and the light that sweeps your visor when the HUD appears.
// Beltrán 24-11: "they invite us to touch the hands platform; it scans us and, with an effect in our visor, the HUD
// appears. Then the voice tells us we have been scanned and the proto soul appears softly in front of us."
import { defaults as scanDefaults } from '../scan-lab/schema.js';
import { UNIFORMS as SCAN_UNIFORMS, shaderCode as scanShaderCode } from '../scan-lab/shaders.js';
import { buildPlatform, buildRings, eff } from '../scan-lab/body.js';

export const SP = scanDefaults();

const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const smoother = x => { const t = clamp01(x); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = x => 1 - Math.pow(1 - clamp01(x), 3);
const back = (p, k) => p <= 0 ? 0 : (p >= 1 ? 1 : 1 + (k + 1) * Math.pow(p - 1, 3) + k * Math.pow(p - 1, 2));
const quat = (ax, deg) => { const a = deg * Math.PI / 360, s = Math.sin(a), l = Math.hypot(...ax) || 1; return [ax[0] / l * s, ax[1] / l * s, ax[2] / l * s, Math.cos(a)]; };

// the scan lab's assembly (a copy of its HALVES table, main.js): clock of 1.5 s, run at asmTime
const ASM_END = 1.5;
const HALVES = [
  { t: [0.00, 0.55], from: [-7, -4, 0], axis: [0, 0, 1], ang: 38, note: 392 },
  { t: [0.06, 0.61], from: [7, -4, 0], axis: [0, 0, 1], ang: -38, note: 440 },
  { t: [0.14, 0.70], from: [0, -1.5, -7], axis: [1, 0, 0], ang: -34, note: 523.3 },
  { t: [0.20, 0.76], from: [0, -1.5, 7], axis: [1, 0, 0], ang: 34, note: 587.3 },
  { t: [0.38, 0.96], from: [-6, 4, 0], axis: [0, 0, 1], ang: -42, note: 659.3 },
  { t: [0.44, 1.02], from: [6, 4, 0], axis: [0, 0, 1], ang: 42, note: 784 },
];
const PLANE_T = [0.58, 1.22];

// ---------------------------------------------------------------- GPU
const EXTRA_UNIFORMS = [
  ['gh', 'v4'],       // your hands: presence 0..1, height above the plane (cm), toward you (cm), the plane's depth (cm)
  ['visor', 'v4'],    // the visor's sweep: band height (ndc), strength, glow at its rim, -
  ['visorC', 'v4'],
];
const EXTRA_WGSL = /* wgsl */`
// ---- your hands (translucent, like the Obra's): the platform's own hand silhouettes, coming down onto the plane
struct GOut { @builtin(position) pos: vec4f, @location(0) xz: vec2f, @location(1) lift: f32 };
@vertex fn vs_ghost(@builtin(vertex_index) vi: u32) -> GOut {
  var c = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let xz = c[vi] * vec2f(31.0, 20.0) + vec2f(0.0, u.apr.y);
  let y = -u.gh.w - u.st3.x + 0.45 + u.gh.y;            // resting a little above the plane (the palms)
  let w = (u.model * vec4f(vec3f(xz.x, y, xz.y + u.gh.z) * 0.01, 1.0)).xyz;
  var o: GOut;
  o.pos = u.viewProj * vec4f(w, 1.0);
  o.xz = xz;
  o.lift = u.gh.y;
  return o;
}
@fragment fn fs_ghost(i: GOut) -> @location(0) vec4f {
  let d = sdHands(i.xz);                                 // cm, < 0 inside the hand
  let aa = max(fwidth(d), 0.02);
  let inside = 1.0 - smoothstep(-aa, aa, d);
  let body = inside * (0.30 + 0.22 * smoothstep(0.0, 2.2, -d));        // fuller toward the palm
  let rim = exp(-abs(d) / 0.2) * 0.32;
  let aH = clamp((body + rim) * u.gh.x, 0.0, 0.9);
  let near = 1.0 - smoothstep(0.0, 5.0, i.lift);                       // its soft shadow on the plane, when close
  // (the distance texture ends ~3 cm around the hands: the shadow must be gone well before, or its square shows)
  let aS = (1.0 - inside) * exp(-max(d, 0.0) / 0.7) * (1.0 - smoothstep(1.2, 2.4, d)) * 0.16 * near * u.gh.x;
  let col = mix(vec3f(0.74, 0.79, 0.90), vec3f(0.97, 0.98, 1.0), clamp(rim * 2.0 + smoothstep(0.0, 2.2, -d) * 0.4, 0.0, 1.0));
  let a = aH + aS * (1.0 - aH);
  return vec4f(lin2srgb(col) * aH, a);
}

// ---- the visor: a thin band of light sweeps up through your view (as the HUD appears), the lens' rim glows
struct VOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_visor(@builtin(vertex_index) vi: u32) -> VOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: VOut;
  o.pos = vec4f(c[vi], 0.0, 1.0);
  o.ndc = c[vi];
  return o;
}
@fragment fn fs_visor(i: VOut) -> @location(0) vec4f {
  let s = u.visor.y;
  let y = i.ndc.y + 0.09 * i.ndc.x * i.ndc.x;           // the visor is curved: the band bends a little at the sides
  let dy = y - u.visor.x;
  let core = exp(-dy * dy / 0.00011);
  let glow = exp(-dy * dy / 0.011);
  let trail = select(0.0, exp(dy / 0.3), dy < 0.0);     // where it has passed, a faint wash that fades
  let lines = 0.65 + 0.35 * sin(i.pos.y * 2.1);         // fine scan lines in its glow
  let r = length(i.ndc * vec2f(0.85, 1.0));
  let rim = smoothstep(0.8, 1.45, r) * u.visor.z;
  let a = clamp((core * 0.8 + glow * 0.26 * lines + trail * 0.08) * s + rim * 0.32, 0.0, 0.85);
  let c = mix(u.visorC.rgb, vec3f(1.0), core * 0.55);
  return vec4f(lin2srgb(c) * a, a);
}
`;

const G = { ready: false };
function layoutOf(list, name) {
  const off = {}; let o = 0; let wgsl = `struct ${name} {\n`;
  for (const [n, t] of list) {
    off[n] = o;
    if (t === 'm4') { wgsl += `  ${n}: mat4x4f,\n`; o += 16; }
    else if (t === 'v4') { wgsl += `  ${n}: vec4f,\n`; o += 4; }
    else { const c = +t.split(':')[1]; wgsl += `  ${n}: array<vec4f, ${c}>,\n`; o += 4 * c; }
  }
  return { off, floats: o, wgsl: wgsl + '};\n' };
}
export async function init(device, format, samples) {
  G.device = device;
  G.layout = layoutOf([...SCAN_UNIFORMS, ...EXTRA_UNIFORMS], 'U');
  const code = scanShaderCode(G.layout.wgsl) + EXTRA_WGSL;
  const module = device.createShaderModule({ code });
  const errs = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errs.length) throw new Error('WGSL (scan):\n' + errs.map(m => `line ${m.lineNum}:${m.linePos} ${m.message}\n  ${code.split('\n')[m.lineNum - 1]}`).join('\n'));
  const bgl = device.createBindGroupLayout({ entries: [
    { binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT, buffer: { type: 'uniform' } },
    { binding: 1, visibility: GPUShaderStage.FRAGMENT, texture: { sampleType: 'float' } },
    { binding: 2, visibility: GPUShaderStage.FRAGMENT, sampler: { type: 'filtering' } }] });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [bgl] });
  const blend = { color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' } };
  const mk = (vs, fs, buffers, o = {}) => device.createRenderPipeline({
    layout: pl, multisample: { count: samples },
    vertex: { module, entryPoint: vs, buffers },
    fragment: { module, entryPoint: fs, targets: [{ format, blend: o.blend ? blend : undefined }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: !o.nodw, depthCompare: o.always ? 'always' : 'less' },
  });
  G.pipes = {
    plat: mk('vs_plat', 'fs_plat', [{ arrayStride: 40, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'float32x3' },
      { shaderLocation: 2, offset: 24, format: 'float32x2' }, { shaderLocation: 3, offset: 32, format: 'float32x2' }] }]),
    ring: mk('vs_ring', 'fs_ring', [{ arrayStride: 16, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x4' }] }], { blend: true, nodw: true }),
    ghost: mk('vs_ghost', 'fs_ghost', [], { blend: true, nodw: true }),
    visor: mk('vs_visor', 'fs_visor', [], { blend: true, nodw: true, always: true }),
  };
  // the hands' distance texture (the scan lab's), float32 -> float16
  G.HAND = await (await fetch('../scan-lab/hand_sdf.json')).json();
  const f32 = new Float32Array(await (await fetch('../scan-lab/hand_sdf.bin')).arrayBuffer());
  const h16 = new Uint16Array(f32.length), fv = new Float32Array(1), iv = new Uint32Array(fv.buffer);
  for (let k = 0; k < f32.length; k++) {
    fv[0] = f32[k]; const x = iv[0], sgn = (x >>> 16) & 0x8000, e = ((x >>> 23) & 0xff) - 112, m = x & 0x7fffff;
    h16[k] = e <= 0 ? sgn : e >= 31 ? (sgn | 0x7bff) : (sgn | (e << 10) | (m >>> 13));
  }
  const H = G.HAND, rowBytes = Math.ceil(H.w * 2 / 256) * 256, padded = new Uint8Array(rowBytes * H.h);
  for (let y = 0; y < H.h; y++) padded.set(new Uint8Array(h16.buffer, y * H.w * 2, H.w * 2), y * rowBytes);
  const tex = device.createTexture({ size: [H.w, H.h], format: 'r16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
  device.queue.writeTexture({ texture: tex }, padded, { bytesPerRow: rowBytes }, [H.w, H.h]);
  G.data = new Float32Array(G.layout.floats);
  G.buf = device.createBuffer({ size: G.data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  G.bind = device.createBindGroup({ layout: bgl, entries: [
    { binding: 0, resource: { buffer: G.buf } }, { binding: 1, resource: tex.createView() },
    { binding: 2, resource: device.createSampler({ magFilter: 'linear', minFilter: 'linear' }) }] });
  const up = (d, i) => {
    const vb = device.createBuffer({ size: d.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(vb, 0, d);
    const ib = device.createBuffer({ size: i.byteLength, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST }); device.queue.writeBuffer(ib, 0, i);
    return { vb, ib, count: i.length };
  };
  const b = buildPlatform(SP), r = buildRings(SP, 18);
  G.plat = up(b.data, b.idx); G.rings = up(r.data, r.idx); G.cz = b.cz;
  G.ready = true;
}

// ---------------------------------------------------------------- sound: the scan lab's own synthesis, as buffers
export async function sounds(ctx) {
  const v = SP.volume, out = {};
  const render = async (len, build) => {
    const oc = new OfflineAudioContext(1, Math.ceil(len * 48000), 48000);
    build(oc); return oc.startRendering();
  };
  const ping = (freqs, gain, dec) => render(dec * 2 + 0.05, c => {
    for (const f of freqs) {
      const o = c.createOscillator(); o.frequency.value = f;
      const g = c.createGain(); g.gain.setValueAtTime(0, 0.01); g.gain.linearRampToValueAtTime(gain, 0.016); g.gain.setTargetAtTime(0, 0.016, dec / 4);
      o.connect(g).connect(c.destination); o.start(0.01); o.stop(0.01 + dec * 2);
    }
  });
  for (let i = 0; i < HALVES.length; i++) out['scTick' + i] = await ping([HALVES[i].note], 0.022 * v, 0.3);
  out.scLight = await ping([523.3, 784, 1046.5], 0.025 * v, 1.2);
  out.scRing = await ping([1318.5], 0.018 * v, 0.25);
  out.scDone = await ping([523.3, 784, 1046.5], 0.05 * v, 1.8);
  out.scApart = await ping([392, 261.6], 0.02 * v, 0.6);
  out.scHum = await render(SP.scanTime + 1.2, c => {       // the hum while it scans
    const g = c.createGain(); g.gain.setValueAtTime(0, 0); g.gain.setTargetAtTime(0.035 * v, 0, 0.15); g.gain.setTargetAtTime(0, SP.scanTime, 0.15);
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900;
    for (const [f, a] of [[196, 0.6], [293.7, 0.35], [392.4, 0.12]]) { const o = c.createOscillator(); o.frequency.value = f; const gg = c.createGain(); gg.gain.value = a; o.connect(gg).connect(lp); o.start(0); }
    lp.connect(g).connect(c.destination);
  });
  return out;
}

// ---------------------------------------------------------------- the plan (times) and the state at t
// D: the voices' lengths { A: "rest both hands…", B: "you've been scanned…" }; P: the charge lab's knobs
export function plan(t0, D, P) {
  const s = {};
  s.a0 = t0 + 0.3; s.a1 = s.a0 + SP.asmTime;                       // the platform assembles in front of you
  s.vA = s.a1 + 0.3;                                               // Alma invites you
  s.h0 = s.vA + D.A + P.scanHandsAfter;                            // your hands rest on it (they come down before)
  s.s0 = s.h0 + SP.wakeTime * 0.7;                                 // the scan starts
  s.done = s.s0 + SP.scanTime;                                     // complete: flash, chord, two rings
  s.h1 = s.done + P.scanHold;                                      // you lift your hands
  s.d0 = s.h1 + SP.fadeOut * 0.7;                                  // the platform comes apart
  s.d1 = s.d0 + SP.asmTime * 0.8;
  // (Beltrán 24-11: "the scan must finish, it goes away animated, and only then the HUD appears")
  s.v0 = s.d1 + P.visorAfter; s.v1 = s.v0 + P.visorTime;           // once it has gone, the light sweeps your visor…
  s.hud0 = s.v0 + 0.3 * P.visorTime;                               // …and the HUD is born as it goes over it
  s.g0 = s.v0 - 0.3; s.g1 = s.g0 + 1.3;                            // you look up from where it was, as the light comes
  s.vB = Math.max(s.hud0 + 1.2 + 0.35, s.v1);                      // "You've been scanned… Now this place knows you."
  s.soul = s.vB + D.B + P.scanSoulAfter;                           // then your soul appears: the five stages begin
  const ev = [];
  const at = T => s.a0 + T / ASM_END * SP.asmTime;
  HALVES.forEach((pc, i) => ev.push({ t: at(pc.t[0] + (pc.t[1] - pc.t[0]) * 0.72), s: 'scTick' + i }));
  ev.push({ t: at(1.2), s: 'scLight' }, { t: s.vA, s: 'voScanA' }, { t: s.s0, s: 'scHum' }, { t: s.done, s: 'scDone' });
  s.ringT = [];
  for (let r = s.s0 + 0.2 * SP.ringEvery; r < s.done - 1e-6; r += SP.ringEvery) { s.ringT.push([r, 1]); ev.push({ t: r, s: 'scRing' }); }
  s.ringT.push([s.done, 1.4], [s.done + 0.18, 1]);
  ev.push({ t: s.d0 + SP.asmTime * 0.8 / 3, s: 'scApart' }, { t: s.vB, s: 'voScanB' });
  s.events = ev;
  return s;
}

function sinkAt(s, t) {          // the plane gives under your hands: the scan lab's spring, integrated from rest
  if (t <= s.h0) return 0;
  const w = 2 * Math.PI * SP.sinkHz, z = SP.sinkDamp, h = 1 / 240;
  let x = 0, v = 0;
  for (let tt = s.h0; tt < t; tt += h) {
    const target = tt < s.h1 ? SP.sinkDepth : 0;
    v += (-w * w * (x - target) - 2 * z * w * v) * h; x += v * h;
    if (tt > s.h1 + 3) break;
  }
  return x;
}
function barZ(prog) {
  const zw = SP.depth / 2 - eff(SP).trayD - 0.5;
  const ph = prog * SP.passes, k = Math.floor(Math.min(ph, SP.passes - 1e-6)), f = ph - k;
  return k % 2 === 0 ? zw - f * 2 * zw : -zw + f * 2 * zw;
}
export function stateAt(t, s, P) {
  const S = { t };
  // the assembly clock
  S.asmT = t < s.d0 ? clamp01((t - s.a0) / SP.asmTime) * ASM_END : (1 - clamp01((t - s.d0) / (SP.asmTime * 0.8))) * ASM_END;
  S.visible = t >= s.a0 && t < s.d1 + 0.05;
  // the scan (as in the scan lab: lit while the hands are on, everything fades out when they lift)
  const on = t >= s.h0 && t < s.h1;
  const wakeAt = x => clamp01((x - s.h0) / SP.wakeTime), fadeAt = x => clamp01((x - s.h0) / 0.25);
  S.wake = t < s.h0 ? 0 : on ? wakeAt(t) : Math.max(0, wakeAt(s.h1) - (t - s.h1) / SP.fadeOut);
  S.fade = t < s.h0 ? 0 : on ? fadeAt(t) : Math.max(0, fadeAt(s.h1) - (t - s.h1) / SP.fadeOut);
  S.prog = t < s.s0 || (!on && S.wake <= 0 && S.fade <= 0) ? 0 : clamp01((Math.min(t, s.h1) - s.s0) / SP.scanTime);
  S.done = t >= s.done ? clamp01((t - s.done) / 0.5) : 0;
  if (!on) S.done = Math.min(S.done, S.fade);
  S.flash = t >= s.done ? Math.max(0, 1 - (t - s.done) / 0.6) : 0;
  S.rings = s.ringT.map(([r, str]) => ({ age: t - r, str })).filter(r => r.age >= 0 && r.age <= 6).reverse().slice(0, 8);
  S.sink = sinkAt(s, t);
  S.barZ = barZ(S.prog);
  S.litZ = S.prog <= 0 ? 1000 : S.prog * SP.passes >= 1 ? -1000 : S.barZ;
  // your hands: they come down from your side, rest, and lift away
  const dn = clamp01((t - (s.h0 - 0.9)) / 0.9), upx = clamp01((t - s.h1) / 0.8);
  if (t < s.h1) S.hands = { a: smooth(0, 0.45, dn), lift: 10 * (1 - easeOut(dn)), fwd: 9 * (1 - easeOut(dn)) };
  else S.hands = { a: 1 - smooth(0.2, 1, upx), lift: 8 * upx * upx, fwd: 6 * upx };
  if (!P.scanHands) S.hands.a = 0;
  // where you look: down at the platform, then up as the light goes through your visor
  S.gaze = -P.scanLook * (1 - smoother((t - s.g0) / (s.g1 - s.g0)));
  // the visor's sweep
  const x = (t - s.v0) / (s.v1 - s.v0);
  S.visor = x <= 0 || x >= 1 ? null : { y: -1.25 + 2.55 * (0.5 - 0.5 * Math.cos(Math.PI * x)), str: smooth(0, 0.08, x) * (1 - smooth(0.88, 1, x)), rim: Math.pow(Math.sin(Math.PI * x), 2) * 0.9 };
  // what is happening
  S.phase = t < s.a0 ? 'The Hall' : t < s.a1 ? 'The hands platform assembles in front of you'
    : t < s.vA ? '...' : t < s.vA + (s.h0 - P.scanHandsAfter - s.vA) ? '"Before we begin, rest both hands on the platform in front of you."'
    : t < s.h0 ? 'Your hands come down onto it' : t < s.s0 ? 'Hands on: it lights up'
    : t < s.done ? `Scanning ${Math.round(S.prog * 100)}%`
    : t < s.h1 ? 'Scan complete'
    : t < s.d0 ? 'You lift your hands: its light fades'
    : t < s.d1 ? 'The platform comes apart'
    : t < s.v0 ? '...'
    : t < s.v1 ? 'You look up: the light sweeps your visor, the HUD appears'
    : t < s.vB ? '...'
    : '"You\'ve been scanned... Now this place knows you."';
  return S;
}

// ---------------------------------------------------------------- draw
const put = (name, vals, idx = 0) => G.data.set(vals, G.layout.off[name] + idx * 4);
export function draw(pass, vp, eye, S, P) {
  if (!G.ready || !S || !S.visible) return false;
  const a = SP.tilt * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  const pos = [0, -P.scanDrop / 100, -P.scanDist / 100];
  put('viewProj', vp); put('model', [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, pos[0], pos[1], pos[2], 1]);
  put('cam', [...eye, S.t]);
  const az = SP.lightAz * Math.PI / 180, e = SP.lightEl * Math.PI / 180;
  put('lightDir', [Math.cos(e) * Math.sin(az), Math.sin(e), Math.cos(e) * Math.cos(az), SP.wrap]);
  put('mat', [SP.rough, SP.grain, 2.6, SP.velvet]);
  for (const k of ['sFace', 'sBand', 'sJoint', 'sBase', 'sShadow', 'sLam', 'sWell', 'cLight', 'cScan', 'bgTop', 'bgBot']) put(k, [...SP[k], 1]);
  const E = eff(SP);
  put('tray', [E.trayD, E.trayD - E.hairGap, SP.hairW, SP.ribbonW]);
  put('tray2', [SP.glowRest, SP.trayShade, SP.handOuter, SP.handOuterStr]);
  put('st3', [S.sink, SP.glowOn, SP.edgeGlow, S.fade]);
  const Wh = SP.width / 4, Dh = SP.depth / 4, cz = G.cz || 0, T = S.asmT;
  const PIV = [[-Wh, -SP.height * 0.85, cz], [Wh, -SP.height * 0.85, cz], [0, -SP.height * 0.4, cz - Dh], [0, -SP.height * 0.4, cz + Dh], [-Wh, 0, cz], [Wh, 0, cz]];
  HALVES.forEach((pc, i) => {
    const p = clamp01((T - pc.t[0]) / (pc.t[1] - pc.t[0])), k = 1 - back(p, 0.55);
    put('hq', quat(pc.axis, pc.ang * (1 - back(p, 0.9))), i);
    put('ho', [pc.from[0] * k, pc.from[1] * k, pc.from[2] * k, back(p, 1.25)], i);
    put('hp', [...PIV[i], p >= 1 ? 1 : 0], i);
  });
  const pp = clamp01((T - PLANE_T[0]) / (PLANE_T[1] - PLANE_T[0]));
  const R0 = Math.max(2, (SP.depth / 2 - E.trayD) * 0.82), HX = Math.max(0, SP.width / 2 - E.trayD - R0);
  put('pg', [R0 * back(clamp01(pp / 0.38), 0.8), HX * easeOut((pp - 0.32) / 0.38), smooth(0.62, 1.0, pp), smooth(0.0, 0.25, pp)]);
  put('apr', [T, cz, smooth(1.05, 1.42, T), smooth(1.1, 1.46, T)]);
  put('htex', [G.HAND.originCol, G.HAND.originRow, G.HAND.cmPerPx, 0]);
  put('htex2', [G.HAND.w, G.HAND.h, 0, 0]);
  put('hand', [SP.handScale, SP.handGap, SP.handTurn * Math.PI / 180, SP.handFwd]);
  put('hand2', [SP.wellLook, SP.lineW, SP.lineRest, SP.lineLit]);
  put('st', [S.wake, S.prog, S.done, S.litZ]);
  put('st2', [S.barZ, SP.barW, S.flash, SP.ribbonRest + (SP.ribbonOn - SP.ribbonRest) * S.wake]);
  put('ring', [SP.ringSpeed, SP.ringWidth, SP.ringAlpha, SP.ringFade]);
  for (let k = 0; k < 8; k++) { const r = S.rings[k]; put('rg', r ? [r.age, r.str, 0, 0] : [0, 0, 0, 0], k); }
  put('gh', [S.hands.a, S.hands.lift, S.hands.fwd, SP.trayDepth]);
  const v = S.visor;
  put('visor', v ? [v.y, v.str, v.rim, 0] : [0, 0, 0, 0]); put('visorC', [...SP.cLight, 1]);
  G.device.queue.writeBuffer(G.buf, 0, G.data);
  pass.setBindGroup(0, G.bind);
  pass.setPipeline(G.pipes.plat); pass.setVertexBuffer(0, G.plat.vb); pass.setIndexBuffer(G.plat.ib, 'uint32'); pass.drawIndexed(G.plat.count);
  if (S.rings.length) { pass.setPipeline(G.pipes.ring); pass.setVertexBuffer(0, G.rings.vb); pass.setIndexBuffer(G.rings.ib, 'uint32'); pass.drawIndexed(G.rings.count); }
  if (S.hands.a > 0.002) { pass.setPipeline(G.pipes.ghost); pass.draw(6); }
  return true;
}
// the visor's sweep, over everything (its own uniforms are written by draw(), or here when the platform is gone)
export function drawVisor(pass, S) {
  if (!G.ready || !S || !S.visor || !P_OK(S)) return false;
  if (!S.visible) { put('visor', [S.visor.y, S.visor.str, S.visor.rim, 0]); put('visorC', [...SP.cLight, 1]); G.device.queue.writeBuffer(G.buf, 0, G.data); }
  pass.setBindGroup(0, G.bind);
  pass.setPipeline(G.pipes.visor); pass.draw(3);
  return true;
}
const P_OK = S => S.visor.str > 0.001 || S.visor.rim > 0.001;
