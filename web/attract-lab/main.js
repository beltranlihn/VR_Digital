// Attract Lab — Attracting stage study: hang notes send light trails across a matte metaball landscape;
// blobs grow from the ground along each trail, the world answers, and the more matter there is the more it fuses and morphs.
const MAX_BLOBS = 48, MAX_SEGS = 160, MAX_HEADS = 8;

const $ = (id) => document.getElementById(id);
const canvas = $('c');
const fail = (m) => { const e = $('err'); e.style.display = 'flex'; e.textContent = m; };
if (!navigator.gpu) { fail('WebGPU not available. Open in Chrome or Edge.'); throw 0; }
const adapter = await navigator.gpu.requestAdapter();
const device = await adapter.requestDevice();
const ctx = canvas.getContext('webgpu');
const fmt = navigator.gpu.getPreferredCanvasFormat();
ctx.configure({ device, format: fmt, alphaMode: 'opaque' });

// ---------- palettes (sRGB hex → linear) ----------
const PAL = [
  // skyTop, skyHorizon, lit, mid, shadow, crease, rim, trail
  ['#C9C6E8', '#F7DCCF', '#FBF1E8', '#F2D4C9', '#D7C7E6', '#EDB8A8', '#FFE9D6', '#FFF4E4'],
  ['#BFC2EA', '#E9D8EE', '#F7F0F4', '#E6D3E8', '#C8C4EA', '#E3B6C8', '#F4E6FF', '#FBF4FF'],
  ['#D8C9E3', '#FBE3D2', '#FFF4EA', '#F8DCC8', '#E3CAD8', '#F2BFA2', '#FFEBD8', '#FFF6EA'],
];
const lin = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }); };

// ---------- terrain (must match the shader) ----------
function groundH(x, z) {
  let h = 0.55 * Math.sin(x * 0.11 + 0.7) * Math.cos(z * 0.09 - 0.4) + 0.32 * Math.sin(x * 0.23 + z * 0.17 + 1.3) + 0.18 * Math.cos(z * 0.31 - x * 0.07);
  const r = Math.hypot(x, z);
  const flat = Math.min(1, Math.max(0, (r - 2.0) / 4.0));
  return h * flat * flat * (3 - 2 * flat) - 0.15;
}

