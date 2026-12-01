// Hang Visual — how "La trama" and "El dosel" build up, as a light real-time film (WebGPU raymarch).
// Same forms as the Blender study (tools/hang_visual/propuesta_formas.py): a Voronoi web (strands along the cell edges)
// and a vault whose cells open like eyes. ~5 minutes of experience compressed into 46 s; each note of the hang grows a part.
// This is a look-and-behaviour study, not the Quest implementation (that would be baked meshes + vertex growth).
const $ = (id) => document.getElementById(id);
const canvas = $('c');
const fail = (m) => { const e = $('err'); e.style.display = 'flex'; e.textContent = m; };
if (!navigator.gpu) { fail('WebGPU no está disponible. Ábrelo en Chrome o Edge.'); throw 0; }
const adapter = await navigator.gpu.requestAdapter();
const device = await adapter.requestDevice();
const ctx = canvas.getContext('webgpu');
const fmt = navigator.gpu.getPreferredCanvasFormat();
ctx.configure({ device, format: fmt, alphaMode: 'opaque' });

const EYE = [0, 1.2, 0];
const T_END = 46, BLOOM0 = 35, BLOOM1 = 42;
const lin = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }); };

// ---------------- integer hash shared with the shader (pcg3d) ----------------
function pcg3(x, y, z) {
  x = (Math.imul(x, 1664525) + 1013904223) >>> 0; y = (Math.imul(y, 1664525) + 1013904223) >>> 0; z = (Math.imul(z, 1664525) + 1013904223) >>> 0;
  x = (x + Math.imul(y, z)) >>> 0; y = (y + Math.imul(z, x)) >>> 0; z = (z + Math.imul(x, y)) >>> 0;
  x = (x ^ (x >>> 16)) >>> 0; y = (y ^ (y >>> 16)) >>> 0; z = (z ^ (z >>> 16)) >>> 0;
  x = (x + Math.imul(y, z)) >>> 0; y = (y + Math.imul(z, x)) >>> 0; z = (z + Math.imul(x, y)) >>> 0;
  return [x / 4294967295, y / 4294967295, z / 4294967295];
}
function nearestSeed(p, S) {
  const c = p.map((v) => Math.floor(v / S));
  let best = null, bd = 1e9;
  for (let dz = -1; dz <= 1; dz++) for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
    const ci = [c[0] + dx, c[1] + dy, c[2] + dz], h = pcg3(ci[0] + 4096, ci[1] + 4096, ci[2] + 4096);
    const s = ci.map((v, k) => (v + h[k]) * S), d = Math.hypot(s[0] - p[0], s[1] - p[1], s[2] - p[2]);
    if (d < bd) { bd = d; best = s; }
  }
  return best;
}

// ---------------- the score: when and where each note grows something ----------------
const TIMES = [1.5, 4, 6.5, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33];
const NOTES = [3, 5, 1, 6, 2, 7, 4, 0, 5, 3, 6, 1, 7, 2, 4, 5];
const dirOf = (az, el) => { az *= Math.PI / 180; el *= Math.PI / 180; return [Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)]; };
const TRAMA_DIRS = [[8, 8], [-22, 22], [30, -2], [-45, 5], [50, 30], [-12, 45], [15, 60], [-70, 25], [72, 8], [-35, -5], [40, 50], [-55, 55], [0, 75], [85, 35], [-88, 10], [25, 22]];
const DOSEL_DIRS = [[0, 40], [-25, 55], [28, 30], [-50, 30], [45, 58], [-10, 75], [70, 35], [-75, 45], [15, 22], [-38, 20], [55, 18], [-60, 65], [30, 80], [85, 25], [-88, 22], [5, 55]];
const tramaNotes = TRAMA_DIRS.map(([a, e]) => { const d = dirOf(a, e), R = 5.4; return nearestSeed([EYE[0] + d[0] * R, EYE[1] + d[1] * R * 0.8, EYE[2] + d[2] * R], 1.35); });
const doselNotes = DOSEL_DIRS.map(([a, e]) => { const d = dirOf(a, e); const q = [d[0], d[1], d[2]]; const l = Math.hypot(...q); return q.map((v) => v / l); });

