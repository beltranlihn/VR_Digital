// body.js — Portal Lab geometry (meters). Frame: x right, y up, z toward the person; the portal's axis is z, its
// front face at z = 0. Everything is a LATHE around the axis (clean rows × columns, exact normals):
//   cara     the white front band: inner lip → face (a hair domed) → soft outer edge → side down to the joint
//   canto    below the joint, down to a soft bottom edge and the step (line of shadow)
//   espalda  the pale back, set in, then a soft lens that closes the portal behind
//   garganta the throat: from the inner lip back to the bowl (a concave fillet)
//   cuenco   the concave surface you walk into (smooth, or in concentric terraces), milky and luminous
// The frame is cut in N pieces (radial joints): every vertex carries its angular distance to the nearest cut.

const TAU = Math.PI * 2;

function arc(cr, cz, rad, a0, a1, n, inward = false) {
  // points of a circle arc (r, z, nr, nz) from angle a0 to a1 (n steps, both ends); normal = outward of the circle
  const out = [];
  for (let k = 0; k <= n; k++) {
    const a = a0 + (a1 - a0) * k / n, c = Math.cos(a), s = Math.sin(a);
    out.push([cr + rad * c, cz + rad * s, inward ? -c : c, inward ? -s : s]);
  }
  return out;
}

export function profile(P) {
  const R = P.diam / 2, W = P.width, ra = R - W;
  const eo = Math.min(P.edgeR, W * 0.4), ei = Math.min(P.lipR, W * 0.4);
  const zj = -P.jointZ, T = P.depthFront, Tb = P.depthBack, ins = P.inset, rb = Math.min(0.025, T * 0.3, ins * 0.7);
  const rows = [];   // [r, z, nr, nz, piece, tag]
  const push = (pts, piece, skipFirst = false) => pts.forEach((p, i) => { if (!(skipFirst && i === 0)) rows.push([...p, piece]); });
  // the face: inner lip (rounded) → front face (a hair domed) → outer rounded edge
  // the inner lip: center (ra + ei, -ei), from pointing inward (−r) up to the face (+z)
  const lip = arc(ra + ei, -ei, ei, Math.PI, Math.PI / 2, 6);                    // (ra, -ei) → (ra+ei, 0)
  // the throat (garganta) goes BEFORE the lip (from the bowl's rim up to the lip): built below, prepended
  push(lip, 'cara');
  const nf = 8;
  for (let k = 1; k <= nf; k++) {
    const r = ra + ei + (R - eo - (ra + ei)) * k / nf;
    const t = (r - (ra + ei)) / (R - eo - (ra + ei));
    const z = P.dome * Math.sin(Math.PI * t);
    const dz = P.dome * Math.PI * Math.cos(Math.PI * t) / (R - eo - (ra + ei));
    const l = Math.hypot(dz, 1);
    rows.push([r, z, -dz / l, 1 / l, 'cara']);
  }
  push(arc(R - eo, -eo, eo, Math.PI / 2, 0, 8), 'cara', true);                    // (R-eo, 0) → (R, -eo)
  // the side down to the joint (cara), then the canto
  rows.push([R, (-eo + zj) / 2, 1, 0, 'cara']);
  rows.push([R, zj, 1, 0, 'cara']);
  rows.push([R, zj, 1, 0, 'canto']);                                               // the seam (duplicated)
  rows.push([R, (zj + (-T + rb)) / 2, 1, 0, 'canto']);
  push(arc(R - rb, -T + rb, rb, 0, -Math.PI / 2, 5), 'canto');                    // (R, -T+rb) → (R-rb, -T)
  rows.push([R - ins, -T, 0, -1, 'canto']);                                        // the step's underside
  // the back (espalda): set in by `ins`, down to Tb with a soft edge, then a lens that closes the portal behind
  const re2 = Math.min(0.05, (Tb - T) * 0.4);
  rows.push([R - ins, -T, 1, 0, 'espalda']);
  rows.push([R - ins, (-T + (-Tb + re2)) / 2, 1, 0, 'espalda']);
  push(arc(R - ins - re2, -Tb + re2, re2, 0, -Math.PI / 2, 5), 'espalda', true);  // → (R-ins-re2, -Tb)
  // the lens behind: half ellipse from (R-ins-re2, -Tb) to the axis at the bowl's back + its thickness
  const zBowl = -P.throat - P.bowlDepth;
  const zBack = Math.min(-Tb, zBowl - P.shell);
  const ae = R - ins - re2, be = Math.max(0.0, -Tb - zBack);
  const NL = 14;
  for (let k = 1; k <= NL; k++) {
    const b = Math.PI / 2 * k / NL, r = ae * Math.cos(b), z = -Tb - be * Math.sin(b);
    const n = [be * Math.cos(b), -ae * Math.sin(b)], l = Math.hypot(n[0], n[1]) || 1;
    rows.push([r, z, n[0] / l, n[1] / l, 'espalda']);
  }
  return { rows, ra, R, zBowl };
}

