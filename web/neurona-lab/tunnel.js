// tunnel.js — the Mind tunnel: a liquid, organic tube around the seated viewer. Same method as the neuron:
// a FIXED mesh (rings around the X axis, denser near the seat) whose vertices slide in the vertex shader onto the
// wall's isosurface. The wall = a cylinder smooth-unioned with big spheres on a (angle x depth) grid; the grid slides
// TOWARD the viewer (Flow), so the deformation comes at you while the tube itself never moves. Unlit: two colours by a
// light from the luminous core + a fixed bias, the joints between bubbles glow, and a pale fog hides and lights the far end.
// Units: metres. Unreal axes: X forward (down the tunnel), Z up. The viewer sits at the origin.

export const TUNNEL_WGSL = /* wgsl */`
struct TU {
  viewProj: mat4x4f,
  eye: vec4f,          // camera position, time
  a: vec4f,            // R0, cell length Lz, cells around (N), flow phase (metres travelled)
  b: vec4f,            // bubble size, bubble depth, smoothness k, wobble
  c: vec4f,            // fog density, fog start, crevice amount, crevice reach
  lit: vec4f,          // lit colour (linear), brightness
  shd: vec4f,          // shade colour (linear), glow in the joints
  fog: vec4f,          // fog colour (linear), glow on the rims
  L: vec4f,            // shade direction bias (in the material), light from the core
  glow: vec4f,         // glow colour (linear), small-bubble lattice scale
  seat: vec4f,         // the head (ray origin of the wall mesh)
  q: vec4f,            // per-pixel normals on/off, 0, 0, 0
};
@group(0) @binding(0) var<uniform> t: TU;

const PI2: f32 = 6.2831853;

fn hash2(i: i32, j: i32) -> vec4f {
  var h = u32(i) * 374761393u + u32(j) * 668265263u;
  h = (h ^ (h >> 13u)) * 1274126177u; h = h ^ (h >> 16u);
  let a = f32(h & 1023u) / 1023.0; let b = f32((h >> 10u) & 1023u) / 1023.0;
  let c = f32((h >> 20u) & 1023u) / 1023.0;
  var h2 = h * 2654435761u; h2 = h2 ^ (h2 >> 15u);
  return vec4f(a, b, c, f32(h2 & 1023u) / 1023.0);
}

fn sminT(r: vec4f, d: vec4f, k: f32) -> vec4f {
  let h = clamp(0.5 + 0.5 * (r.x - d.x) / k, 0.0, 1.0);
  return vec4f(mix(r.x, d.x, h) - k * h * (1.0 - h), mix(r.yzw, d.yzw, h));
}

// wall field: F > 0 = inside the tunnel (empty), F < 0 = wall. Returns (F, grad).
fn wall(p: vec3f) -> vec4f {
  let r = length(p.yz) + 1e-6;
  let th = atan2(p.z, p.y);
  let q = p.x + t.a.w;                                   // flow coordinate: the features slide toward the viewer
  let R0 = t.a.x;
  // gentle large-scale breathing of the radius (slides with the flow too)
  let a1 = 2.0 * th + q * 0.23 + 1.3; let a2 = q * 0.11 + t.eye.w * 0.07; let a3 = 3.0 * th - q * 0.17;
  let Rw = R0 * (1.0 + 0.10 * sin(a1) * sin(a2) + 0.06 * sin(a3));
  // EXACT gradient of (Rw - r), ripples included (the old one ignored them: the light did not match the shape)
  let dRth = R0 * (0.20 * cos(a1) * sin(a2) + 0.18 * cos(a3));
  let dRq = R0 * (0.10 * (0.23 * cos(a1) * sin(a2) + 0.11 * sin(a1) * cos(a2)) - 0.0102 * cos(a3));
  let r2 = r * r;
  var res = vec4f(Rw - r, dRq, -p.y / r - dRth * p.z / r2, -p.z / r + dRth * p.y / r2);
  // two lattices of spheres: big bubbles (cell Lz) and small ones (cell Lz * glow.w). Each cell: its own size, depth, phase.
  for (var layer = 0; layer < 2; layer++) {
    let sc = select(1.0, t.glow.w, layer == 1);
    let Lz = t.a.y * sc;
    let N = select(t.a.z, round(t.a.z / sc), layer == 1);
    let dth = PI2 / N;
    let ci = i32(floor((th + PI2) / dth)); let cj = i32(floor(q / Lz));
    for (var di = -1; di <= 1; di++) {
      for (var dj = -1; dj <= 1; dj++) {
        let ii = ((ci + di) % i32(N) + i32(N)) % i32(N); let jj = cj + dj;
        let h = hash2(ii + layer * 7919, jj);
        // MORPHING (b.w): every bubble drifts and breathes at its own slow pace, so neighbours merge and part elegantly
        let tm = t.eye.w;
        let thc = (f32(ci + di) + 0.5 + (h.x - 0.5) * 0.8 + 0.32 * t.b.w * sin(tm * (0.08 + 0.06 * h.z) + h.y * 6.28)) * dth;
        let qc = (f32(jj) + 0.5 + (h.y - 0.5) * 0.8 + 0.30 * t.b.w * sin(tm * (0.07 + 0.05 * h.x) + h.w * 6.28)) * Lz;
        // sizes vary a lot (pow): many small balls, a few big ones
        let rs = Lz * t.b.x * (0.30 + 0.75 * h.z * h.z) * (1.0 + 0.2 * t.b.w * sin(tm * (0.11 + 0.07 * h.w) + h.x * 6.28));
        // some sit deep inside the lumen (centre inside the tunnel): round, separate-looking balls
        // ...but never closer to the axis than half the radius: the near ones stay around you, not on your face
        // NO-OVERHANG rule: seen from the axis, a sphere hides part of itself unless its tangent point lies behind the wall:
        // sqrt(rc^2 - rs^2) >= R0 - margin. Bubbles still come in up to ~0.9 m, but the relief stays continuous.
        let rc = max(R0 + rs * (1.0 - t.b.y * (0.45 + 0.9 * h.w)), sqrt((R0 + 0.06) * (R0 + 0.06) + rs * rs));   // tangent a bit behind the wall: softer flanks, no jagged silhouettes
        let c = vec3f(qc - t.a.w, rc * cos(thc), rc * sin(thc));
        let v = p - c; let l = length(v) + 1e-6;
        res = sminT(res, vec4f(l - rs, v / l), t.b.z * mix(1.0, 0.6, f32(layer)));
      }
    }
  }
  return res;
}

// exact normal: tetrahedral finite differences (4 evaluations). The analytic smooth-min gradient ignored the radius
// ripples and did not match the shape ("the normals look weird").
fn nrmWall(p: vec3f) -> vec3f {
  let e = 0.015;
  let k1 = vec3f(1.0, -1.0, -1.0); let k2 = vec3f(-1.0, -1.0, 1.0); let k3 = vec3f(-1.0, 1.0, -1.0); let k4 = vec3f(1.0, 1.0, 1.0);
  return normalize(k1 * wall(p + k1 * e).x + k2 * wall(p + k2 * e).x + k3 * wall(p + k3 * e).x + k4 * wall(p + k4 * e).x);
}

// ---- DROPS: they swell out of the wall toward the centre, stretch a neck, almost let go, and sink back.
// Each has its own little mesh (an icosphere projected from its centre, like the neuron's tips), because the wall mesh,
// seen from the axis, can only make relief: it cannot draw a neck.
struct Drop { c: vec4f, n: vec4f, k: vec4f };    // (centre, radius) (neck centre, neck radius) (k, 0, 0, 0)
@group(0) @binding(1) var<storage, read> drops: array<Drop>;

fn dropField(p: vec3f, i: u32) -> f32 {
  let D = drops[i];
  var f = wall(p).x;
  // F > 0 empty. Solids are negative: union = smooth MIN of the (negated-positive) distances
  let dn = length(p - D.n.xyz) - D.n.w;
  let dd = length(p - D.c.xyz) - D.c.w;
  // the wall field is "+ inside the tunnel": a solid's distance is the same sign convention (positive outside the solid)
  var r = sminT(vec4f(f, 0.0, 0.0, 0.0), vec4f(dn, 0.0, 0.0, 0.0), D.k.x).x;
  r = sminT(vec4f(r, 0.0, 0.0, 0.0), vec4f(dd, 0.0, 0.0, 0.0), D.k.x).x;
  return r;
}
// drop field WITH its gradient (for per-pixel normals): wall (exact grad) smooth-union neck and drop spheres
fn dropFieldG(p: vec3f, i: u32) -> vec4f {
  let D = drops[i];
  var r = wall(p);
  let vn = p - D.n.xyz; let ln = length(vn) + 1e-6;
  r = sminT(r, vec4f(ln - D.n.w, vn / ln), D.k.x);
  let vd = p - D.c.xyz; let ld = length(vd) + 1e-6;
  r = sminT(r, vec4f(ld - D.c.w, vd / ld), D.k.x);
  return r;
}
// d(drop + neck) - d(wall): <= k means the drop owns the point
fn dropGap(p: vec3f, i: u32) -> f32 {
  let D = drops[i];
  let dd = sminT(vec4f(length(p - D.n.xyz) - D.n.w, 0.0, 0.0, 0.0), vec4f(length(p - D.c.xyz) - D.c.w, 0.0, 0.0, 0.0), D.k.x).x;
  return dd - wall(p).x;
}
fn nrmDrop(p: vec3f, i: u32) -> vec3f {
  let e = 0.01;
  let k1 = vec3f(1.0, -1.0, -1.0); let k2 = vec3f(-1.0, -1.0, 1.0); let k3 = vec3f(-1.0, 1.0, -1.0); let k4 = vec3f(1.0, 1.0, 1.0);
  return normalize(k1 * dropField(p + k1 * e, i) + k2 * dropField(p + k2 * e, i) + k3 * dropField(p + k3 * e, i) + k4 * dropField(p + k4 * e, i));
}

struct TOut {
  @builtin(position) pos: vec4f,
  @location(0) wp: vec3f,
  @location(1) nrm: vec3f,
  @location(2) ao: f32,
  @location(3) @interpolate(flat) di: u32,      // drop index (wall: 9999)
};

@vertex fn vs_t(@location(0) at: vec2f) -> TOut {
  // each vertex: a ray from the tube's AXIS outward. The wall bubbles are placed so that none hides part of itself from
  // the axis (see rc below), so this relief has no jumps: no curtains, no combs. Round, free-looking spheres and necks
  // are the drops, with their own meshes.
  let o = vec3f(at.x, 0.0, 0.0);
  let dir = vec3f(0.0, cos(at.y), sin(at.y));
  var s = 0.0;
  for (var i = 0; i < 28; i++) {
    let f = wall(o + dir * s).x;
    if (f < 0.002) { break; }
    s += f * 0.9;
  }
  for (var i = 0; i < 2; i++) {                          // Newton polish
    let fg = wall(o + dir * s);
    s = s - clamp(fg.x / min(dot(fg.yzw, dir), -0.1), -0.05, 0.05);
  }
  let p = o + dir * s;
  let n = nrmWall(p);                                      // points into the tunnel
  // crevice occlusion: how much room there is in front of the wall
  let h = t.c.w;
  let ao = clamp(wall(p + n * h).x / h, 0.0, 1.0);
  var out: TOut;
  out.pos = t.viewProj * vec4f(p, 1.0);
  out.wp = p; out.nrm = n; out.ao = ao; out.di = 9999u;
  return out;
}

@vertex fn vs_d(@location(0) at: vec4f) -> TOut {
  let i = u32(at.w);
  let o = drops[i].c.xyz; let dir = normalize(at.xyz);
  // from inside the drop outward to the union skin (drop + neck + wall)
  var s = 0.0;
  for (var k = 0; k < 16; k++) {
    let f = dropField(o + dir * s, i);
    if (f > -0.003) { break; }
    s += -f * 0.9;
  }
  // the drop draws its whole skin; rays are capped so the ones that run through a neighbouring wall bubble stay inside
  // (hidden) instead of landing on its far side. WHAT it owns is decided per PIXEL in fs_d (a clean cut, not a saw-tooth).
  s = min(s, 3.2 * drops[i].c.w + drops[i].k.x);
  let p = o + dir * s;
  let n = nrmDrop(p, i);
  let h = t.c.w;
  let ao = clamp(dropField(p + n * h, i) / h, 0.0, 1.0);
  var out: TOut;
  out.pos = t.viewProj * vec4f(p, 1.0);
  out.wp = p; out.nrm = n; out.ao = ao; out.di = i;
  return out;
}

fn toSrgbT(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}

fn shadeT(v: TOut) -> vec4f {
  // PER-PIXEL normal and crevice, from the field at this pixel (as Breath's metaball does): the shading follows the true
  // shape instead of being smeared over long, stretched triangles. q.x = 1 on (0 = per vertex, cheaper).
  var n = normalize(v.nrm);
  var ao = v.ao;
  if (t.q.x > 0.5) {
    var g: vec4f;
    if (v.di < 9999u) { g = dropFieldG(v.wp, v.di); } else { g = wall(v.wp); }
    n = normalize(g.yzw + vec3f(1e-9, 0.0, 0.0));
    let h = t.c.w;
    var f2: f32;
    if (v.di < 9999u) { f2 = dropFieldG(v.wp + n * h, v.di).x; } else { f2 = wall(v.wp + n * h).x; }
    ao = clamp(f2 / h, 0.0, 1.0);
  }
  let V = normalize(t.eye.xyz - v.wp);
  // MATTE form shading: the light comes from the luminous core of the tunnel (toward the axis and toward the viewer),
  // biased by a fixed direction. Every bubble is lit on the side that faces the centre and sinks into blue-violet outside.
  let toAxis = -normalize(vec3f(0.0, v.wp.y, v.wp.z) + vec3f(0.0, 1e-5, 0.0));
  let L = normalize(toAxis * t.L.w + t.L.xyz);              // mostly from the glowing core ahead, a little from the axis
  let dif = clamp((dot(n, L) + 0.04) / 1.04, 0.0, 1.0);    // matte Lambert, almost no wrap: the shade side really shows
  var col = mix(t.shd.rgb, t.lit.rgb, dif * dif * (3.0 - 2.0 * dif)) * t.lit.w;
  // light in the DIVISIONS: only the tight joints between bubbles glow (soft, warm, from inside)
  let joint = pow(1.0 - ao, 3.0) * t.shd.w;
  col = mix(col, t.glow.rgb, clamp(joint, 0.0, 1.0));
  // and a pale rim where a bubble turns away and overlaps the one behind
  let rim = pow(1.0 - abs(dot(n, V)), 4.0) * t.fog.w;
  col = mix(col, t.glow.rgb, clamp(rim, 0.0, 1.0));
  // pale fog: hides the far end and makes it glow
  let d = length(v.wp - t.eye.xyz);
  var fogA = 1.0 - exp(-max(d - t.c.y, 0.0) * t.c.x);
  fogA = max(fogA, max(smoothstep(20.0, 31.0, v.wp.x), smoothstep(3.0, 6.5, -v.wp.x)));   // the tube ends at +34 / -7 m
  col = mix(col, t.fog.rgb, fogA);
  return vec4f(toSrgbT(col), 1.0);
}

// drops: where the drop's skin lies on (or behind) the plain wall, the wall mesh draws it: discard there. In that zone the
// smooth union has settled onto the wall, so both skins are the same and the cut is invisible (no z-fighting fringe).
@fragment fn fs_t(v: TOut) -> @location(0) vec4f { return shadeT(v); }
@fragment fn fs_d(v: TOut) -> @location(0) vec4f {
  // per-pixel ownership: past the margin k the smooth union has settled onto the wall, so the wall mesh draws it.
  if (dropGap(v.wp, v.di) > drops[v.di].k.x) { discard; }
  return shadeT(v);
}
`;