// ---------------- shader ----------------
const WGSL = /* wgsl */`
struct U {
  res: vec2f, t: f32, mode: f32,
  cam: vec4f, fwd: vec4f, right: vec4f, up: vec4f,
  a: vec4f,                      // nNotes, focal, bloom, steps
  notes: array<vec4f, 16>,       // trama: growth centre (world) · dosel: direction · w = time of the note
};
@group(0) @binding(0) var<uniform> u: U;

const EYE = vec3f(0.0, 1.2, 0.0);
const HANG = vec3f(0.0, 0.72, 0.85);
const SQ = 0.78;
const R0 = 7.6;
const MINEL = 0.2079;
const CREAM = vec3f(0.896, 0.823, 0.746);
const CORAL = vec3f(0.799, 0.423, 0.319);
const BACK = vec3f(0.708, 0.332, 0.235);
const PEARL = vec3f(0.904, 0.651, 0.539);
const GROUND = vec3f(0.863, 0.784, 0.718);
const SKYTOP = vec3f(0.509, 0.468, 0.701);
const SKYHOR = vec3f(0.896, 0.716, 0.631);

fn pcg3(vin: vec3u) -> vec3u {
  var v = vin * 1664525u + vec3u(1013904223u);
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  v = v ^ (v >> vec3u(16u));
  v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return v;
}
fn h3(c: vec3i) -> vec3f { return vec3f(pcg3(bitcast<vec3u>(c + vec3i(4096)))) * (1.0 / 4294967295.0); }
fn smin(a: f32, b: f32, k: f32) -> f32 { let h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); return mix(b, a, h) - k * h * (1.0 - h); }
fn smax(a: f32, b: f32, k: f32) -> f32 { return -smin(-a, -b, k); }

struct Vo { f1: f32, f2: f32, f3: f32, seed: vec3f, id: vec3i };
fn voro(p: vec3f, S: f32) -> Vo {
  let q = p / S; let ip = vec3i(floor(q));
  var o: Vo; o.f1 = 1e5; o.f2 = 1e5; o.f3 = 1e5; o.seed = vec3f(0.0); o.id = vec3i(0);
  for (var z = -1; z <= 1; z++) { for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
    let c = ip + vec3i(x, y, z);
    let s = (vec3f(c) + h3(c)) * S;
    let d = length(p - s);
    if (d < o.f1) { o.f3 = o.f2; o.f2 = o.f1; o.f1 = d; o.seed = s; o.id = c; }
    else if (d < o.f2) { o.f3 = o.f2; o.f2 = d; }
    else if (d < o.f3) { o.f3 = d; }
  } } }
  return o;
}
// soft Voronoi: S = sum of exp(-k (d_i - f1)). ~1 inside a cell, ~2 on a wall, ~3 on an edge, ~4 at a vertex.
// It is smooth everywhere, so strands and openings come out round, never faceted.
struct Sv { s: f32, f1: f32, seed: vec3f, id: vec3i };
fn svoro(p: vec3f, S: f32, k: f32) -> Sv {
  let q = p / S; let ip = vec3i(floor(q));
  var o: Sv; o.f1 = 1e5; o.s = 0.0; o.seed = vec3f(0.0); o.id = vec3i(0);
  var acc = 0.0;
  for (var z = -1; z <= 1; z++) { for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
    let c = ip + vec3i(x, y, z);
    let s = (vec3f(c) + 0.12 + 0.76 * h3(c)) * S;
    let d = length(p - s);
    acc += exp(-k * d);
    if (d < o.f1) { o.f1 = d; o.seed = s; o.id = c; }
  } } }
  o.s = acc * exp(k * o.f1);
  return o;
}
fn backOut(x: f32) -> f32 { let c = 1.4; let y = clamp(x, 0.0, 1.0) - 1.0; return 1.0 + (c + 1.0) * y * y * y + c * y * y; }

fn groundH(x: f32, z: f32) -> f32 {
  let k = clamp((length(vec2f(x, z)) - 5.0) / 12.0, 0.0, 1.0);
  return k * (0.45 * sin(x * 0.19 + 1.3) * cos(z * 0.15) + 0.25 * sin(z * 0.29 + x * 0.11));
}

// ----- La trama: strands along the edges of irregular cells, revealed around each note's growth centre
fn growR(dt: f32) -> f32 { return 1.9 * (1.0 - exp(-dt / 2.2)) + 0.035 * dt + u.a.z * 2.8; }
fn trama(p: vec3f) -> vec2f {
  let v = p - EYE; let vs = vec3f(v.x, v.y / 0.8, v.z); let r = length(vs) + 1e-4;
  let band = abs(r - 6.3) - 2.2;
  let behind = -(v.z / r + 0.35) * r;
  var g = 1e5;
  let n = i32(u.a.x);
  for (var i = 0; i < n; i++) {
    let nt = u.notes[i];
    if (u.t > nt.w) { g = smin(g, length(p - nt.xyz) - growR(u.t - nt.w), 0.8); }
  }
  let bound = max(max(band, behind), g);
  var res = vec2f(bound - 0.15, 0.0);
  if (bound < 0.45) {
    let V = svoro(p, 1.35, 7.0);
    let thr = 2.45 - 0.35 * sin(p.x * 0.9 + 1.1) * cos(p.z * 0.7 + p.y * 1.3) - 0.15 * sin(p.y * 2.3 + p.x * 1.7);
    var e = (thr - V.s) * 0.11;                         // strands where three or more cells meet, swelling at the vertices
    e = smax(e, band, 0.7); e = smax(e, behind, 0.8); e = smax(e, g, 0.6);
    res = vec2f(e, 0.0);
  }
  for (var i = 0; i < n; i++) {                    // the note stays: a pearl in the middle of its cell
    let nt = u.notes[i];
    let k = (u.t - nt.w - 0.5) / 1.6;
    if (k > 0.0) {
      let dp = length(p - nt.xyz) - 0.27 * backOut(k);
      if (dp < res.x) { res = vec2f(dp, 2.0); }
    }
  }
  return res;
}

// ----- El dosel: a vault whose cells open like eyes where the notes land
fn shellR(d: vec3f) -> f32 { return R0 * (1.0 + 0.07 * sin(d.x * 5.1 + 1.2) * cos(d.z * 4.3) + 0.05 * sin(d.y * 6.7 + d.x * 2.0)); }
fn dosel(p: vec3f) -> vec2f {
  let v = p - EYE; let vq = vec3f(v.x, v.y / SQ, v.z); let r = length(vq) + 1e-4; let dir = vq / r;
  let R = shellR(dir);
  var sh = abs(r - R) * 0.85 - (0.2 + 0.08 * sin(dir.x * 3.7 + dir.z * 2.9) * cos(dir.y * 4.1));
  if (dir.y < MINEL) { sh = max(sh, (MINEL - dir.y) * R); }
  var res = vec2f(sh - 0.1, 0.0);
  let n = i32(u.a.x);
  if (sh < 0.5) {
    let pon = EYE + vec3f(dir.x * R, dir.y * R * SQ, dir.z * R);
    let V = svoro(pon, 1.7, 5.0);
    let sv = V.seed - EYE; let sq = normalize(vec3f(sv.x, sv.y / SQ, sv.z));
    let hh = h3(V.id + vec3i(77));
    var o = 0.0;
    for (var i = 0; i < n; i++) {
      let nt = u.notes[i];
      if (u.t > nt.w) {
        let dt = u.t - nt.w;
        let ang = acos(clamp(dot(sq, nt.xyz), -1.0, 1.0));
        let spread = 0.42 * (1.0 - exp(-dt / 2.5)) + 0.012 * dt;
        o = max(o, clamp((spread - ang) / 0.12, 0.0, 1.0));
      }
    }
    o = max(o, clamp(u.a.z * 1.4 - hh.x * 0.6, 0.0, 1.0));
    if (hh.z < 0.12) { o = 0.0; }                        // some pores stay asleep
    let oe = smoothstep(0.0, 1.0, o);
    let w = mix(-0.6, mix(0.18, 0.5, hh.y), oe);         // the eye opens from the centre of its cell (S≈1) outward
    let hole = (V.s - 1.0 - w) * 0.35;                    // > 0 on the bridges, < 0 inside the open eye
    let lip = 0.12 * exp(-pow(hole / 0.06, 2.0)) * oe;
    res = vec2f(smax(sh - lip, -hole, 0.1), 0.0);
    if (hh.x < 0.4 && oe > 0.3) {
      let c = EYE + vec3f(sq.x * (R - 0.3), sq.y * (R - 0.3) * SQ, sq.z * (R - 0.3));
      let dp = length(p - c) - 0.3 * smoothstep(0.3, 1.0, oe);
      if (dp < res.x) { res = vec2f(dp, 2.0); }
    }
  }
  // the warm second layer seen through the eyes
  let R2 = R * 1.45;
  var sh2 = abs(r - R2) * 0.85 - 0.3;
  if (dir.y < MINEL - 0.05) { sh2 = max(sh2, (MINEL - 0.05 - dir.y) * R2); }
  var d2 = sh2 - 0.1;
  if (sh2 < 0.6) {
    let V2 = svoro(EYE + vec3f(dir.x * R2, dir.y * R2 * SQ, dir.z * R2), 4.0, 2.0);
    let h2 = h3(V2.id + vec3i(19));
    let w2 = select(-1.0, 0.35, h2.x < 0.4);
    d2 = smax(sh2, -(V2.s - 1.0 - w2) * 0.6, 0.3);
  }
  if (d2 < res.x) { res = vec2f(d2, 1.0); }
  return res;
}

fn mapF(p: vec3f) -> vec2f {
  var res: vec2f;
  if (u.mode > 0.5) { res = dosel(p); } else { res = trama(p); }   // (select() would evaluate both)
  let dg = (p.y - groundH(p.x, p.z)) * 0.9;
  if (dg < res.x) { res = vec2f(dg, 3.0); }
  let q = (p - HANG) / vec3f(0.26, 0.085, 0.26);
  let dh = (length(q) - 1.0) * 0.085;
  if (dh < res.x) { res = vec2f(dh, 4.0); }
  return res;
}
fn normalAt(p: vec3f, e: f32) -> vec3f {
  let k = vec2f(1.0, -1.0);
  return normalize(k.xyy * mapF(p + k.xyy * e).x + k.yyx * mapF(p + k.yyx * e).x + k.yxy * mapF(p + k.yxy * e).x + k.xxx * mapF(p + k.xxx * e).x);
}
fn ao(p: vec3f, n: vec3f) -> f32 {
  var o = 0.0; var w = 1.0;
  for (var i = 1; i <= 5; i++) { let h = 0.13 * f32(i); o += w * (h - mapF(p + n * h).x); w *= 0.72; }
  return clamp(1.0 - o * 1.5, 0.0, 1.0);
}
fn shadow(ro: vec3f, rd: vec3f) -> f32 {
  var res = 1.0; var t = 0.06;
  for (var i = 0; i < 26; i++) {
    let h = mapF(ro + rd * t).x;
    res = min(res, 7.0 * h / t);
    if (res < 0.02 || t > 9.0) { break; }
    t += clamp(h, 0.05, 0.7);
  }
  return clamp(res, 0.0, 1.0);
}
fn sky(rd: vec3f) -> vec3f { return mix(SKYHOR, SKYTOP, smoothstep(-0.05, 0.8, rd.y)); }

@vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
  let p = array(vec2f(-1.0, -3.0), vec2f(-1.0, 1.0), vec2f(3.0, 1.0));
  return vec4f(p[i], 0.0, 1.0);
}
@fragment fn fs(@builtin(position) fc: vec4f) -> @location(0) vec4f {
  let uv = (vec2f(fc.x, u.res.y - fc.y) * 2.0 - u.res) / u.res.y;
  let ro = u.cam.xyz;
  let rd = normalize(u.fwd.xyz * u.a.y + u.right.xyz * uv.x + u.up.xyz * uv.y);
  var t = 0.05; var hit = false; var m = 0.0;
  let steps = i32(u.a.w);
  for (var i = 0; i < steps; i++) {
    let r = mapF(ro + rd * t);
    if (r.x < 0.0012 * t) { hit = true; m = r.y; break; }
    t += r.x * 0.75;
    if (t > 70.0) { break; }
  }
  var col = sky(rd);
  if (hit) {
    let p = ro + rd * t;
    var n = normalAt(p, max(0.003, 0.0012 * t));
    n = normalize(n + 0.018 * vec3f(sin(p.y * 61.0 + p.z * 23.0), sin(p.z * 57.0 + p.x * 29.0), sin(p.x * 63.0 + p.y * 19.0)));   // fine grain
    let L = select(normalize(vec3f(-0.85, 0.5, 0.25)), normalize(vec3f(-0.5, 0.8, 0.35)), u.mode > 0.5);
    let occ = ao(p, n);
    let sh = shadow(p + n * 0.02, L);
    var base = CREAM;
    if (m < 0.5) { base = mix(CORAL, CREAM, smoothstep(0.0, 0.75, occ)); }          // occlusion changes the hue
    else if (m < 1.5) { base = mix(BACK * 0.8, BACK, smoothstep(0.2, 0.95, occ)); }
    else if (m < 2.5) { base = PEARL; }
    else if (m < 3.5) { base = GROUND; }
    else { base = vec3f(0.82, 0.74, 0.69); }
    let dif = max(dot(n, L), 0.0) * sh;
    let skyL = 0.5 + 0.5 * n.y;
    let bounce = 0.5 - 0.5 * n.y;
    var c = base * (vec3f(1.0, 0.93, 0.84) * dif * 1.45 + mix(SKYHOR, SKYTOP, 0.6) * skyL * 0.5 * mix(0.45, 1.0, occ) + GROUND * bounce * 0.3 * occ);
    if (m > 1.5 && m < 2.5) { c += PEARL * 0.12 * pow(max(dot(n, -rd), 0.0), 2.0); }    // a soft inner light in the pearls
    col = mix(c, sky(rd), clamp(1.0 - exp(-t * 0.012), 0.0, 0.6));
  }
  col = 1.0 - exp(-col * 1.6);
  return vec4f(pow(col, vec3f(1.0 / 2.2)), 1.0);
}
`;
const module = device.createShaderModule({ code: WGSL });
const info = await module.getCompilationInfo();
if (info.messages.some((m) => m.type === 'error')) { fail('Shader error:\n' + info.messages.filter((m) => m.type === 'error').map((m) => m.lineNum + ': ' + m.message).join('\n')); throw 0; }
const pipe = device.createRenderPipeline({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: fmt }] }, primitive: { topology: 'triangle-list' } });
const UF = 4 + 16 + 4 + 64;
const ubuf = device.createBuffer({ size: UF * 4, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
const bind = device.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: ubuf } }] });