export function bowlProfile(P) {
  // from the lip down the throat (a concave fillet) into the bowl: a smooth dish, flat at its rim and at its center
  // (z = rim − D·(1 − cos(π·(1 − r/r0)))/2), or the same dish in concentric terraces
  const R = P.diam / 2, ra = R - P.width, ei = Math.min(P.lipR, P.width * 0.4);
  const zr = -P.throat, fr = Math.min(P.fillet, P.throat * 0.8, ra * 0.3), D = P.bowlDepth;
  const rows = [];
  if (P.bowlShape === 'hollow') {
    // a HOLLOW you go into: the throat's wall goes on and curves inward to the back (half an ellipsoid: vertical at the
    // rim, closing at the center), deep enough for the person to enter while everything fades to white
    rows.push([ra, -ei, -1, 0, 'garganta']);
    rows.push([ra, (-ei + zr) / 2, -1, 0, 'garganta']);
    rows.push([ra, zr, -1, 0, 'garganta']);
    const NB = 40;
    for (let k = 1; k <= NB; k++) {
      const ph = Math.PI / 2 * k / NB, r = ra * Math.cos(ph), z = zr - D * Math.sin(ph);
      // the inner normal of the ellipsoid (toward its axis and toward the person)
      let nr = -Math.cos(ph) / ra, nz = Math.sin(ph) / D; const l = Math.hypot(nr, nz) || 1;
      rows.push([k === NB ? 0 : r, z, nr / l, nz / l, 'cuenco', r / ra]);
    }
    return { rows, zBowl: zr - D, r0: ra, zr, D };
  }
  rows.push([ra, -ei, -1, 0, 'garganta']);
  rows.push([ra, (-ei + (zr + fr)) / 2, -1, 0, 'garganta']);
  rows.push([ra, zr + fr, -1, 0, 'garganta']);
  for (let k = 1; k <= 6; k++) {                                                // concave fillet: wall (−r) → rim (+z)
    const a = -Math.PI / 2 * k / 6, c = Math.cos(a), sn = Math.sin(a);
    rows.push([ra - fr + fr * c, zr + fr + fr * sn, -c, -sn, 'garganta']);
  }
  const r0 = ra - fr;
  const dish = r => zr - D * (1 - Math.cos(Math.PI * (1 - r / r0))) / 2;
  const K = Math.round(P.terraces);
  const pts = [];
  if (K < 1) {
    const NB = 28;
    for (let k = 1; k <= NB; k++) { const r = r0 * (1 - k / NB); pts.push([r, dish(r), r / r0]); }
  } else {
    const rr = Math.min(0.03, r0 / K * 0.25);
    for (let i = 0; i < K; i++) {
      const rA = r0 * (1 - i / K), rB = r0 * (1 - (i + 1) / K), zA = dish(rA), zB = dish(rB);
      pts.push([rA - 0.002, zA, rA / r0], [0.5 * (rA + rB) + rr * 0.5, zA, 0.5 * (rA + rB) / r0], [rB + rr, zA, (rB + rr) / r0]);
      for (let k = 1; k <= 4; k++) {
        const f = k / 4, sm = f * f * (3 - 2 * f);
        pts.push([rB + rr * (1 - f), zA - (zA - zB) * sm, rB / r0]);
      }
    }
    pts.push([0, dish(0), 0]);
  }
  // bowl normals from the profile itself (rows go inward; the surface faces the person)
  const all = [[rows[rows.length - 1][0], rows[rows.length - 1][1]], ...pts.map(p => [p[0], p[1]])];
  pts.forEach((p, i) => {
    const a = all[i], b = all[Math.min(i + 2, all.length - 1)];
    let tr = b[0] - a[0], tz = b[1] - a[1];
    let n = [tz, -tr]; const l = Math.hypot(n[0], n[1]) || 1;
    if (i === pts.length - 1 && p[0] < 1e-6) n = [0, 1]; else n = [n[0] / l, n[1] / l];
    rows.push([p[0], p[1], n[0], n[1], 'cuenco', p[2]]);
  });
  return { rows, r0, zr, D };
}

