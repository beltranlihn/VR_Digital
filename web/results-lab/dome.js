// dome.js — the meshes of the dome and of the drawing inside it.
// Dome space: unit radius, the base circle on z = 0 (the HUD's face), z toward you. The glass is a cap of height h
// (× radius); the night interior is a whole ellipsoid (the cap in front, a shallower bowl behind, into the cradle).
// The drawing: each stroke as a flat ribbon (two vertices per point: the "As drawn" and "Light" designs) and as a round
// tube (8 per point: "Sculpture"). Vertex (16 floats): p, tangent, side, ink, [width, drawn at, u, flag].

export function buildCap(h, back = 0) {
  // back = 0: the glass cap (z ≥ 0); back > 0: the whole ellipsoid, its back half of depth `back`
  const NT = back > 0 ? 64 : 36, NP = 96, pos = [], idx = [];
  for (let i = 0; i <= NT; i++) {
    const th = (back > 0 ? Math.PI : Math.PI / 2) * i / NT;
    for (let j = 0; j <= NP; j++) {
      const ph = 2 * Math.PI * j / NP, x = Math.sin(th) * Math.cos(ph), y = Math.sin(th) * Math.sin(ph), c = Math.cos(th);
      const hz = c >= 0 ? h : back, z = c * hz;
      const n = [x, y, hz > 1e-4 ? c / hz : 1]; const l = Math.hypot(...n);
      pos.push(x, y, z, n[0] / l, n[1] / l, n[2] / l);
    }
  }
  for (let i = 0; i < NT; i++) for (let j = 0; j < NP; j++) { const a = i * (NP + 1) + j, b = a + 1, c = a + NP + 1, d = c + 1; idx.push(a, b, c, b, d, c); }
  return { data: new Float32Array(pos), idx: new Uint32Array(idx) };
}

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

export function buildStrokes(D) {
  const HEAD = [0, 1.2, 0];
  const strip = [], sIdx = [], tube = [], tIdx = [];
  let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  const NR = 8;
  for (const s of D.strokes) {
    const P = s.pts, n = P.length;
    const T = P.map((p, i) => norm(sub(P[Math.min(n - 1, i + 1)], P[Math.max(0, i - 1)])));
    // the ribbon faces the visitor's head (it was drawn by someone facing it); no flips along the stroke
    let prev = null;
    const SD = P.map((p, i) => {
      let sd = norm(cross(T[i], norm(sub(HEAD, p))));
      if (prev && dot(sd, prev) < 0) sd = sd.map(v => -v);
      prev = sd; return sd;
    });
    const s0 = strip.length / 16, t0 = tube.length / 16;
    for (let i = 0; i < n; i++) {
      const u = s.len[i] / s.L, taper = Math.min(1, u / 0.06, (1 - u) / 0.06) ** 0.6;
      const w = s.w * Math.max(0.05, taper), td = s.t0 + (s.t1 - s.t0) * u;
      for (let c = 0; c < 3; c++) { mn[c] = Math.min(mn[c], P[i][c]); mx[c] = Math.max(mx[c], P[i][c]); }
      for (const f of [-1, 1]) strip.push(...P[i], ...T[i], ...SD[i], ...s.col, w, td, s.len[i], f);
      const B = cross(T[i], SD[i]);
      for (let k = 0; k < NR; k++) {
        const a = 2 * Math.PI * k / NR, d = [Math.cos(a) * SD[i][0] + Math.sin(a) * B[0], Math.cos(a) * SD[i][1] + Math.sin(a) * B[1], Math.cos(a) * SD[i][2] + Math.sin(a) * B[2]];
        tube.push(...P[i], ...T[i], ...d, ...s.col, w, td, s.len[i], 0);
      }
    }
    for (let i = 0; i < n - 1; i++) {
      const a = s0 + 2 * i; sIdx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
      for (let k = 0; k < NR; k++) {
        const k1 = (k + 1) % NR, A = t0 + i * NR + k, B2 = t0 + i * NR + k1, C = A + NR, E = B2 + NR;
        tIdx.push(A, B2, C, B2, E, C);
      }
    }
  }
  // the drawing's bounding sphere (to fit it in the dome)
  const c = [(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2];
  let R = 0;
  for (const s of D.strokes) for (const p of s.pts) R = Math.max(R, Math.hypot(p[0] - c[0], p[1] - c[1], p[2] - c[2]) + s.w);
  return { strip: new Float32Array(strip), sIdx: new Uint32Array(sIdx), tube: new Float32Array(tube), tIdx: new Uint32Array(tIdx), center: c, radius: R };
}