// ---------------- audio: the hang ----------------
let AC = null, bus = null, soundOn = false;
const SCALE = [146.83, 220.0, 233.08, 261.63, 293.66, 329.63, 349.23, 392.0];
function audio() {
  if (AC) return;
  AC = new AudioContext();
  bus = AC.createGain(); bus.gain.value = 0.8; bus.connect(AC.destination);
  const rev = AC.createConvolver(), len = AC.sampleRate * 4, ir = AC.createBuffer(2, len, AC.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3); }
  rev.buffer = ir; const wet = AC.createGain(); wet.gain.value = 0.4; bus.connect(rev); rev.connect(wet); wet.connect(AC.destination);
}
function note(i) {
  if (!soundOn) return;
  audio();
  const f = SCALE[i % 8], now = AC.currentTime, out = AC.createGain();
  out.gain.value = 0; out.connect(bus);
  out.gain.linearRampToValueAtTime(0.2, now + 0.008); out.gain.exponentialRampToValueAtTime(0.0006, now + 3.8);
  [[1, 1], [2.0, 0.35], [2.98, 0.12], [4.1, 0.05]].forEach(([m, a]) => {
    const o = AC.createOscillator(); o.type = 'sine'; o.frequency.value = f * m;
    const g = AC.createGain(); g.gain.value = a; o.connect(g); g.connect(out); o.start(now); o.stop(now + 3.9);
  });
}