const PIECES = ['cara', 'canto', 'espalda', 'garganta', 'cuenco'];

export function buildPortal(P) {
  const { rows: fr, ra, R } = profile(P);
  const { rows: br, r0, zr, D } = bowlProfile(P);
  const NT = Math.round(P.cols);
  const N = Math.max(1, Math.round(P.pieces));
  const cutW = P.cutW * 0.001;                                       // the radial cuts between pieces (m, drawn)
  const verts = [], idx = [];
  // AO approximation (no lights; baked analytically): inside the bowl/throat a point sees the sky through the
  // aperture → visible fraction ~ sin² of the cone half-angle; the frame outside ≈ open
  const aoAt = (r, z, piece) => {
    if (piece !== 'cuenco' && piece !== 'garganta') return 1;
    if (z > -0.005) return 1;
    const d = -z;                                                     // depth behind the aperture plane
    const th = Math.atan2(ra, d + 1e-4);
    const off = Math.min(1, r / ra);
    return Math.max(0.05, Math.min(1, Math.sin(th) ** 2 * (1 - 0.35 * off * off) + 0.08));
  };
  const lathe = (rows, closedBack) => {
    const base = verts.length / 12;
    const nr = rows.length;
    for (let i = 0; i < nr; i++) {
      const [r, z, nr_, nz, piece, rr = 0] = rows[i];
      for (let j = 0; j <= NT; j++) {
        const t = TAU * j / NT, c = Math.cos(t), s = Math.sin(t);
        // angular distance to the nearest cut (m along the circle at radius r) — the frame's pieces
        const seg = (t / TAU) * N, f = seg - Math.floor(seg), dAng = Math.min(f, 1 - f) / N * TAU;
        const jdCut = piece === 'cuenco' ? 9 : dAng * Math.max(r, 0.2) - cutW;
        const ao = aoAt(r, z, piece);
        verts.push(r * c, r * s, z, nr_ * c, nr_ * s, nz, ao, PIECES.indexOf(piece), jdCut, rr, z, Math.floor(seg) % N);
      }
    }
    for (let i = 0; i < nr - 1; i++) for (let j = 0; j < NT; j++) {
      const a = base + i * (NT + 1) + j, b = a + 1, c = a + NT + 1, d = c + 1;
      if (Math.hypot(rows[i][0] - rows[i + 1][0], rows[i][1] - rows[i + 1][1]) < 1e-7) continue;   // seam rows
      idx.push(a, c, b, b, c, d);
    }
  };
  lathe(fr);
  lathe(br);
  return { data: new Float32Array(verts), idx: new Uint32Array(idx), ra, R, r0, zr, D, tris: idx.length / 3 };
}
