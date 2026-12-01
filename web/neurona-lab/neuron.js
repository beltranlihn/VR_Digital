// neuron.js — the neuron's SKELETON, ported 1:1 from tools/neurona_mind/nr_neuron3.py (v3 "liquid").
// This is the only per-frame CPU work: ~90 primitives. In Unreal it is the BP (or a 1-draw render-target pass)
// that writes them to a small float texture the mesh material reads. Everything heavy happens in the vertex shader.
//
// Primitive layout (16 floats): [type, ax, ay, az,  bx, by, bz, ra,  rb, k, group, kgroup,  cx, cy, cz, R]
//   type 0 sphere (a, ra) · type 1 tapered segment a->b, radius ra->rb · k = its own smoothness · group / kgroup =
//   group-wise union (each arm joins itself first, then the whole arm joins the body with kgroup) · (c, R) = bounds.
// Units: core radius ~0.6. Unreal axes: X forward (away from the viewer), Z up.

export const PAR = {
  Seed: 5, NBody: 5, NArms: 7, Beads: 4,
  Tempo: 1.7,
  Core: 0.60, CoreHi: 0.08,
  BodySpread: 0.40, BodyCurl: 0.36, BodyR: 0.60, BodyK: 0.48,
  BodySpeed: 0.42, Attract: 0.35, AttractSpeed: 0.18,
  Len: 0.7, LenHi: 2.5, LenBreath: 0.40, LenSpeed: 0.21,
  Drift: 0.55, DriftSpeed: 0.11,          // each arm wanders over the sphere (rad)
  Tumble: 0.07,                            // the whole amoeba turns slowly, around an axis that also drifts (rad/s)
  Base: 0.17, BaseHi: 0.38, Neck: 0.055, NeckHi: 0.03, Taper: 1.6,
  Bulb: 0.17, BulbHi: 0.30, BulbBreath: 0.20,
  TipFlare: 0.80, TipK: 0.55,
  KArm: 0.20, KArmHi: 0.45, KBulb: 0.12,
  Warp: 0.28, WarpHi: 0.40, WarpFreq: 0.55, WarpSpeed: 2.2,
  Stretch: 1.5,
};

export const NB = 5, NA = 7, NSEG = 8;                 // body droplets, arms, segments per arm
export const PRIMS_PER_ARM = NSEG + 4;                 // 8 segments + neck + tip + 2 satellites
export const NPRIM = NB + NA * PRIMS_PER_ARM;          // 89
export const NPIECE = NB + NA * 2;                     // body icos, then per arm: tube, tip ico
const GAINS = [1.5, 0.65, 1.15, 0.5, 1.3, 0.8, 0.95];
export const TIP_LEVEL = GAINS.map(g => (g > 1.0 ? 4 : 3));

// ---- fixed random tables (seeded): the same shape character as the offline prototype
function mulberry32(a) {
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const rnd = mulberry32(PAR.Seed * 7919 + 17);
const U = (lo, hi) => lo + (hi - lo) * rnd();
const gauss = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());
const PH = Array.from({ length: 64 }, () => Array.from({ length: 6 }, () => U(0, 2 * Math.PI)));
// arm directions spread over the WHOLE sphere (Fibonacci + random rotation), not a ring facing the camera
const ARMD = (() => {
  const out = [], ga = Math.PI * (3 - Math.sqrt(5)), ax = [gauss(), gauss(), gauss()], al = Math.hypot(...ax), an = U(0, 6.28);
  const k = ax.map(x => x / al), c = Math.cos(an), s = Math.sin(an);
  for (let i = 0; i < NA; i++) {
    const y = 1 - 2 * (i + 0.5) / NA, r = Math.sqrt(1 - y * y), th = ga * i;
    const v = [r * Math.cos(th), y, r * Math.sin(th)];
    const kv = k[0] * v[0] + k[1] * v[1] + k[2] * v[2];
    const kx = [k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0]];
    out.push([0, 1, 2].map(j => v[j] * c + kx[j] * s + k[j] * kv * (1 - c)));   // Rodrigues
  }
  return out;
})();
const BDIR = Array.from({ length: NB }, () => { const v = [gauss(), gauss(), gauss()]; const l = Math.hypot(...v); return v.map(x => x / l); });