// ---------------- UI / timeline ----------------
let mode = 0, tl = 0, playing = true, speed = 1, quality = 1, last = performance.now() / 1000;
const QUAL = [{ name: 'baja', scale: 0.35, steps: 110 }, { name: 'media', scale: 0.5, steps: 140 }, { name: 'alta', scale: 0.75, steps: 170 }];
let yawU = 0, pitchU = 0, drag = null;
const track = $('track');
for (const t of [...TIMES, BLOOM0]) { const d = document.createElement('div'); d.className = 'tick'; d.style.left = (t / T_END * 100) + '%'; track.appendChild(d); }
track.addEventListener('pointerdown', (e) => { const r = track.getBoundingClientRect(); tl = Math.max(0, Math.min(T_END, (e.clientX - r.left) / r.width * T_END)); });
const setMode = (m) => { mode = m; tl = 0; $('bTrama').classList.toggle('on', m === 0); $('bDosel').classList.toggle('on', m === 1); };
$('bTrama').onclick = () => setMode(0); $('bDosel').onclick = () => setMode(1);
$('bPlay').onclick = () => { playing = !playing; $('bPlay').textContent = playing ? 'Pausa' : 'Reproducir'; };
$('bRestart').onclick = () => { tl = 0; playing = true; $('bPlay').textContent = 'Pausa'; };
$('bSpeed').onclick = () => { speed = speed === 1 ? 2 : speed === 2 ? 0.5 : 1; $('bSpeed').textContent = `Velocidad ${speed}×`; };
$('bSound').onclick = () => { soundOn = !soundOn; if (soundOn) audio(); $('bSound').textContent = 'Sonido: ' + (soundOn ? 'sí' : 'no'); };
$('bQual').onclick = () => { quality = (quality + 1) % 3; $('bQual').textContent = 'Calidad: ' + QUAL[quality].name; };
canvas.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, yaw: yawU, pitch: pitchU }; });
window.addEventListener('pointermove', (e) => { if (!drag) return; yawU = drag.yaw + (e.clientX - drag.x) * 0.004; pitchU = Math.max(-0.6, Math.min(0.9, drag.pitch - (e.clientY - drag.y) * 0.004)); });
window.addEventListener('pointerup', () => { drag = null; });
window.addEventListener('keydown', (e) => { if (e.key === ' ') { $('bPlay').click(); e.preventDefault(); } if (e.key === '1') setMode(0); if (e.key === '2') setMode(1); });

