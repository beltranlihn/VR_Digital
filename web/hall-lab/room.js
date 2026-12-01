// room.js — Hall Lab geometry (meters). x right, y up, z toward the entrance (the door is at +z, you walk in toward −z).
// The room is a LATHE whose profile depends on the VERSION:
//   A  Plates        a white cylinder + vault, divided in plates by fine joints (meridians, rows, rings)
//   B  Bowl          one seamless surface: the floor curves up into the dome (the white dishes of the refs), a set-in
//                    channel around the base, almost no joints
//   C  Layers        the room built like our objects ("stone in layers"): white bands corbelled inward, each with its
//                    pale-blue underside (the line of shadow), up to the oculus; the floor in shallow terraces
//   D  Rings of light a lower room, a shallow ceiling with concentric luminous rings around the oculus, a slot of light
//                    along the wall
// The profile is built as STRIPS (creases between strips), normals from the tangent (the room is on the left of the
// traversal), and an arc length s along the whole profile: ring joints are given in s, meridians per piece.
// Vertex: pos3, nrm3, ao, piece, s, Nm-free, azimuth, 0 (12 floats).
// Pieces: 0 floor, 1 wall, 2 vault, 3 oculus rim, 4 door reveal, 5 door leaf (glass), 6 sky, 7 beam, 8 set-in (pale),
// 9 light (emissive).
const TAU = Math.PI * 2;

export const VERSIONS = [['A', 'Plates'], ['B', 'Bowl'], ['C', 'Layers'], ['D', 'Rings of light']];

const V3sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], V3len = a => Math.hypot(a[0], a[1], a[2]);
const V3norm = a => { const l = V3len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const V3cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
function Prof() {
  const strips = [], rings = [], glows = [], ringR = [], ringSkip = [];
  let cur = null, s = 0, last = null;
  return {
    strips, rings, glows, ringR, ringSkip,
    strip() { cur = []; strips.push(cur); },
    pt(r, y, piece, ao = 1) {
      if (last) { const d = Math.hypot(r - last[0], y - last[1]); if (d < 1e-6 && cur.length) return; s += d; }
      last = [r, y]; cur.push([r, y, piece, ao, s]);
    },
    // a ring joint here; skipNext: the band that starts here has no plates (a bench, the oculus' lip)
    ring(skipNext = false) { rings.push(s); ringR.push(last ? last[0] : 0); ringSkip.push(skipNext); }, glow() { glows.push(s); },
    get s() { return s; },
  };
}
// sample f(t) (t 0..1) with n steps plus exact ring parameters; skipFirst: the first point is the previous one
function curve(pr, f, n, piece, { rings = [], glows = [], ao = null, skipFirst = true } = {}) {
  const ts = [];
  for (let k = 0; k <= n; k++) ts.push(k / n);
  for (const t of rings) ts.push(t);
  ts.sort((a, b) => a - b);
  let prev = -1;
  for (const t of ts) {
    if (t - prev < 1e-6) { if (rings.includes(t)) pr.ring(); continue; }
    prev = t;
    if (t === 0 && skipFirst) { if (rings.includes(t)) pr.ring(); continue; }
    const [r, y] = f(t);
    pr.pt(r, y, typeof piece === 'function' ? piece(t) : piece, ao ? ao(t) : 1);
    if (rings.includes(t)) pr.ring();
    if (glows.includes(t)) pr.glow();
  }
}
const lineTo = (a, b) => t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];