// the fixed tube: rings around X, denser near the seat. Per vertex: (x, angle).
export function buildTunnelMesh(around = 256, xBack = -7, xFront = 34) {
  const xs = [];
  const step = (x) => 0.045 + 0.022 * Math.abs(x);
  for (let x = 0; x <= xFront; x += step(x)) xs.push(x);
  const back = []; for (let x = -step(0); x >= xBack; x -= step(x)) back.push(x);
  const rings = back.reverse().concat(xs);
  const verts = new Float32Array(rings.length * around * 2), idx = [];
  rings.forEach((x, k) => { for (let j = 0; j < around; j++) { const o = (k * around + j) * 2; verts[o] = x; verts[o + 1] = 2 * Math.PI * j / around; } });
  for (let k = 0; k < rings.length - 1; k++) for (let j = 0; j < around; j++) {
    const a0 = k * around + j, a1 = k * around + (j + 1) % around, b0 = a0 + around, b1 = a1 + around;
    idx.push(a0, a1, b0, a1, b1, b0);
  }
  return { verts, idx: new Uint32Array(idx), rings: rings.length };
}

// drop meshes: one icosphere per drop. Per vertex: (direction xyz, drop index).
export function buildDropMesh(count, level = 4) {
  const t = (1 + Math.sqrt(5)) / 2, nrm = (v) => { const l = Math.hypot(...v); return v.map(x => x / l); };
  let V = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(nrm);
  let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
    [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let l = 0; l < level; l++) {
    const cache = new Map(), NF = [];
    const mid = (a, b) => { const key = a < b ? a * 1e6 + b : b * 1e6 + a; if (!cache.has(key)) { const m = V[a].map((x, k) => x + V[b][k]); V.push(nrm(m)); cache.set(key, V.length - 1); } return cache.get(key); };
    for (const [a, b, c] of F) { const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); NF.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); }
    F = NF;
  }
  const verts = new Float32Array(count * V.length * 4), idx = new Uint32Array(count * F.length * 3);
  for (let d = 0; d < count; d++) {
    V.forEach((v, k) => verts.set([v[0], v[1], v[2], d], (d * V.length + k) * 4));
    F.forEach((f, k) => idx.set([f[0] + d * V.length, f[1] + d * V.length, f[2] + d * V.length], (d * F.length + k) * 3));
  }
  return { verts, idx, perDrop: F.length * 3 };
}