function caption(t, n) {
  const min = Math.min(5, t / T_END * 5);
  const when = `≈ minuto ${min.toFixed(1)} de 5 · ${n} ${n === 1 ? 'nota' : 'notas'}`;
  let what;
  if (n === 0) what = mode === 0 ? 'Vacío. Solo el hang.' : 'Una bóveda cerrada, quieta.';
  else if (t < BLOOM0) what = mode === 0 ? 'Cada nota hace brotar un trozo de la trama, con su perla.' : 'Cada nota abre ojos en la bóveda, con su perla.';
  else what = mode === 0 ? 'La trama florece y te envuelve.' : 'La bóveda se abre en encaje.';
  return `<b>${what}</b> &nbsp; ${when}`;
}

// ---------------- frame ----------------
const U = new Float32Array(UF);
let fpsAcc = 0, fpsN = 0, fps = 0;
function frame() {
  const now = performance.now() / 1000, dt = Math.min(0.1, now - last); last = now;
  fpsAcc += dt; fpsN++; if (fpsAcc > 0.5) { fps = fpsN / fpsAcc; fpsAcc = 0; fpsN = 0; }
  const prev = tl;
  if (playing) { tl += dt * speed; if (tl > T_END + 2) tl = 0; }
  TIMES.forEach((t, i) => { if (prev < t && tl >= t) note(NOTES[i]); });
  const t = Math.min(tl, T_END);
  const nPlayed = TIMES.filter((x) => x <= t).length;
  const bloom = Math.min(1, Math.max(0, (t - BLOOM0) / (BLOOM1 - BLOOM0)));

  draw(t, nPlayed, bloom);
  requestAnimationFrame(frame);
}
function draw(t, nPlayed, bloom) {
  const Q = QUAL[quality];
  const cw = Math.max(320, Math.floor(innerWidth * Q.scale)), ch = Math.max(180, Math.floor(innerHeight * Q.scale));
  if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; }
  const yaw = yawU + 0.22 * Math.sin(t * 0.09), pitch = pitchU + (mode === 0 ? 0.1 : 0.3);
  const fwd = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
  const right = [Math.cos(yaw), 0, -Math.sin(yaw)];
  const up = [fwd[1] * right[2] - fwd[2] * right[1], fwd[2] * right[0] - fwd[0] * right[2], fwd[0] * right[1] - fwd[1] * right[0]];

  let o = 0; const put = (a) => { U.set(a, o); o += 4; };
  put([cw, ch, t, mode]); put([...EYE, 0]); put([...fwd, 0]); put([...right, 0]); put([...up, 0]);
  put([16, 1 / Math.tan(37.5 * Math.PI / 180), bloom, Q.steps]);
  const src = mode === 0 ? tramaNotes : doselNotes;
  for (let i = 0; i < 16; i++) put([...src[i], TIMES[i]]);
  device.queue.writeBuffer(ubuf, 0, U);
  const enc = device.createCommandEncoder();
  const pass = enc.beginRenderPass({ colorAttachments: [{ view: ctx.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'store', clearValue: { r: 0, g: 0, b: 0, a: 1 } }] });
  pass.setPipeline(pipe); pass.setBindGroup(0, bind); pass.draw(3); pass.end();
  device.queue.submit([enc.finish()]);
  if (snapName) { const nm = snapName; snapName = null; canvas.toBlob((b) => fetch('http://127.0.0.1:8796/' + nm, { method: 'POST', body: b }).catch(() => {}), 'image/png'); }

  $('fill').style.width = (t / T_END * 100) + '%';
  $('label').innerHTML = caption(t, nPlayed);
  $('stats').textContent = `${fps.toFixed(0)} fps`;
}
// deterministic capture of one frame at time t (for the videos): render, then send the PNG to the local save server
async function capture(t, name) {
  playing = false; tl = t;
  const nPlayed = TIMES.filter((x) => x <= t).length;
  const bloom = Math.min(1, Math.max(0, (t - BLOOM0) / (BLOOM1 - BLOOM0)));
  draw(t, nPlayed, bloom);
  const blob = await new Promise((r) => canvas.toBlob(r, 'image/png'));
  await fetch('http://127.0.0.1:8796/' + name, { method: 'POST', body: blob });
}
let snapName = null;
window.__hv = { capture, snap: (n) => (snapName = n), seek: (x) => (tl = x), setMode, pause: () => { playing = false; }, play: () => { playing = true; }, setQuality: (q) => (quality = q) };
requestAnimationFrame(frame);