// ---------------------------------------------------------------- shared parts
// the floor from the center out to rEnd at height y0, with an optional set-in channel and plate rings
function floor(pr, P, rEnd, y0 = 0, ringR = []) {
  pr.strip();
  const segs = [];
  let r0 = 0;
  const ch = P.channelR > 0 && P.channelR + P.channelW / 2 < rEnd - 0.2;
  const a = P.channelR - P.channelW / 2, b = P.channelR + P.channelW / 2, D = P.channelD;
  const flat = (from, to) => {
    const n = Math.max(2, Math.ceil((to - from) / 0.35));
    const rr = ringR.filter(x => x > from + 1e-3 && x < to - 1e-3).map(x => (x - from) / (to - from));
    curve(pr, lineTo([from, y0], [to, y0]), n, 0, { rings: rr, skipFirst: from > 0, ao: t => 1 - 0.22 * Math.pow((from + (to - from) * t) / P.roomR, 6) });
  };
  if (ch) {
    flat(0, a);
    pr.strip(); pr.pt(a, y0, 8, 1); pr.pt(a, y0 - D, 8, 0.7);
    pr.strip(); pr.pt(a, y0 - D, 8, 0.7); pr.pt((a + b) / 2, y0 - D, 8, 0.78); pr.pt(b, y0 - D, 8, 0.7);
    pr.strip(); pr.pt(b, y0 - D, 8, 0.7); pr.pt(b, y0, 8, 1);
    pr.strip(); pr.pt(b, y0, 0, 1);
    flat(b, rEnd);
  } else flat(0, rEnd);
  return segs;
}
// floor → wall cove (quarter circle), continuing the current strip
function cove(pr, R, cf, y0, n = 8) {
  for (let k = 1; k <= n; k++) {
    const a = -Math.PI / 2 + Math.PI / 2 * k / n;
    pr.pt(R - cf + cf * Math.cos(a), y0 + cf + cf * Math.sin(a), k < n / 2 ? 0 : 1, 0.7 + 0.3 * Math.pow(Math.abs(k - n / 2) / (n / 2), 1.5));
  }
}
// the oculus: a convex lip turning up, then the rim wall (the profile arrives horizontally at (Ro, apex) going inward)
function oculus(pr, P, Ro, apex) {
  const lr = 0.18;
  for (let k = 1; k <= 6; k++) { const a = -Math.PI / 2 - Math.PI / 2 * k / 6; pr.pt(Ro + lr * Math.cos(a), apex + lr + lr * Math.sin(a), 3, 1); }
  pr.pt(Ro - lr, apex + lr + (P.rimH - lr) * 0.5, 3, 1);
  pr.pt(Ro - lr, apex + P.rimH, 3, 1);
  return { top: apex + P.rimH, rIn: Ro - lr };
}

