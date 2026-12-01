// Builds the pre-made structure ONCE (as it would be built offline for the Quest):
// SDF of an organic porous shell around the user → surface-nets mesh → per-vertex bake
// (ambient occlusion + soft shadow of a fixed key light + growth cluster centre + random) → hollows for the note spheres.
// Mesh space: the user's eye is the origin. Everything here is static; at runtime only a cheap vertex/fragment shader runs.
const TAU = Math.PI * 2;
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const smin = (a, b, k) => { const h = clamp(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h); };
const smax = (a, b, k) => -smin(-a, -b, k);

self.onmessage = (e) => {
  const { res, cell, thick, form, rin, depth, key } = e.data;
  const t0 = performance.now();
  const f = TAU / cell, mid = rin + depth * 0.5, half = depth * 0.5;
  function sdf(x, y, z) {
    const r = Math.hypot(x, y, z);
    const shell = Math.abs(r - mid) - half;
    if (shell > 1.2) return shell;
    const X = x * f, Y = y * f, Z = z * f;
    // two layers of static warp: organic, never a regular lattice
    const qx = X + 1.1 * Math.sin(Y * 0.33 + 1.7) + 0.45 * Math.sin(Z * 0.71 + 0.3);
    const qy = Y + 1.1 * Math.sin(Z * 0.29 + 0.4) + 0.45 * Math.sin(X * 0.67 + 2.2);
    const qz = Z + 1.1 * Math.sin(X * 0.31 + 2.1) + 0.45 * Math.sin(Y * 0.73 + 1.1);
    const g = Math.sin(qx) * Math.cos(qy) + Math.sin(qy) * Math.cos(qz) + Math.sin(qz) * Math.cos(qx);
    // thickness varies slowly across space: some heavy membranes, some thin bridges
    const tv = 0.5 + 0.5 * Math.sin(x * 0.23 + y * 0.19 + z * 0.27 + 1.3) * Math.cos(x * 0.13 - z * 0.17 + 0.4);
    const th = thick * (0.55 + 0.75 * tv);
    const d = form === 0 ? (Math.abs(g) - th * 0.4) / (f * 1.7) : (1.45 - th - g) / (f * 1.9);
    return smax(d, shell, 0.8);
  }

  // ---- sample the field ----
  const B = rin + depth + 0.4;
  const N = Math.ceil((2 * B) / res) + 1, h = (2 * B) / (N - 1);
  const F = new Float32Array(N * N * N);
  const id = (i, j, k) => i + N * (j + N * k);
  for (let k = 0; k < N; k++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++)
    F[id(i, j, k)] = sdf(-B + i * h, -B + j * h, -B + k * h);

  // ---- surface nets ----
  const M = N - 1;
  const cellV = new Int32Array(M * M * M).fill(-1);
  const cid = (i, j, k) => i + M * (j + M * k);
  const pos = [];
  const C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]];
  const E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  const v = new Float32Array(8);
  for (let k = 0; k < M; k++) for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) {
    let mask = 0;
    for (let c = 0; c < 8; c++) { v[c] = F[id(i + C[c][0], j + C[c][1], k + C[c][2])]; if (v[c] < 0) mask |= 1 << c; }
    if (mask === 0 || mask === 255) continue;
    let sx = 0, sy = 0, sz = 0, n = 0;
    for (const [a, b] of E) {
      if ((v[a] < 0) === (v[b] < 0)) continue;
      const t = v[a] / (v[a] - v[b]);
      sx += C[a][0] + (C[b][0] - C[a][0]) * t; sy += C[a][1] + (C[b][1] - C[a][1]) * t; sz += C[a][2] + (C[b][2] - C[a][2]) * t; n++;
    }
    cellV[cid(i, j, k)] = pos.length / 3;
    pos.push(-B + (i + sx / n) * h, -B + (j + sy / n) * h, -B + (k + sz / n) * h);
  }
  const tris = [];
  const quad = (a, b, c, d) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; tris.push(a, b, c, a, c, d); };
  for (let k = 1; k < M; k++) for (let j = 1; j < M; j++) for (let i = 1; i < M; i++) {
    const s0 = F[id(i, j, k)] < 0;
    if (s0 !== (F[id(i + 1, j, k)] < 0)) quad(cellV[cid(i, j - 1, k - 1)], cellV[cid(i, j, k - 1)], cellV[cid(i, j, k)], cellV[cid(i, j - 1, k)]);
    if (s0 !== (F[id(i, j + 1, k)] < 0)) quad(cellV[cid(i - 1, j, k - 1)], cellV[cid(i, j, k - 1)], cellV[cid(i, j, k)], cellV[cid(i - 1, j, k)]);
    if (s0 !== (F[id(i, j, k + 1)] < 0)) quad(cellV[cid(i - 1, j - 1, k)], cellV[cid(i, j - 1, k)], cellV[cid(i, j, k)], cellV[cid(i - 1, j, k)]);
  }
  const nv = pos.length / 3;

  // ---- growth clusters: each ~1.4 m chunk grows from its own centre ----
  const VS = 0.8, ckey = (x, y, z) => (Math.floor(x / VS) + 64) + 128 * ((Math.floor(y / VS) + 64) + 128 * (Math.floor(z / VS) + 64));
  const acc = new Map();
  for (let q = 0; q < nv; q++) {
    const kk = ckey(pos[q * 3], pos[q * 3 + 1], pos[q * 3 + 2]);
    let a = acc.get(kk); if (!a) { a = [0, 0, 0, 0]; acc.set(kk, a); }
    a[0] += pos[q * 3]; a[1] += pos[q * 3 + 1]; a[2] += pos[q * 3 + 2]; a[3]++;
  }
  const hash = (n) => { const s = Math.sin(n * 12.9898) * 43758.5453; return s - Math.floor(s); };

  // ---- bake: normal, AO, key-light soft shadow ----
  const out = new Float32Array(nv * 13);
  const DIRS = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
  for (let q = 0; q < nv; q++) {
    const x = pos[q * 3], y = pos[q * 3 + 1], z = pos[q * 3 + 2], e = 0.02;
    let nx = sdf(x + e, y - e, z - e) * 1 + sdf(x - e, y - e, z + e) * -1 + sdf(x - e, y + e, z - e) * -1 + sdf(x + e, y + e, z + e) * 1;
    let ny = sdf(x + e, y - e, z - e) * -1 + sdf(x - e, y - e, z + e) * -1 + sdf(x - e, y + e, z - e) * 1 + sdf(x + e, y + e, z + e) * 1;
    let nz = sdf(x + e, y - e, z - e) * -1 + sdf(x - e, y - e, z + e) * 1 + sdf(x - e, y + e, z - e) * -1 + sdf(x + e, y + e, z + e) * 1;
    const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
    const gs = Math.max(0.2, nl / (4 * e));                 // local gradient: turns the field into ~metres
    const sd = (px, py, pz) => sdf(px, py, pz) / gs;
    // occlusion along the normal (creases) …
    let o = 0, w = 1;
    for (let s = 1; s <= 5; s++) { const hh = 0.18 * s; o += w * (hh - sd(x + nx * hh, y + ny * hh, z + nz * hh)); w *= 0.7; }
    const aoN = clamp(1 - o * 0.9, 0, 1);
    // … and how open the surroundings are (deep holes, inner faces)
    let open = 0;
    for (const d of DIRS) {
      let dx = nx + d[0] * 0.8, dy = ny + d[1] * 0.8, dz = nz + d[2] * 0.8; const dl = Math.hypot(dx, dy, dz) || 1;
      dx /= dl; dy /= dl; dz /= dl;
      open += clamp(sd(x + dx * 1.0, y + dy * 1.0, z + dz * 1.0) / 0.8, 0, 1);
    }
    const ao = aoN * (0.35 + 0.65 * open / 6);
    // soft shadow of the fixed key light
    let sh = 1, t = 0.1;
    const ox = x + nx * 0.04, oy = y + ny * 0.04, oz = z + nz * 0.04;
    for (let s = 0; s < 26; s++) {
      const hh = sd(ox + key[0] * t, oy + key[1] * t, oz + key[2] * t);
      sh = Math.min(sh, 4 * hh / t);
      if (sh < 0.02) break;
      t += clamp(hh, 0.06, 0.8);
      if (t > 2.2) break;                                   // local shadow: the closed shell must not black itself out
    }
    const kk = ckey(x, y, z), a = acc.get(kk);
    const o13 = q * 13;
    out[o13] = x; out[o13 + 1] = y; out[o13 + 2] = z;
    out[o13 + 3] = nx; out[o13 + 4] = ny; out[o13 + 5] = nz;
    out[o13 + 6] = a[0] / a[3]; out[o13 + 7] = a[1] / a[3]; out[o13 + 8] = a[2] / a[3];
    out[o13 + 9] = ao; out[o13 + 10] = clamp(sh, 0, 1); out[o13 + 11] = hash(kk); out[o13 + 12] = 0;
  }

  // ---- hollows where a note sphere can nest ----
  const st = Math.max(2, Math.round(0.35 / h)), cand = [];
  for (let k = st; k < N - st; k += st) for (let j = st; j < N - st; j += st) for (let i = st; i < N - st; i += st) {
    const val = F[id(i, j, k)];
    if (val < 0.16) continue;
    const x = -B + i * h, y = -B + j * h, z = -B + k * h, r = Math.hypot(x, y, z);
    if (Math.abs(r - mid) - half > -0.35 || r > rin + depth * 0.62) continue;
    if (val < F[id(i + st, j, k)] || val < F[id(i - st, j, k)] || val < F[id(i, j + st, k)] || val < F[id(i, j - st, k)] || val < F[id(i, j, k + st)] || val < F[id(i, j, k - st)]) continue;
    cand.push([x, y, z, val]);
  }
  cand.sort((a, b) => b[3] - a[3]);
  const pockets = [];
  for (const c of cand) {
    if (pockets.some((p) => Math.hypot(p[0] - c[0], p[1] - c[1], p[2] - c[2]) < 1.5)) continue;
    pockets.push([c[0], c[1], c[2], Math.max(0.25, Math.min(0.48, c[3] * 1.3))]);
  }
  // ---- growth chunks by TRIANGLE: every triangle belongs to exactly one chunk (border vertices are duplicated),
  //      so a collapsed chunk is a point, never a sheet stretched to its neighbour ----
  const nt = tris.length / 3, tk = new Float64Array(nt), tacc = new Map();
  for (let t = 0; t < nt; t++) {
    const a = tris[t * 3] * 3, b = tris[t * 3 + 1] * 3, c = tris[t * 3 + 2] * 3;
    const cx = (pos[a] + pos[b] + pos[c]) / 3, cy = (pos[a + 1] + pos[b + 1] + pos[c + 1]) / 3, cz = (pos[a + 2] + pos[b + 2] + pos[c + 2]) / 3;
    const ck = ckey(cx, cy, cz); tk[t] = ck;
    let m = tacc.get(ck); if (!m) { m = [0, 0, 0, 0]; tacc.set(ck, m); }
    m[0] += cx; m[1] += cy; m[2] += cz; m[3]++;
  }
  let fin = new Float32Array(Math.ceil(nv * 1.5) * 13), nf = 0;
  const I = new Uint32Array(tris.length), vmap = new Map();
  for (let t = 0; t < nt; t++) {
    const ck = tk[t], m = tacc.get(ck);
    for (let c = 0; c < 3; c++) {
      const v = tris[t * 3 + c], key = ck * nv + v;
      let ix = vmap.get(key);
      if (ix === undefined) {
        if ((nf + 1) * 13 > fin.length) { const g = new Float32Array(fin.length * 1.5 | 0); g.set(fin); fin = g; }
        fin.set(out.subarray(v * 13, v * 13 + 13), nf * 13);
        fin[nf * 13 + 6] = m[0] / m[3]; fin[nf * 13 + 7] = m[1] / m[3]; fin[nf * 13 + 8] = m[2] / m[3];
        fin[nf * 13 + 11] = hash(ck);
        ix = nf++; vmap.set(key, ix);
      }
      I[t * 3 + c] = ix;
    }
  }
  const verts = fin.slice(0, nf * 13);
  let aoS = 0, shS = 0; for (let q = 0; q < nf; q++) { aoS += verts[q * 13 + 9]; shS += verts[q * 13 + 10]; }
  self.postMessage({ log: `bake: mean AO ${(aoS / nf).toFixed(2)} · mean shadow ${(shS / nf).toFixed(2)} · ${nf} verts` });
  const P = new Float32Array(pockets.flat());
  self.postMessage({ verts, idx: I, pockets: P, ms: performance.now() - t0 }, [verts.buffer, I.buffer, P.buffer]);
};