// ---------- WGSL ----------
const WGSL = /* wgsl */`
struct U {
  res: vec2f, time: f32, nBlobs: f32,
  camPos: vec4f, camFwd: vec4f, camRight: vec4f, camUp: vec4f,
  fog: f32, morph: f32, nSegs: f32, nHeads: f32,
  fuse: f32, glow: f32, pad0: f32, pad1: f32,
  skyTop: vec4f, skyHor: vec4f, lit: vec4f, mid: vec4f, shadow: vec4f, crease: vec4f, rim: vec4f, trail: vec4f,
  heads: array<vec4f, ${MAX_HEADS}>,
};
@group(0) @binding(0) var<uniform> u: U;
@group(0) @binding(1) var<storage, read> blobs: array<vec4f, ${MAX_BLOBS}>;   // xyz center, w radius
@group(0) @binding(2) var<storage, read> bext: array<vec4f, ${MAX_BLOBS}>;    // x seed, y charge glow, z age
@group(0) @binding(3) var<storage, read> segs: array<vec4f, ${MAX_SEGS * 2}>; // a.xyz,w intensity ; b.xyz,w width

@vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
  let p = array(vec2f(-1.0, -3.0), vec2f(-1.0, 1.0), vec2f(3.0, 1.0));
  return vec4f(p[i], 0.0, 1.0);
}

fn groundH(q: vec2f) -> f32 {
  let x = q.x; let z = q.y;
  var h = 0.55 * sin(x * 0.11 + 0.7) * cos(z * 0.09 - 0.4) + 0.32 * sin(x * 0.23 + z * 0.17 + 1.3) + 0.18 * cos(z * 0.31 - x * 0.07);
  let r = length(q);
  let f = clamp((r - 2.0) / 4.0, 0.0, 1.0);
  return h * f * f * (3.0 - 2.0 * f) - 0.15;
}
fn smin(a: f32, b: f32, k: f32) -> f32 {
  let h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
  return mix(b, a, h) - k * h * (1.0 - h);
}
// matter field: ground + blobs fused together. Returns (distance, blobness)
fn mapF(p: vec3f) -> vec2f {
  var d = (p.y - groundH(p.xz)) * 0.8;
  var bl = 0.0;
  let n = i32(u.nBlobs);
  let t = u.time;
  let m = u.morph;
  for (var i = 0; i < n; i++) {
    let b = blobs[i];
    if (b.w < 0.01) { continue; }
    let e = bext[i];
    let q = p - b.xyz;
    let k = u.fuse * (0.35 + 0.65 * b.w);
    if (length(q) - b.w * (1.0 + m * 0.3) > d + k) { continue; }   // cannot touch the surface: skip
    // slow organic morph: three travelling sines over the blob, stronger with global morph
    let s = e.x;
    let w = sin(q.x * 2.1 + t * 0.7 + s) * sin(q.y * 1.7 - t * 0.5 + s * 1.7) * sin(q.z * 1.9 + t * 0.6 + s * 2.3);
    let db = length(q * vec3f(1.0, 1.0 + 0.08 * sin(t * 0.4 + s), 1.0)) - b.w * (1.0 + m * 0.28 * w);
    let nd = smin(d, db, k);
    bl = max(bl, clamp((d - nd) / max(k * 0.25, 0.001), 0.0, 1.0));
    d = nd;
  }
  return vec2f(d, bl);
}
fn normalAt(p: vec3f) -> vec3f {
  let e = vec2f(0.012, -0.012);
  return normalize(e.xyy * mapF(p + e.xyy).x + e.yyx * mapF(p + e.yyx).x + e.yxy * mapF(p + e.yxy).x + e.xxx * mapF(p + e.xxx).x);
}
fn ao(p: vec3f, n: vec3f) -> f32 {
  var o = 0.0; var w = 1.0;
  for (var i = 1; i <= 4; i++) {
    let h = 0.12 * f32(i);
    o += w * (h - mapF(p + n * h).x);
    w *= 0.6;
  }
  return clamp(1.0 - o * 2.2, 0.0, 1.0);
}
fn sky(rd: vec3f) -> vec3f {
  let y = clamp(rd.y * 1.6 + 0.08, 0.0, 1.0);
  var c = mix(u.skyHor.rgb, u.skyTop.rgb, pow(y, 0.65));
  // warm glow toward the low "sun" (behind the field, slightly right)
  let sd = normalize(vec3f(0.35, 0.06, 1.0));
  c += u.skyHor.rgb * 0.18 * pow(max(dot(rd, sd), 0.0), 18.0);
  return c;
}
// closest distance between ray [ro, ro+rd*tmax] and segment [a,b]; returns (dist, t along ray)
fn raySeg(ro: vec3f, rd: vec3f, tmax: f32, a: vec3f, b: vec3f) -> vec2f {
  let ba = b - a; let oa = ro - a;
  let bb = dot(ba, ba); let rb = dot(rd, ba);
  let den = bb - rb * rb;
  var tr = 0.0; var ts = 0.0;
  if (den > 1e-6) {
    ts = clamp((dot(oa, ba) - rb * dot(oa, rd)) / den, 0.0, 1.0);
  }
  tr = clamp(dot(a + ba * ts - ro, rd), 0.0, tmax);
  ts = clamp(dot(ro + rd * tr - a, ba) / max(bb, 1e-6), 0.0, 1.0);
  return vec2f(length(ro + rd * tr - (a + ba * ts)), tr);
}

@fragment fn fs(@builtin(position) fc: vec4f) -> @location(0) vec4f {
  let uv = (vec2f(fc.x, u.res.y - fc.y) * 2.0 - u.res) / u.res.y;
  let ro = u.camPos.xyz;
  let rd = normalize(u.camFwd.xyz * 1.35 + u.camRight.xyz * uv.x + u.camUp.xyz * uv.y);

  var t = 0.05; var hit = false; var bl = 0.0;
  for (var i = 0; i < 110; i++) {
    let p = ro + rd * t;
    let r = mapF(p);
    if (r.x < 0.0015 * t) { hit = true; bl = r.y; break; }
    t += r.x;
    if (t > 90.0) { break; }
  }
  var col = sky(rd);
  if (hit) {
    let p = ro + rd * t;
    let n = normalAt(p);
    let l = normalize(vec3f(-0.35, 0.55, 0.75));
    // matte: shading by colour, not by value. Wrapped light, no terminator.
    let wrap = clamp((dot(n, l) + 0.4) / 1.4, 0.0, 1.0);
    var c = mix(u.shadow.rgb, u.mid.rgb, smoothstep(0.0, 0.55, wrap));
    c = mix(c, u.lit.rgb, smoothstep(0.45, 1.0, wrap));
    let occ = ao(p, n);
    c = mix(u.crease.rgb, c, mix(1.0, occ, 0.75));      // creases turn coral, never grey
    // soft sky fill from above
    c *= mix(0.92, 1.04, n.y * 0.5 + 0.5);
    // rim
    let fres = pow(1.0 - clamp(dot(n, -rd), 0.0, 1.0), 3.0);
    c = mix(c, u.rim.rgb, fres * 0.35);
    // light of the passing trail heads on the matter (warm, soft)
    for (var h = 0; h < i32(u.nHeads); h++) {
      let hd = u.heads[h];
      let dv = hd.xyz - p;
      let dd = dot(dv, dv);
      let lf = clamp(dot(n, normalize(dv)) * 0.5 + 0.5, 0.0, 1.0);
      c += u.trail.rgb * hd.w * u.glow * 0.55 * lf / (1.0 + dd * 0.9);
    }
    // fresh blobs keep a little of the light that made them
    let fog = 1.0 - exp(-t * u.fog * 0.055) ;
    let hf = exp(-max(p.y + 0.2, 0.0) * 0.35);
    col = mix(c, sky(rd), clamp(fog * mix(0.75, 1.0, hf), 0.0, 1.0));
  }
  // light trails: thin soft lines, occluded by the matter
  let tmax = select(90.0, t, hit);
  var g = 0.0;
  for (var s = 0; s < i32(u.nSegs); s++) {
    let A = segs[s * 2]; let B = segs[s * 2 + 1];
    let r = raySeg(ro, rd, tmax, A.xyz, B.xyz);
    let w = B.w * (0.8 + 0.02 * r.y);
    let core = exp(-pow(r.x / (w * 0.35), 2.0));
    let halo = exp(-r.x / (w * 2.5)) * 0.35;
    g += A.w * (core + halo) * exp(-r.y * u.fog * 0.03);
  }
  // the head of each beam: a small soft orb of light
  for (var h = 0; h < i32(u.nHeads); h++) {
    let hd = u.heads[h];
    let th = clamp(dot(hd.xyz - ro, rd), 0.0, tmax);
    let dh = length(ro + rd * th - hd.xyz);
    g += hd.w * (exp(-dh * dh / 0.012) * 1.6 + exp(-dh / 0.35) * 0.35) * exp(-th * u.fog * 0.03);
  }
  col += u.trail.rgb * g * u.glow;
  // gentle tone: keep pastels, no clipping
  col = col / (1.0 + max(col - vec3f(0.9), vec3f(0.0)));
  return vec4f(pow(col, vec3f(1.0 / 2.2)), 1.0);
}
`;