// ---------------------------------------------------------------- the four versions
function profA(pr, P) {
  const R = P.roomR, cf = P.cove, wt = P.wallTop, lean = P.lean, apex = P.apex, Ro = P.oculusR;
  const nF = Math.round(P.floorRings), r1 = P.floorStart, r2 = R - cf - 0.6;
  const fr = []; for (let j = 0; j < nF; j++) fr.push(r1 + (r2 - r1) * j / Math.max(nF - 1, 1));
  floor(pr, P, R - cf, 0, fr);
  cove(pr, R, cf, 0);
  const nW = Math.round(P.wallRows), rowT = []; for (let j = 1; j < nW; j++) rowT.push(j / nW);
  curve(pr, t => { const y = cf + (wt - cf) * t; return [R - lean * t, y]; }, 12, 1, { rings: [...rowT, 1] });
  const Rw = R - lean, nV = Math.round(P.vaultRings), vt = []; for (let j = 1; j <= nV; j++) vt.push(j / (nV + 1));
  curve(pr, t => { const a = Math.PI / 2 * t; return [Ro + (Rw - Ro) * Math.cos(a), wt + (apex - wt) * Math.sin(a)]; }, 26, 2, { rings: vt });
  return oculus(pr, P, Ro, apex);
}
function profB(pr, P) {
  const R = P.roomR, cf = P.cove, apex = P.apex, Ro = P.oculusR;
  // a skyspace: a bench runs all around (white, a set-in shadow line at its foot), the floor curves up from its seat
  // into one seamless dome (no wall, no vault: one bowl turned over). Plates like the first Hall: a disc in the center,
  // rings of plates on the floor (5 around the center, one per stage) and up the dome.
  const hB = P.benchH, dB = P.benchD;
  const rB = hB > 0.05 ? R - cf - dB : R - cf;
  const nF = Math.max(0, Math.round(P.floorRings)), r1 = P.floorStart;
  const fr = [];
  if (nF > 0) for (let j = 0; j < nF; j++) fr.push(r1 + (rB - 0.3 - r1) * j / nF);
  floor(pr, P, rB, 0, fr);
  if (hB > 0.05) {
    pr.ring(true);                                       // the floor's plates end at the bench's foot
    pr.strip(); pr.pt(rB, 0, 8, 0.8); pr.pt(rB + 0.07, 0, 8, 0.6);
    pr.strip(); pr.pt(rB + 0.07, 0, 8, 0.62); pr.pt(rB + 0.07, 0.08, 8, 0.75);
    pr.strip(); pr.pt(rB + 0.07, 0.08, 8, 0.7); pr.pt(rB, 0.08, 8, 0.85);
    // the step's edge: a bevel (a quarter round, one smooth strip from the face into the seat), and a fine line on the
    // seat a little in from it, so it reads as a canto (like the objects')
    const bv = Math.max(0, Math.min(P.benchBevel || 0, hB * 0.4, P.benchD * 0.4));
    pr.strip(); pr.pt(rB, 0.08, 1, 0.9); pr.pt(rB, hB * 0.5, 1, 0.97);
    let sFront = 0, sMid = 0;
    if (bv > 0.002) {
      pr.pt(rB, hB - bv, 1, 1); sFront = pr.s;
      for (let k = 1; k <= 6; k++) { const a = Math.PI / 2 * k / 6; pr.pt(rB + bv - bv * Math.cos(a), hB - bv + bv * Math.sin(a), k < 6 ? 1 : 0, 1); if (k === 3) sMid = pr.s; }
    } else {
      pr.pt(rB, hB, 1, 1); sFront = sMid = pr.s;
      pr.strip(); pr.pt(rB, hB, 0, 1);
    }
    // the canto's line: where the seat starts (top), on the round (mid) or where the face starts (front)
    pr.benchLineS = !P.benchLineOn ? -1 : P.benchLinePos === 'mid' ? sMid : P.benchLinePos === 'front' ? sFront : pr.s;
    curve(pr, lineTo([rB + bv, hB], [R - cf, hB]), 3, 0);
    pr.ring();                                           // the dome's plates start where the seat meets the cove
  }
  const y0 = hB > 0.05 ? hB : 0;
  cove(pr, R, cf, y0, 12);
  // rings evenly spaced along the dome (arc length)
  const ys = y0 + cf, wt = P.wallTop;
  const E = t => { const a = Math.PI / 2 * t; return [Ro + (R - Ro) * Math.cos(a), ys + (apex - ys) * Math.sin(a)]; };
  const nV = Math.round(P.vaultRings), M = 400, acc = [0];
  for (let i = 1; i <= M; i++) { const a = E((i - 1) / M), b2 = E(i / M); acc.push(acc[i - 1] + Math.hypot(b2[0] - a[0], b2[1] - a[1])); }
  const vt = [];
  for (let j = 1; j <= nV; j++) { const L = acc[M] * j / (nV + 1); let i = 1; while (acc[i] < L) i++; vt.push((i - 1 + (L - acc[i - 1]) / (acc[i] - acc[i - 1])) / M); }
  curve(pr, E, 40, t => (E(t)[1] < wt ? 1 : 2), { rings: vt });
  pr.ring(true);                                         // the oculus' lip has no plates
  return oculus(pr, P, Ro, apex);
}
// a set-in reveal going up a vertical face at radius r (the objects' line of shadow): bottom, back, top (which may step in)
function groove(pr, r, y, g, gd, stepIn = 0, after = 1) {
  pr.strip(); pr.pt(r, y, 8, 0.85); pr.pt(r + gd, y, 8, 0.7);
  pr.strip(); pr.pt(r + gd, y, 8, 0.72); pr.pt(r + gd, y + g, 8, 0.8);
  pr.strip(); pr.pt(r + gd, y + g, 8, 0.7); pr.pt(r - stepIn, y + g, 8, 0.85);
  pr.strip(); pr.pt(r - stepIn, y + g, after, 0.9);
  return r - stepIn;
}
function profC(pr, P) {
  const R = P.roomR, apex = P.apex, Ro = P.oculusR;
  const g = 0.07, gd = 0.05;
  // the floor: shallow terraces going up toward the wall (white treads, pale-blue risers)
  const nS = Math.round(P.floorSteps), h = P.floorStepH, rc = P.floorStart;
  const cfC = 0.12;
  const rOut = R - cfC, sw = nS > 0 ? Math.min(1.1, (rOut - rc - 1.5) / nS) : 0;
  let y = 0;
  floor(pr, { ...P, channelR: 0 }, rc, 0, []);
  for (let k = 0; k < nS; k++) {
    const r = rc + k * sw;
    pr.strip(); pr.pt(r, y, 8, 0.78); pr.pt(r, y + h, 8, 1); y += h;
    pr.strip(); pr.pt(r, y, 0, 1);
    curve(pr, lineTo([r, y], [k === nS - 1 ? rOut : r + sw, y]), 4, 0, { ao: t => (k === nS - 1 ? 1 - 0.2 * t * t : 1) });
  }
  cove(pr, R, cfC, y, 6);
  // the bands: white faces, a set-in reveal between them, each band a little further in
  const nb = Math.max(1, Math.round(P.bands)), st = P.bandStep, top = P.wallTop;
  const hb = (top - y - cfC - (nb - 1) * g) / nb;
  let yb = y + cfC, rb = R;
  for (let k = 0; k < nb; k++) {
    curve(pr, lineTo([rb, yb], [rb, yb + hb]), 4, 1, { ao: t => 0.92 + 0.08 * t });
    yb += hb;
    if (k < nb - 1) { rb = groove(pr, rb, yb, g, gd, st, 1); yb += g; }
  }
  // the ceiling: terraces toward the oculus on the curve of a vault (white soffits facing down, white risers with a
  // reveal at their foot)
  const nT = Math.max(1, Math.round(P.terraces));
  const rs = rb, ys = yb;
  pr.strip(); pr.pt(rb, yb, 2, 0.9);
  for (let k = 1; k <= nT; k++) {
    const t = k / nT, a = Math.PI / 2 * t;
    const rN = Ro + (rs - Ro) * Math.cos(a), yN = ys + (apex - ys) * Math.sin(a);
    pr.pt((rb + rN) / 2, yb, 2, 0.95); pr.pt(rN, yb, 2, 0.88);
    if (k === nT) break;
    pr.strip(); pr.pt(rN, yb, 1, 0.85); pr.pt(rN, yb + 0.03, 1, 0.88);
    groove(pr, rN, yb + 0.03, g, gd, 0, 1);
    curve(pr, lineTo([rN, yb + 0.03 + g], [rN, yN]), 3, 1);
    pr.strip(); pr.pt(rN, yN, 2, 0.9);
    rb = rN; yb = yN;
  }
  return oculus(pr, P, Ro, yb);
}
function profD(pr, P) {
  const R = P.roomR, cf = P.cove, wt = P.wallTop, apex = P.apex, Ro = P.oculusR;
  floor(pr, P, R - cf, 0, P.floorRings > 0 ? [P.floorStart] : []);
  cove(pr, R, cf, 0);
  // the wall, with a slot of light (a groove whose back glows)
  const sy = P.slotY, sh = 0.14, sd = 0.16;
  if (sy > cf + 0.2 && sy < wt - 0.3) {
    curve(pr, lineTo([R, cf], [R, sy]), 6, 1);
    pr.strip(); pr.pt(R, sy, 1, 0.8); pr.pt(R + sd, sy, 1, 0.7);
    pr.strip(); pr.pt(R + sd, sy, 9, 1); pr.pt(R + sd, sy + sh / 2, 9, 1); pr.glow(); pr.pt(R + sd, sy + sh, 9, 1);
    pr.strip(); pr.pt(R + sd, sy + sh, 1, 0.7); pr.pt(R, sy + sh, 1, 0.8);
    pr.strip(); pr.pt(R, sy + sh, 1, 0.9);
    curve(pr, lineTo([R, sy + sh], [R, wt]), 6, 1, { rings: [1] });
  } else curve(pr, lineTo([R, cf], [R, wt]), 12, 1, { rings: [1] });
  // a shallow ceiling with luminous rings (grooves going up into it, their ceilings glow)
  const nL = Math.round(P.lightRings), gw = 0.22, gd = 0.18;
  const V = t => { const a = Math.PI / 2 * t; return [Ro + (R - Ro) * Math.cos(a), wt + (apex - wt) * Math.sin(a)]; };
  const marks = []; for (let j = 1; j <= nL; j++) marks.push(0.25 + 0.6 * j / (nL + 1));
  let t0 = 0;
  for (const tm of marks) {
    // vault up to the groove's outer edge
    const A = V(tm);
    curve(pr, u => V(t0 + (tm - t0) * u), 10, 2);
    // the groove: up, across (glowing), down
    const Bx = A[0] - gw;
    // the vault's height where it reaches Bx (search)
    let tb = tm; for (let i = 0; i < 40; i++) { if (V(tb)[0] <= Bx) break; tb += 0.004; }
    const B = V(tb);
    const yTop = Math.max(A[1], B[1]) + gd;
    pr.strip(); pr.pt(A[0], A[1], 2, 0.85); pr.pt(A[0], yTop, 2, 0.8);
    pr.strip(); pr.pt(A[0], yTop, 9, 1); pr.pt((A[0] + B[0]) / 2, yTop, 9, 1); pr.glow(); pr.pt(B[0], yTop, 9, 1);
    pr.strip(); pr.pt(B[0], yTop, 2, 0.8); pr.pt(B[0], B[1], 2, 0.85);
    pr.strip(); pr.pt(B[0], B[1], 2, 0.95);
    t0 = tb;
  }
  curve(pr, u => V(t0 + (1 - t0) * u), 12, 2);
  return oculus(pr, P, Ro, apex);
}
const PROFILES = { A: profA, B: profB, C: profC, D: profD };