// ---- tiny vec3 helpers
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const len = a => Math.hypot(a[0], a[1], a[2]);
const norm = a => { const l = len(a) || 1e-9; return [a[0] / l, a[1] / l, a[2] / l]; };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// slow tumble of the whole amoeba: rotation by angle Tumble*T around an axis that drifts on the sphere
function tumble(v, T) {
  const k = norm([Math.sin(T * 0.031 + 0.4), Math.cos(T * 0.023 + 1.1), Math.sin(T * 0.027 + 2.3) + 0.3]);
  const an = PAR.Tumble * T, c = Math.cos(an), s = Math.sin(an), kv = dot(k, v), kx = cross(k, v);
  return [0, 1, 2].map(j => v[j] * c + kx[j] * s + k[j] * kv * (1 - c));
}
const perp = (d, v) => { const w = sub(v, mul(d, dot(v, d))); const l = len(w); return l > 1e-9 ? mul(w, 1 / l) : [0, 0, 0]; };

// Output buffers (reused every frame)
export const prims = new Float32Array(NPRIM * 16);
export const own = new Float32Array(NPRIM * 16);
export const pieces = new Float32Array(NPIECE * 8);    // (kind, group, arm, reach), (cx, cy, cz, 0)
export const arms = new Float32Array(NA * 20);         // 4 Bezier control points + ring reference (vec4 each)

let np = 0;
function put(type, a, b, ra, rb, k, group) {
  const o = np * 16;
  prims[o] = type; prims[o + 1] = a[0]; prims[o + 2] = a[1]; prims[o + 3] = a[2];
  prims[o + 4] = b[0]; prims[o + 5] = b[1]; prims[o + 6] = b[2]; prims[o + 7] = ra;
  prims[o + 8] = rb; prims[o + 9] = k; prims[o + 10] = group; prims[o + 11] = 0;
  np++;
}