const module = device.createShaderModule({ code: WGSL });
const info = await module.getCompilationInfo();
if (info.messages.some((m) => m.type === 'error')) { fail('Shader error:\n' + info.messages.map((m) => m.lineNum + ': ' + m.message).join('\n')); throw 0; }
const pipe = device.createRenderPipeline({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: fmt }] }, primitive: { topology: 'triangle-list' } });

const UFLOATS = 4 + 16 + 8 + 4 * 8 + 4 * MAX_HEADS;
const ubuf = device.createBuffer({ size: UFLOATS * 4, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
const bbuf = device.createBuffer({ size: MAX_BLOBS * 16, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
const ebuf = device.createBuffer({ size: MAX_BLOBS * 16, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
const sbuf = device.createBuffer({ size: MAX_SEGS * 32, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
const bind = device.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [
  { binding: 0, resource: { buffer: ubuf } }, { binding: 1, resource: { buffer: bbuf } },
  { binding: 2, resource: { buffer: ebuf } }, { binding: 3, resource: { buffer: sbuf } }] });

// ---------- controls ----------
const P = {};
for (const id of ['fog', 'morph', 'size', 'fuse', 'speed', 'glow', 'scale']) {
  const el = $(id), sp = el.nextElementSibling;
  const upd = () => { P[id] = parseFloat(el.value); sp.textContent = (+el.value).toFixed(2); };
  el.addEventListener('input', upd); upd();
}
P.echo = true; $('echo').addEventListener('change', (e) => (P.echo = e.target.checked));
P.pal = 0; $('pal').addEventListener('change', (e) => (P.pal = +e.target.value));

// ---------- audio: soft hang-like voice (partials + long decay) ----------
let AC = null;
const SCALE = [146.83, 174.61, 196.0, 220.0, 261.63, 293.66, 349.23, 392.0]; // D minor pentatonic-ish
function note(i, gain = 0.25) {
  if (!AC) AC = new AudioContext();
  const f = SCALE[i], now = AC.currentTime;
  const out = AC.createGain(); out.gain.value = 0; out.connect(AC.destination);
  out.gain.linearRampToValueAtTime(gain, now + 0.012);
  out.gain.exponentialRampToValueAtTime(0.0008, now + 3.2);
  [[1, 1], [2.0, 0.35], [2.98, 0.12], [4.1, 0.05]].forEach(([m, a]) => {
    const o = AC.createOscillator(); o.type = 'sine'; o.frequency.value = f * m;
    const g = AC.createGain(); g.gain.value = a; o.connect(g); g.connect(out); o.start(now); o.stop(now + 3.3);
  });
}

// ---------- simulation ----------
let blobs = [];   // {x,y,z,r,target,born,seed,charge}
let trails = [];  // {pts:[[x,y,z]], born, speed, len, inward, note, nextSpawn, spawned}
let demo = false, demoT = 0;
const rnd = (a, b) => a + Math.random() * (b - a);

function makeTrail(fromUser, noteIdx, yaw) {
  const pts = [];
  let x, z, a;
  if (fromUser) {
    a = yaw + rnd(-0.45, 0.45);
    x = Math.sin(a) * 2.6; z = Math.cos(a) * 2.6;
  } else {
    const a0 = yaw + rnd(-1.2, 1.2), R = rnd(26, 34);
    x = Math.sin(a0) * R; z = Math.cos(a0) * R;
    a = Math.atan2(-x, -z) + rnd(-0.35, 0.35);
  }
  const seedH = rnd(0, 6.28);
  const curv = rnd(-0.07, 0.07), L = fromUser ? rnd(24, 32) : rnd(22, 28);
  for (let s = 0; s <= L; s += 0.5) {
    pts.push([x, groundH(x, z) + 0.85 + 0.3 * Math.sin(s * 0.22 + seedH), z]);
    a += curv * 0.5;
    x += Math.sin(a) * 0.5; z += Math.cos(a) * 0.5;
    if (!fromUser && Math.hypot(x, z) < 4) break;
  }
  trails.push({ pts, born: performance.now() / 1000, speed: P.speed * (fromUser ? 1 : 0.85), inward: !fromUser,
    note: noteIdx, nextSpawn: fromUser ? rnd(5, 7) : rnd(2, 4), intensity: fromUser ? 1 : 0.75 });
}
function spawnBlob(x, z, base) {
  const r = base * P.size * rnd(0.55, 1.25);
  // when full, the new matter feeds the nearest blob instead (accumulation → bigger, more morph)
  if (blobs.length >= MAX_BLOBS) {
    let best = null, bd = 1e9;
    for (const b of blobs) { const d = Math.hypot(b.x - x, b.z - z); if (d < bd) { bd = d; best = b; } }
    best.target = Math.min(best.target + r * 0.35, 3.2 * P.size); best.charge = 1; return;
  }
  // a nearby older blob also swells a little when new matter arrives (the world thickens)
  for (const b of blobs) { if (Math.hypot(b.x - x, b.z - z) < 2.2) { b.target = Math.min(b.target + 0.08, 3.2 * P.size); b.charge = Math.max(b.charge, 0.5); } }
  const now = performance.now() / 1000;
  blobs.push({ x, z, y: groundH(x, z), r: 0, target: r, born: now, seed: rnd(0, 6.28), charge: 1, lift: 0 });
  // satellites: smaller drops that rise beside the main body and fuse with it (metaball necks)
  const nSat = Math.random() < 0.55 ? (Math.random() < 0.5 ? 1 : 2) : 0;
  for (let j = 0; j < nSat && blobs.length < MAX_BLOBS; j++) {
    const a = rnd(0, 6.28), d = r * rnd(0.7, 1.1);
    blobs.push({ x: x + Math.cos(a) * d, z: z + Math.sin(a) * d, y: groundH(x, z), r: 0, target: r * rnd(0.35, 0.55),
      born: now + rnd(0.4, 1.2), seed: rnd(0, 6.28), charge: 1, lift: r * rnd(0.5, 1.0) });
  }
}
function play(i, fromUser = true) {
  note(i, fromUser ? 0.22 : 0.14);
  makeTrail(fromUser, i, yaw);
  if (fromUser && P.echo) {
    const k = Math.random() < 0.6 ? 1 : 2;
    for (let j = 0; j < k; j++) setTimeout(() => play((i + [2, 3, 5][Math.floor(Math.random() * 3)]) % 8, false), 1400 + j * 650);
  }
}

// ---------- camera ----------
let yaw = 0, pitch = 0.04, drag = null;
canvas.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, yaw, pitch, moved: false }; });
window.addEventListener('pointermove', (e) => {
  if (!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if (Math.abs(dx) + Math.abs(dy) > 4) drag.moved = true;
  yaw = drag.yaw + dx * 0.004; pitch = Math.max(-0.6, Math.min(0.7, drag.pitch - dy * 0.004));
});
window.addEventListener('pointerup', (e) => {
  if (drag && !drag.moved) play(Math.max(0, Math.min(7, Math.floor((e.clientX / innerWidth) * 8))));
  drag = null;
});
window.addEventListener('keydown', (e) => {
  if (e.key >= '1' && e.key <= '8') play(+e.key - 1);
  if (e.key === 'd' || e.key === 'D') toggleDemo();
  if (e.key === 'r' || e.key === 'R') reset();
});
function toggleDemo() { demo = !demo; $('demo').textContent = 'Demo: ' + (demo ? 'on' : 'off'); }
function reset() { blobs = []; trails = []; }
$('demo').onclick = toggleDemo; $('reset').onclick = reset;

// ---------- frame ----------
const U = new Float32Array(UFLOATS);
const BB = new Float32Array(MAX_BLOBS * 4), BE = new Float32Array(MAX_BLOBS * 4), SB = new Float32Array(MAX_SEGS * 8);
let last = performance.now() / 1000, fpsAcc = 0, fpsN = 0, fps = 0;
const ease = (x) => { const c = 1.4; x = Math.min(1, x); return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };

function frame() {
  const now = performance.now() / 1000, dt = Math.min(0.05, now - last); last = now;
  fpsAcc += dt; fpsN++; if (fpsAcc > 0.5) { fps = fpsN / fpsAcc; fpsAcc = 0; fpsN = 0; }
  if (demo) { demoT -= dt; if (demoT <= 0) { play(Math.floor(Math.random() * 8)); demoT = rnd(2.2, 3.8); } }

  // trails advance; spawn matter behind the head
  const heads = [], segs = [];
  trails = trails.filter((tr) => {
    const s = (now - tr.born) * tr.speed;           // metres travelled
    const L = (tr.pts.length - 1) * 0.5;
    const tail = 7;
    if (s - tail > L) return false;
    while (tr.nextSpawn < Math.min(s, L)) {
      const i = Math.floor(tr.nextSpawn / 0.5), p = tr.pts[i], q = tr.pts[Math.min(i + 1, tr.pts.length - 1)];
      const nx = -(q[2] - p[2]), nz = q[0] - p[0], nl = Math.hypot(nx, nz) || 1, off = rnd(-1.6, 1.6);
      const far = Math.min(1.6, 0.7 + Math.hypot(p[0], p[2]) / 18);
      spawnBlob(p[0] + nx / nl * off, p[2] + nz / nl * off, (tr.inward ? 0.75 : 0.9) * far);
      tr.nextSpawn += tr.inward ? rnd(6, 9) : rnd(4.5, 7);
    }
    const head = Math.min(s, L);
    const hi = Math.floor(head / 0.5), hp = tr.pts[hi];
    const fade = s > L ? Math.max(0, 1 - (s - L) / tail) : 1;
    if (heads.length < MAX_HEADS) heads.push([hp[0], hp[1], hp[2], tr.intensity * fade]);
    const from = Math.max(0, Math.floor((head - tail) / 0.5));
    for (let i = from; i < hi && segs.length < MAX_SEGS; i++) {
      const a = tr.pts[i], b = tr.pts[i + 1], k = (i - from) / Math.max(1, hi - from);
      segs.push([a, b, tr.intensity * fade * Math.pow(k, 1.6)]);
    }
    return true;
  });
  // blobs grow (overshoot), slowly breathe, charge decays
  for (const b of blobs) {
    const age = now - b.born;
    if (age < 0) { b.r = 0; continue; }
    const grow = ease(age / 2.6);
    b.r += (b.target * grow - b.r) * Math.min(1, dt * 3);
    b.charge = Math.max(0, b.charge - dt * 0.4);
    b.y = groundH(b.x, b.z) + b.r * (0.15 + 0.25 * Math.min(1, age / 3)) + b.lift * Math.min(1, age / 3.5) * (1 + 0.08 * Math.sin(now * 0.5 + b.seed));
  }

  // camera basis
  const cw = Math.max(320, Math.floor(innerWidth * P.scale)), chh = Math.max(180, Math.floor(innerHeight * P.scale));
  if (canvas.width !== cw || canvas.height !== chh) { canvas.width = cw; canvas.height = chh; }
  const fwd = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
  const right = [Math.cos(yaw), 0, -Math.sin(yaw)];
  const up = [fwd[1] * right[2] - fwd[2] * right[1], fwd[2] * right[0] - fwd[0] * right[2], fwd[0] * right[1] - fwd[1] * right[0]];
  const mor = P.morph * (0.35 + 0.65 * Math.min(1, blobs.length / 40));

  let o = 0;
  U.set([cw, chh, now % 1000, blobs.length], o); o += 4;
  U.set([0, 1.2, 0, 0], o); o += 4; U.set([...fwd, 0], o); o += 4;
  U.set([right[0], right[1], right[2], 0], o); o += 4; U.set([up[0], up[1], up[2], 0], o); o += 4;
  U.set([P.fog, mor, segs.length, heads.length], o); o += 4;
  U.set([P.fuse, P.glow, 0, 0], o); o += 4;
  for (const h of PAL[P.pal]) { U.set([...lin(h), 1], o); o += 4; }
  for (let i = 0; i < MAX_HEADS; i++) { U.set(heads[i] || [0, 0, 0, 0], o); o += 4; }
  BB.fill(0); BE.fill(0);
  blobs.forEach((b, i) => { BB.set([b.x, b.y, b.z, b.r], i * 4); BE.set([b.seed, b.charge, now - b.born, 0], i * 4); });
  SB.fill(0);
  segs.forEach((s, i) => { SB.set([...s[0], s[2], ...s[1], 0.06], i * 8); });

  device.queue.writeBuffer(ubuf, 0, U);
  device.queue.writeBuffer(bbuf, 0, BB);
  device.queue.writeBuffer(ebuf, 0, BE);
  device.queue.writeBuffer(sbuf, 0, SB);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({ colorAttachments: [{ view: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'store', clearValue: { r: 0, g: 0, b: 0, a: 1 } }] });
  pass.setPipeline(pipe); pass.setBindGroup(0, bind); pass.draw(3); pass.end();
  device.queue.submit([enc.finish()]);
  $('stats').textContent = `${fps.toFixed(0)} fps · blobs ${blobs.length} · trails ${trails.length}`;
  requestAnimationFrame(frame);
}
// a little matter at start so the world is alive before the first note
for (let i = 0; i < 6; i++) { const a = rnd(-1, 1), R = rnd(8, 22); spawnBlob(Math.sin(a) * R, Math.cos(a) * R, 0.9); }
blobs.forEach((b) => (b.born -= 10));
window.__lab = { play, reset, P, get blobs() { return blobs; }, setView: (y, p) => { yaw = y; pitch = p; }, toggleDemo };
requestAnimationFrame(frame);