// ---------------------------------------------------------------- build
// the outermost radius of the shell at height y (not the oculus' rim, not a light line); -1 if nothing is there
function shellR(strips, y) {
  let best = -1;
  for (const st of strips) for (let i = 0; i < st.length - 1; i++) {
    const p = st[i], q = st[i + 1];
    if (p[2] === 3 || q[2] === 3 || p[2] === 9 || q[2] === 9) continue;
    const lo = Math.min(p[1], q[1]), hi = Math.max(p[1], q[1]);
    if (hi - lo < 1e-4 || y < lo - 1e-6 || y > hi + 1e-6) continue;
    const r = p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]);
    if (r > best) best = r;
  }
  return best;
}
// the vault never comes down onto the door: the lowest apex for which the shell, a little above the door's top, is
// still a wall (within 0.75 m of R). Below it the door would bore a long trench into the ceiling.
function fitApex(P) {
  const prof = PROFILES[P.ver] || profA;
  const yTop = P.doorY + P.doorR + 0.1, need = P.roomR - 0.75;
  const ok = a => { const pr = Prof(); prof(pr, { ...P, apex: a }); return shellR(pr.strips, yTop) >= need; };
  if (ok(P.apex) || !ok(14)) return P.apex;
  let lo = P.apex, hi = 14;
  for (let k = 0; k < 24; k++) { const m = 0.5 * (lo + hi); if (ok(m)) hi = m; else lo = m; }
  return Math.ceil(hi * 100) / 100;
}
// smootherstep (the door frame sinks into the sill with it)
const ss5 = t => { t = Math.min(1, Math.max(0, t)); return t * t * t * (t * (6 * t - 15) + 10); };
export function buildRoom(P0) {
  const apexFit = fitApex(P0);
  const P = apexFit > P0.apex + 1e-3 ? { ...P0, apex: apexFit } : P0;
  const pr = Prof();
  const oc = (PROFILES[P.ver] || profA)(pr, P);
  const NT = Math.round(P.cols);
  const verts = [], idx = [];
  // normals from the tangent within each strip (the room is on the left of the traversal)
  for (const st of pr.strips) {
    if (st.length < 2) continue;
    const v0 = verts.length / 12;
    for (let i = 0; i < st.length; i++) {
      const a = st[Math.max(0, i - 1)], b = st[Math.min(st.length - 1, i + 1)];
      let dr = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(dr, dy) || 1; dr /= l; dy /= l;
      const nr = -dy, ny = dr;
      const [r, y, piece, ao, s] = st[i];
      for (let j = 0; j <= NT; j++) {
        const t = TAU * j / NT, c = Math.cos(t), sn = Math.sin(t);
        verts.push(r * sn, y, r * c, nr * sn, ny, nr * c, ao, piece, s, r, t, 0);
      }
    }
    for (let i = 0; i < st.length - 1; i++) for (let j = 0; j < NT; j++) {
      const a = v0 + i * (NT + 1) + j, b = a + 1, c = a + NT + 1, d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
  }
  // the outermost radius of the wall at height y (for the door's reveal)
  const radiusAt = y => {
    let best = -1;
    for (const st of pr.strips) for (let i = 0; i < st.length - 1; i++) {
      const p = st[i], q = st[i + 1];
      if (p[2] === 3 || q[2] === 3 || p[2] === 9 || q[2] === 9) continue;   // (the cove's lower half is piece 0 too: it counts)
      const lo = Math.min(p[1], q[1]), hi = Math.max(p[1], q[1]);
      if (hi - lo < 1e-4 || y < lo - 1e-6 || y > hi + 1e-6) continue;
      const r = p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]);
      if (r > best && r > P.roomR * 0.6) best = r;
    }
    return best > 0 ? best : P.roomR;
  };
  // the door: its reveal (a ring through the wall's thickness) and its frosted leaf
  const DR = P.doorR, DY = P.doorY, Tw = 0.35, ND = 128;
  const vb0 = verts.length / 12;
  let rMax = 0;
  for (let j = 0; j <= ND; j++) {
    const a = TAU * j / ND, sx = DR * Math.cos(a), v = DR * Math.sin(a), y = DY + v;
    const rr = radiusAt(y); rMax = Math.max(rMax, rr);
    const th = sx / rr;
    for (const rad of [rr + 0.004, P.roomR + Tw]) {             // it starts just behind the wall: its edge never shows
      const nx = -Math.cos(a) * Math.cos(th), nz = Math.cos(a) * Math.sin(th);
      verts.push(rad * Math.sin(th), y, rad * Math.cos(th), nx, -Math.sin(a), nz, 0.8, 4, 0, 0, 0, 0);
    }
  }
  for (let j = 0; j < ND; j++) { const a = vb0 + j * 2, b = a + 1, c = a + 2, d = a + 3; idx.push(a, b, c, c, b, d); }
  // the door's frame: a thin ring proud of the wall with the objects' rounded edges, a pale shadow line where it meets
  // the wall, its inner face lining the reveal (the cut never shows). It follows the shell (cove and dome); at the
  // bottom it sinks into the sill. s = -10: no room joints on it.
  if (P.frameW > 0.005) {
    const shellAt = y => {                         // the outermost shell at height y: radius and its inward normal
      let best = null;
      for (const st of pr.strips) for (let i = 0; i < st.length - 1; i++) {
        const p = st[i], q = st[i + 1];
        if (p[2] === 3 || q[2] === 3 || p[2] === 9 || q[2] === 9) continue;
        const lo = Math.min(p[1], q[1]), hi = Math.max(p[1], q[1]);
        if (hi - lo < 1e-4 || y < lo - 1e-6 || y > hi + 1e-6) continue;
        const r = p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]);
        if (!best || r > best.r) { const dr = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dr, dy); best = { r, nr: -dy / l, ny: dr / l }; }
      }
      return best || { r: P.roomR, nr: -1, ny: 0 };
    };
    const at = (sArc, y, h) => {                   // a point on the shell (arc length around, height) lifted by h
      const sh = shellAt(y), th = sArc / sh.r, sn = Math.sin(th), cs = Math.cos(th);
      const n = [sh.nr * sn, sh.ny, sh.nr * cs];
      return { p: [sh.r * sn + n[0] * h, y + n[1] * h, sh.r * cs + n[2] * h], n };
    };
    const FW = P.frameW, FH = P.frameH, r1 = Math.min(0.012, FH * 0.45), r2 = Math.min(0.014, FH * 0.45, FW * 0.3), gD = 0.012;
    // the profile: (u out from the door's edge along the wall, h off the wall, its normal in (u, h)), in strips
    const face = [[-0.003, -0.04, -1, 0], [-0.003, FH - r1, -1, 0]];
    for (let k = 1; k <= 5; k++) { const a = Math.PI / 2 * k / 5; face.push([-0.003 + r1 * (1 - Math.cos(a)), FH - r1 + r1 * Math.sin(a), -Math.cos(a), Math.sin(a)]); }
    face.push([FW - r2, FH, 0, 1]);
    for (let k = 1; k <= 5; k++) { const a = Math.PI / 2 * k / 5; face.push([FW - r2 + r2 * Math.sin(a), FH - r2 + r2 * Math.cos(a), Math.sin(a), Math.cos(a)]); }
    face.push([FW, 0.004, 1, 0]);
    const strips2 = [[face, 1], [[[FW, 0.004, 0, -1], [FW - gD, 0.004, 0, -1]], 8], [[[FW - gD, 0.004, 1, 0], [FW - gD, -0.02, 1, 0]], 8]];
    const NF = 220;
    for (const [pf, piece] of strips2) {
      const v0 = verts.length / 12;
      for (let j = 0; j <= NF; j++) {
        // the opening's edge on the shell, and the way out from it ALONG the shell (so the frame keeps its width in 3D,
        // also where the shell lies almost flat, at the foot of the cove: it lands on the bench's step all around)
        const a = TAU * j / NF, ca = Math.cos(a), sa = Math.sin(a), da = 1e-3;
        const edge = q => at(P.doorR * Math.cos(q), P.doorY + P.doorR * Math.sin(q), 0);
        const E = edge(a), T = V3sub(edge(a + da).p, edge(a - da).p);
        let dOut = V3norm(V3cross(T, E.n));
        const inward = at(0.9 * P.doorR * ca, P.doorY + 0.9 * P.doorR * sa, 0).p;
        if ((E.p[0] - inward[0]) * dOut[0] + (E.p[1] - inward[1]) * dOut[1] + (E.p[2] - inward[2]) * dOut[2] < 0) dOut = [-dOut[0], -dOut[1], -dOut[2]];
        for (const [u, h, nu, nh] of pf) {
          const p = [E.p[0] + dOut[0] * u + E.n[0] * h, E.p[1] + dOut[1] * u + E.n[1] * h, E.p[2] + dOut[2] * u + E.n[2] * h];
          const nn = V3norm([nu * dOut[0] + nh * E.n[0], nu * dOut[1] + nh * E.n[1], nu * dOut[2] + nh * E.n[2]]);
          verts.push(p[0], p[1], p[2], nn[0], nn[1], nn[2], piece === 8 ? 0.75 : 1, piece, -10, Math.hypot(p[0], p[2]), a, 0);
        }
      }
      const m = pf.length;
      for (let j = 0; j < NF; j++) for (let k = 0; k < m - 1; k++) {
        const a = v0 + j * m + k, b = a + 1, c2 = a + m, d = c2 + 1; idx.push(a, c2, b, b, c2, d);
      }
    }
  }
  const lf0 = verts.length / 12;
  const zLeaf = P.roomR + Tw + 0.25;
  verts.push(0, DY, zLeaf, 0, 0, -1, 1, 5, 0, 0, 0, 0);
  for (let j = 0; j <= ND; j++) { const a = TAU * j / ND; verts.push((DR + 0.06) * Math.cos(a), DY + (DR + 0.06) * Math.sin(a), zLeaf, 0, 0, -1, 1, 5, 1, 0, 0, 0); }
  const glassIdx = [];
  for (let j = 0; j < ND; j++) glassIdx.push(lf0, lf0 + 1 + j, lf0 + 2 + j);
  // the sky (a disc above the rim)
  const sk0 = verts.length / 12;
  verts.push(0, oc.top, 0, 0, -1, 0, 1, 6, 0, 0, 0, 0);
  for (let j = 0; j <= ND; j++) { const a = TAU * j / ND; verts.push(oc.rIn * Math.cos(a), oc.top, oc.rIn * Math.sin(a), 0, -1, 0, 1, 6, 1, 0, 0, 0); }
  for (let j = 0; j < ND; j++) idx.push(sk0, sk0 + 1 + j, sk0 + 2 + j);
  // the beam is a volume: its mesh only holds it (a cylinder + a disc on the floor); the shader integrates a soft
  // density along the view ray (float 9 = the cylinder's radius)
  const bm0 = verts.length / 12, beamIdx = [], NBm = 4, Rc = Math.min(oc.rIn * 0.96 * (1 + P.beamSpread), oc.rIn * 0.985);   // inside the rim: never seen from outside
  for (let i = 0; i <= NBm; i++) {
    const f = i / NBm, y = oc.top * (1 - f);
    for (let j = 0; j <= ND; j++) { const a = TAU * j / ND; verts.push(Rc * Math.cos(a), y, Rc * Math.sin(a), Math.cos(a), 0, Math.sin(a), 1, 7, f, Rc, 0, 0); }
  }
  for (let i = 0; i < NBm; i++) for (let j = 0; j < ND; j++) {
    const a = bm0 + i * (ND + 1) + j, b = a + 1, c = a + ND + 1, d = c + 1; beamIdx.push(a, c, b, b, c, d);
  }
  const bd0 = verts.length / 12;
  verts.push(0, 0.003, 0, 0, -1, 0, 1, 7, 1, Rc, 0, 0);
  for (let j = 0; j <= ND; j++) { const a = TAU * j / ND; verts.push(Rc * Math.cos(a), 0.003, Rc * Math.sin(a), 0, -1, 0, 1, 7, 1, Rc, 0, 0); }
  for (let j = 0; j < ND; j++) beamIdx.push(bd0, bd0 + 1 + j, bd0 + 2 + j);
  const bt0 = verts.length / 12, yT = oc.top - 0.004;
  verts.push(0, yT, 0, 0, 1, 0, 1, 7, 0, Rc, 0, 0);
  for (let j = 0; j <= ND; j++) { const a = TAU * j / ND; verts.push(Rc * Math.cos(a), yT, Rc * Math.sin(a), 0, 1, 0, 1, 7, 0, Rc, 0, 0); }
  for (let j = 0; j < ND; j++) beamIdx.push(bt0, bt0 + 1 + j, bt0 + 2 + j);
  // plates per band (between two rings): a disc in the center, then M0 · 2^k plates so that each is about plateW wide
  const nR = Math.min(pr.rings.length, 32), ringN = new Float32Array(36), M0 = Math.max(1, Math.round(P.plateM0));
  for (let i = 0; i <= nR; i++) {
    if (i > 0 && pr.ringSkip[i - 1]) { ringN[i] = 0; continue; }
    if (i === 0) { ringN[i] = 1; continue; }
    const rmid = 0.5 * (pr.ringR[i - 1] + (i < nR ? pr.ringR[i] : P.oculusR));
    const k = Math.max(0, Math.floor(Math.log2(TAU * rmid / (M0 * P.plateW))));
    ringN[i] = M0 * Math.pow(2, k);
  }
  return {
    data: new Float32Array(verts), idx: new Uint32Array(idx), glass: new Uint32Array(glassIdx), beam: new Uint32Array(beamIdx),
    tris: idx.length / 3, rings: pr.rings.slice(0, 32), ringN, glows: pr.glows.slice(0, 4), oc: { ...oc, Rc },
    strips: pr.strips, ringR: pr.ringR.slice(0, 32), ringSkip: pr.ringSkip.slice(0, 32),
    apexFit: P !== P0 ? apexFit : null, benchLineS: pr.benchLineS ?? -1,
  };
}