// a: activity 0..1 (already smoothed) · T: shape clock in seconds (integrated, so Tempo changes never jump)
export function skeleton(act, T) {
  const P = PAR;
  const a = Math.min(Math.max(act, 0), 1);
  np = 0;
  const Rc = P.Core + P.CoreHi * a;
  const namp = Rc * (P.Warp + P.WarpHi * a), nkf = P.WarpFreq / Rc, tn = T * P.WarpSpeed;
  const warp = (p, amt) => {
    const x = p[0] * nkf, y = p[1] * nkf, z = p[2] * nkf, t = tn;
    const c = [1.3 * Math.cos(1.3 * y + t * 0.171) - Math.cos(z + t * 0.137 + 0.7),
               1.3 * Math.cos(1.3 * z + t * 0.193 + 1.3) - Math.cos(x + t * 0.151),
               1.3 * Math.cos(1.3 * x + t * 0.127 + 3.3) - Math.cos(y + t * 0.163 + 5.2)];
    return mul(c, namp * amt / 1.8);
  };
  // ---- body: droplets orbiting like Breath's metaball
  const cs = P.BodySpeed;
  const att = P.Attract * (0.5 + 0.5 * Math.sin(T * P.AttractSpeed)) * (1 - 0.5 * a);
  const bodyC = [], bodyR = [];
  for (let j = 0; j < NB; j++) {
    const c = [Math.sin(T * cs + j * 1.7), Math.cos(T * cs * 0.83 + j * 2.3), Math.sin(T * cs * 1.31 + j * 0.9)];
    const Pj = add(mul(tumble(BDIR[j], T), Rc * P.BodySpread * (1 + 0.5 * a) * (1 - att)), mul(c, Rc * P.BodyCurl * (0.7 + 0.5 * a)));
    const R = Rc * P.BodyR * (1 + 0.25 * Math.sin(T * 0.3 + PH[j][0])) * (0.9 + 0.2 * a);
    put(0, Pj, [0, 0, 0], R, 0, P.BodyK + 0.15 * a, j);
    bodyC.push(Pj); bodyR.push(R);
    const q = j * 8; pieces[q] = 0; pieces[q + 1] = j; pieces[q + 2] = -1; pieces[q + 3] = R * 1.6 * 1.3;
    pieces[q + 4] = Pj[0]; pieces[q + 5] = Pj[1]; pieces[q + 6] = Pj[2];
  }
  const bc0 = mul(bodyC.reduce((s, c) => add(s, c), [0, 0, 0]), 1 / NB);
  // ---- arms: one smooth curve each, migrating around the body; a metaball tip at the end
  let gid = NB;
  for (let i = 0; i < NA; i++) {
    const g = 1 + (GAINS[i] - 1) * (0.4 + 0.6 * a), ph = PH[i];
    // wander over the sphere around its home direction, then the whole amoeba's slow tumble
    const D0 = ARMD[i], e1 = perp(D0, [ph[0] - 3, ph[1] - 3, ph[2] - 3]), e2 = cross(D0, e1);
    const wa = P.Drift * Math.sin(T * P.DriftSpeed + ph[0]) + 0.5 * P.Drift * Math.sin(T * P.DriftSpeed * 2.3 + ph[1]);
    const wb = P.Drift * Math.sin(T * P.DriftSpeed * 1.3 + ph[2]) + 0.5 * P.Drift * Math.sin(T * P.DriftSpeed * 1.9 + ph[3]);
    const d = tumble(norm(add(add(D0, mul(e1, wa)), mul(e2, wb))), T);
    const breathe = 1 + P.LenBreath * Math.sin(T * P.LenSpeed * (0.8 + 0.4 * i / NA) + ph[3]);
    const L = Rc * (P.Len + P.LenHi * a * g) * breathe;
    let ws = 0; const w = bodyC.map(c => { const e = Math.exp(dot(sub(c, bc0), d) / (0.25 * Rc)); ws += e; return e; });
    let root = [0, 0, 0]; bodyC.forEach((c, j) => { root = add(root, mul(c, w[j] / ws)); });
    root = add(mul(root, 0.6), mul(bc0, 0.4));
    const b1 = perp(d, [Math.sin(ph[4]), Math.cos(ph[5]), 0.6]);
    const bend = L * (0.15 + 0.25 * a) * Math.sin(T * 0.23 + ph[4]);
    const Ltot = Rc * 0.45 + L;
    const cps = [0, 1 / 3, 2 / 3, 1].map(u => {
      const p = add(add(root, mul(d, Rc * 0.45 + L * u)), mul(b1, bend * Math.sin(Math.PI * u)));
      return add(p, warp(p, 0.25 + 1.1 * u));
    });
    const pts = [];
    for (let k = 0; k <= NSEG; k++) {
      const u = k / NSEG, v = 1 - u;
      pts.push(add(add(mul(cps[0], v * v * v), mul(cps[1], 3 * v * v * u)), add(mul(cps[2], 3 * v * u * u), mul(cps[3], u * u * u))));
    }
    let arc = 0; for (let k = 0; k < NSEG; k++) arc += len(sub(pts[k + 1], pts[k]));
    const thin = Math.min(1, P.Stretch * Ltot / Math.max(arc, 1e-6));
    const rB = Rc * (P.Base + P.BaseHi * a) * (0.6 + 0.4 * g);
    const rN = Rc * (P.Neck + P.NeckHi * a) * (0.75 + 0.3 * g) * thin;
    const rad = pts.map((_, k) => rN + (rB - rN) * Math.pow(1 - k / NSEG, P.Taper));
    const ga = gid++;
    for (let s = 0; s < NSEG; s++) {
      const k = s === 0 ? P.KArm + P.KArmHi * a : 0.12 * Math.min(rad[s], rad[s + 1]);
      put(1, pts[s], pts[s + 1], rad[s], rad[s + 1], k, ga);
    }
    // tip: drifts on its own; the neck stretches and thins (never snaps); 2 satellites make it a metaball
    const Rb = Rc * (P.Bulb + P.BulbHi * a * Math.pow(g, 1.2)) * (1 + P.BulbBreath * Math.sin(T * 0.37 + ph[5]));
    const tdir = norm(sub(pts[NSEG], pts[NSEG - 1]));
    const wob = [Math.sin(T * 0.31 + ph[0]), Math.sin(T * 0.27 + ph[2]), Math.sin(T * 0.35 + ph[4])];
    const gap = Rb * (0.45 + 0.55 * (0.5 + 0.5 * Math.sin(T * 0.19 + ph[3])));
    const bcen = add(add(pts[NSEG], mul(tdir, gap)), mul(wob, Rb * 0.35));
    const nl = len(sub(bcen, pts[NSEG])) / Math.max(Rb, 1e-6);
    const rneck = rad[NSEG] * Math.max(Math.pow(Math.min(1, 1 / Math.max(nl, 1e-6)), 0.5), 0.55);
    const gb = gid++;
    put(1, pts[NSEG], bcen, rneck, rneck * 1.3, P.KBulb * Rc, gb);
    put(0, bcen, [0, 0, 0], Rb, 0, P.TipFlare * Rb, gb);
    for (let q = 0; q < 2; q++) {
      const wq = [Math.sin(T * 0.55 + ph[q] + 1.3 * q), Math.cos(T * 0.47 + ph[q + 2]), Math.sin(T * 0.61 + ph[q + 4] - 0.7 * q)];
      const dq = norm(add(norm(wq), mul(tdir, 0.6)));
      const off = Rb * (0.52 + 0.20 * Math.sin(T * 0.43 + ph[q + 1]));
      const rq = Rb * (0.58 - 0.14 * q) * (1 + 0.15 * Math.sin(T * 0.71 + ph[q + 3]));
      put(0, add(bcen, mul(dq, off)), [0, 0, 0], rq, 0, P.TipK * Rb, gb);
    }
    // pieces + arm curve (the VS evaluates the tube on the Bezier; rings framed against b1, the arm's own reference)
    let q = (NB + 2 * i) * 8;
    pieces[q] = 1; pieces[q + 1] = ga; pieces[q + 2] = i; pieces[q + 3] = rB * 1.3 * 1.3;
    q = (NB + 2 * i + 1) * 8;
    pieces[q] = 0; pieces[q + 1] = gb; pieces[q + 2] = -1; pieces[q + 3] = (Rb + gap) * 1.3;
    pieces[q + 4] = bcen[0]; pieces[q + 5] = bcen[1]; pieces[q + 6] = bcen[2];
    for (let c = 0; c < 4; c++) arms.set([...cps[c], 0], i * 20 + c * 4);
    arms.set([...b1, 0], i * 20 + 16);
  }
  // ---- group smoothness (k of each group's first primitive), bounds, reach + max k
  let kmax = 0, lastG = -1, kg = 0;
  for (let j = 0; j < NPRIM; j++) {
    const o = j * 16;
    if (prims[o + 10] !== lastG) { lastG = prims[o + 10]; kg = prims[o + 9]; }
    prims[o + 11] = kg; kmax = Math.max(kmax, prims[o + 9]);
    if (prims[o] < 0.5) { prims[o + 12] = prims[o + 1]; prims[o + 13] = prims[o + 2]; prims[o + 14] = prims[o + 3]; prims[o + 15] = prims[o + 7]; }
    else {
      prims[o + 12] = 0.5 * (prims[o + 1] + prims[o + 4]); prims[o + 13] = 0.5 * (prims[o + 2] + prims[o + 5]); prims[o + 14] = 0.5 * (prims[o + 3] + prims[o + 6]);
      prims[o + 15] = 0.5 * Math.hypot(prims[o + 4] - prims[o + 1], prims[o + 5] - prims[o + 2], prims[o + 6] - prims[o + 3]) + Math.max(prims[o + 7], prims[o + 8]);
    }
  }
  for (let p = 0; p < NPIECE; p++) pieces[p * 8 + 3] += kmax;
  // ---- OWNERSHIP primitives: each segment counts as a thin shaft (its smaller radius) and, if it starts inside the
  // body, from where it leaves the body. The body (rays from its centres) draws the membrane, the tube the shaft.
  own.set(prims);
  const dBody = p => { let m = 1e9; for (let j = 0; j < NB; j++) m = Math.min(m, len(sub(p, bodyC[j])) - bodyR[j]); return m; };
  for (let j = NB; j < NPRIM; j++) {
    const o = j * 16;
    if (prims[o] < 0.5) continue;
    const r = Math.min(prims[o + 7], prims[o + 8]); own[o + 7] = r; own[o + 8] = r;
    const A = [prims[o + 1], prims[o + 2], prims[o + 3]], B = [prims[o + 4], prims[o + 5], prims[o + 6]];
    if (dBody(A) < 0 && dBody(B) > 0) {
      let lo = 0, hi = 1;
      for (let it = 0; it < 22; it++) { const m = 0.5 * (lo + hi); if (dBody(add(A, mul(sub(B, A), m))) < 0) lo = m; else hi = m; }
      const S = add(A, mul(sub(B, A), hi)); own[o + 1] = S[0]; own[o + 2] = S[1]; own[o + 3] = S[2];
    }
  }
  return Rc;
}

