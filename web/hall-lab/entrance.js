// entrance.js — the entrance outside ("the switch"): a white pill of layered stone that floats in the dark in front of
// the black building. The door (a frosted, glowing disc) sits at its left end, set back in a rounded throat; it slides
// to the right behind the face, like the knob of a switch. The title is on the right. The rim is the family's layers:
// a white face with a rounded edge, a fine joint on the side, the warm side below, the pale-blue back set in.
// Below, a dark ground with the pool of light that comes out of the door.
// Vertex: pos3, nrm3, ao, piece, f8, f9, f10, f11 (12 floats, like the room). Pieces: 30 face, 31 side below the joint,
// 32 back (set in), 33 the door's lip and throat, 34 the ground.
const TAU = Math.PI * 2;

export function entranceFrame(P) {
  const DR = P.doorR, Rp = DR + P.entFrame, L = P.entLen;
  const zF = P.roomR + 0.6 + P.entRecess;          // the face plane (the leaf is at roomR + 0.6, entRecess behind it)
  return { DR, Rp, L, zF, cy: P.doorY };
}

export function buildEntrance(P) {
  const { DR, Rp, L, zF, cy } = entranceFrame(P);
  const verts = [], idx = [];
  const e = 0.045, jz = 0.12, jz2 = 0.21, ins = 0.035, depth = P.entDepth, lipR = 0.05;
  // ---- the path: a stadium (left center = the door's center), sampled by arc length, counterclockwise from +x
  const path = [];
  const segs = [
    { k: 'arc', c: [L, cy], a0: -Math.PI / 2, a1: Math.PI / 2 },
    { k: 'line', p0: [L, cy + Rp], p1: [0, cy + Rp], n: [0, 1] },
    { k: 'arc', c: [0, cy], a0: Math.PI / 2, a1: Math.PI * 1.5 },
    { k: 'line', p0: [0, cy - Rp], p1: [L, cy - Rp], n: [0, -1] },
  ];
  const step = 0.035;
  for (const s of segs) {
    if (s.k === 'arc') {
      const n = Math.ceil(Math.PI * Rp / step);
      for (let i = 0; i < n; i++) { const a = s.a0 + (s.a1 - s.a0) * i / n; path.push([s.c[0] + Rp * Math.cos(a), s.c[1] + Rp * Math.sin(a), Math.cos(a), Math.sin(a)]); }
    } else {
      const n = Math.max(1, Math.ceil(L / 0.25));
      for (let i = 0; i < n; i++) { const t = i / n; path.push([s.p0[0] + (s.p1[0] - s.p0[0]) * t, s.p0[1] + (s.p1[1] - s.p0[1]) * t, s.n[0], s.n[1]]); }
    }
  }
  const NP = path.length;
  // ---- the rim: the profile swept along the path (d outward, z) with exact normals
  const prof = [];
  for (let k = 0; k <= 6; k++) { const a = Math.PI / 2 * k / 6; prof.push([-e + e * Math.sin(a), zF - e + e * Math.cos(a), Math.sin(a), Math.cos(a), 30]); }
  prof.push([0, zF - jz, 1, 0, 30]);
  const rows = [prof, [[0, zF - jz, 1, 0, 31], [0, zF - jz2, 1, 0, 31]], [[0, zF - jz2, 0, -1, 32], [-ins, zF - jz2, 0, -1, 32]], [[-ins, zF - jz2, 1, 0, 32], [-ins, zF - depth, 1, 0, 32]]];
  for (const pr of rows) {
    const v0 = verts.length / 12;
    for (const [d, z, nd, nz, piece] of pr) {
      for (let j = 0; j <= NP; j++) {
        const [x, y, nx, ny] = path[j % NP];
        verts.push(x + nx * d, y + ny * d, z, nx * nd, ny * nd, nz, 1, piece, 0, 0, 0, 0);
      }
    }
    for (let i = 0; i < pr.length - 1; i++) for (let j = 0; j < NP; j++) {
      const a = v0 + i * (NP + 1) + j, b = a + 1, c = a + NP + 1, d2 = c + 1;
      idx.push(a, b, c, b, d2, c);
    }
  }
  // ---- the face: from the door's lip out to the rim, as straight rays from the door's center (it is flat)
  const rh = DR + lipR, K = 6;
  const f0 = verts.length / 12;
  for (let k = 0; k <= K; k++) {
    for (let j = 0; j <= NP; j++) {
      const [x, y, nx, ny] = path[j % NP];
      const bx = x - nx * e, by = y - ny * e;
      const th = Math.atan2(by - cy, bx);
      const ix = rh * Math.cos(th), iy = cy + rh * Math.sin(th);
      const t = k / K;
      verts.push(ix + (bx - ix) * t, iy + (by - iy) * t, zF, 0, 0, 1, 1, 30, 0, 0, 0, 0);
    }
  }
  for (let k = 0; k < K; k++) for (let j = 0; j < NP; j++) {
    const a = f0 + k * (NP + 1) + j, b = a + 1, c = a + NP + 1, d2 = c + 1;
    idx.push(a, b, c, b, d2, c);
  }
  // ---- the door's lip (rounded, into the throat) and the throat going back into the building
  const ND = 160, l0 = verts.length / 12;
  const lip = [];
  for (let k = 0; k <= 6; k++) { const a = Math.PI / 2 * k / 6; lip.push([DR + lipR - lipR * Math.sin(a), zF - lipR + lipR * Math.cos(a), -Math.sin(a), Math.cos(a)]); }
  const rT = DR - 0.008;
  lip.push([rT, zF - lipR - 0.002, -1, 0]); lip.push([rT, zF - P.entRecess, -1, 0]); lip.push([rT, zF - P.entRecess - 0.5, -1, 0]);
  for (const [r, z, nr, nz] of lip) for (let j = 0; j <= ND; j++) {
    const a = TAU * j / ND, c = Math.cos(a), s = Math.sin(a);
    verts.push(r * c, cy + r * s, z, nr * c, nr * s, nz, 1, 33, (zF - z) / (P.entRecess + 0.5), 0, 0, 0);
  }
  for (let i = 0; i < lip.length - 1; i++) for (let j = 0; j < ND; j++) {
    const a = l0 + i * (ND + 1) + j, b = a + 1, c = a + ND + 1, d2 = c + 1;
    idx.push(a, c, b, b, c, d2);
  }
  // ---- the ground outside (dark, with the door's pool of light; the building's floor covers it inside)
  const g0 = verts.length / 12, GR = [0.5, 1, 2, 3, 4.5, 6.5, 9, 13, 19, 28, 45], GA = 128;
  const gc = [P.entLen * 0.4, zF + 1.0];
  verts.push(gc[0], -0.003, gc[1], 0, 1, 0, 1, 34, 0, 0, 0, 0);
  for (const r of GR) for (let j = 0; j <= GA; j++) { const a = TAU * j / GA; verts.push(gc[0] + r * Math.cos(a), -0.003, gc[1] + r * Math.sin(a), 0, 1, 0, 1, 34, 0, 0, 0, 0); }
  for (let j = 0; j < GA; j++) idx.push(g0, g0 + 1 + j, g0 + 2 + j);
  for (let i = 0; i < GR.length - 1; i++) for (let j = 0; j < GA; j++) {
    const a = g0 + 1 + i * (GA + 1) + j, b = a + 1, c = a + GA + 1, d2 = c + 1;
    idx.push(a, b, c, b, d2, c);
  }
  return { data: new Float32Array(verts), idx: new Uint32Array(idx), frame: { DR, Rp, L, zF, cy, jz } };
}

// the title as a texture with its mip chain (each level drawn at its own size: crisp at any distance)
export function titleLevels(P, W = 2048, H = 512) {
  const levels = [];
  for (let w = W, h = H; w >= 4 && h >= 1; w >>= 1, h >>= 1) {
    const cv = new OffscreenCanvas(w, h), g = cv.getContext('2d');
    g.clearRect(0, 0, w, h);
    const fpx = h * 0.30;
    g.font = `${fpx}px Microgramma, "Eurostile", "Segoe UI", sans-serif`;
    try { g.letterSpacing = `${(P.titleTrack * fpx).toFixed(2)}px`; } catch (e) { }
    g.fillStyle = '#fff'; g.textBaseline = 'alphabetic';
    g.fillText('SOUL CHARGER', 0, h * 0.40);
    g.fillText('CENTER', 0, h * 0.86);
    levels.push(cv);
  }
  return levels;
}