// ---- the static mesh: built ONCE. Per vertex: (x, y, z, piece). Sphere pieces: x,y,z = unit direction.
// Tube pieces: x = u along the arm (0..1), y,z = cos/sin of the ring angle.
export function buildMesh(bodyLevel = 4, tubeM = 16, tubeK = 40) {
  const icoCache = {};
  const ico = (level) => {
    if (icoCache[level]) return icoCache[level];
    const t = (1 + Math.sqrt(5)) / 2;
    let V = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(norm);
    let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
      [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
    for (let l = 0; l < level; l++) {
      const cache = new Map(), NF = [];
      const mid = (a, b) => { const key = a < b ? a * 1e6 + b : b * 1e6 + a; if (!cache.has(key)) { V.push(norm(add(V[a], V[b]))); cache.set(key, V.length - 1); } return cache.get(key); };
      for (const [a, b, c] of F) { const ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); NF.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]); }
      F = NF;
    }
    return (icoCache[level] = { V, F });
  };
  const verts = [], idx = [];
  const pushIco = (level, piece) => {
    const { V, F } = ico(level), base = verts.length / 4;
    for (const v of V) verts.push(v[0], v[1], v[2], piece);
    for (const f of F) idx.push(base + f[0], base + f[1], base + f[2]);
  };
  const pushTube = (piece) => {
    const base = verts.length / 4;
    for (let k = 0; k < tubeK; k++) for (let j = 0; j < tubeM; j++) {
      const th = 2 * Math.PI * j / tubeM; verts.push(k / (tubeK - 1), Math.cos(th), Math.sin(th), piece);
    }
    for (let k = 0; k < tubeK - 1; k++) for (let j = 0; j < tubeM; j++) {
      const a0 = base + k * tubeM + j, a1 = base + k * tubeM + (j + 1) % tubeM, b0 = a0 + tubeM, b1 = a1 + tubeM;
      idx.push(a0, b0, a1, a1, b0, b1);
    }
  };
  for (let j = 0; j < NB; j++) pushIco(bodyLevel, j);
  for (let i = 0; i < NA; i++) { pushTube(NB + 2 * i); pushIco(TIP_LEVEL[i], NB + 2 * i + 1); }
  return { verts: new Float32Array(verts), idx: new Uint32Array(idx) };
}
