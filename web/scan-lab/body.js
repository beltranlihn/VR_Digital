// body.js — Scan Lab geometry (cm; the shader scales to meters). Local frame: x right, y up, z toward the person.
// Family language (sensor v4, palette): an ORGANIC outline (a soft, slightly bent pebble), a soft full volume, and
// every piece marked by fine lines at CONSTANT offsets from that one outline:
//   face (white) → a hairline → the tray step with its light ribbon → the milky plane with the two hands
//   side (white, soft edge) → a fine joint → the pale base set in → a shallow lens underneath (it floats).
// All rows are offsets of the outline, so every line and step is crisp and parallel to the edge.

export function outlinePt(P, t) {
  const a = P.width / 2, b = P.depth / 2, n = P.cornerN, c = Math.cos(t), s = Math.sin(t);
  const x = a * Math.sign(c) * Math.pow(Math.abs(c), 2 / n);
  let z = b * Math.sign(s) * Math.pow(Math.abs(s), 2 / n);
  z -= P.bend * (1 - (x / a) * (x / a));                     // a soft bean: the front gives way to your body
  z *= 1 + P.backFull * (z < 0 ? 1 : -1) * 0.08;             // fuller at the back
  return [x, z];
}

export function outline(P, NT) {
  const O = [], N = [];
  for (let j = 0; j < NT; j++) O.push(outlinePt(P, 2 * Math.PI * j / NT));
  for (let j = 0; j < NT; j++) {
    const a = O[(j - 1 + NT) % NT], b = O[(j + 1) % NT];
    const tx = b[0] - a[0], tz = b[1] - a[1], l = Math.hypot(tx, tz) || 1;
    N.push([tz / l, -tx / l]);                                 // outward
  }
  let cz = 0; for (const o of O) cz += o[1]; cz /= NT;
  return { O, N, cz };
}

// the frame (white border between the edge and the plane): when it is made thin, the hairline and the rounded edge
// shrink with it so every line still sits on the flat face
export function eff(P) {
  const trayD = P.trayD * P.frame;
  const edgeR = Math.min(P.edgeR, Math.max(0.2, trayD * 0.45));
  const hairGap = Math.min(P.hairGap, Math.max(0.12, (trayD - edgeR) * 0.55));
  return { ...P, trayD, edgeR, hairGap };
}

const sst = x => { const t = Math.min(1, Math.max(0, (x + 1) / 2)); return t * t * t * (t * (t * 6 - 15) + 10); };

// the top surface as a function of the distance d to the outline (cm)
export function topY(P, d) {
  let y = -P.trayDepth * sst((d - P.trayD) / 0.07);
  const hx = (d - (P.trayD - P.hairGap)) / 0.05;
  if (Math.abs(hx) < 1) y -= 0.035 * (1 - hx * hx) * (1 - hx * hx);   // the hairline groove
  return y;
}

export function profile(P) {
  const rows = [], eT = P.edgeR, H = P.height, eB = P.bottomR, ins = P.inset, Din = P.trayD + 1.6;
  const jY = -H * P.jointH, jr = 0.07;
  // 1) the plane inside the tray: scaled toward the center from the curve at d = Din
  const NI = 110;
  for (let k = 0; k <= NI; k++) { const r = k / NI, rho = Math.sqrt(r); rows.push({ m: 'in', rho, off: Din, y: -P.trayDepth + P.lamCrown * (1 - r), kind: 0, d: Din + 6 * (1 - rho) }); }
  // 2) the face, as offsets of the outline (dense where the lines are)
  const ds = [];
  for (let d = Din; d > eT + 1e-6;) {
    const near = Math.min(Math.abs(d - P.trayD), Math.abs(d - (P.trayD - P.hairGap)));
    const st = near < 0.3 ? 0.025 : 0.14;
    d -= st; if (d > eT) ds.push(d);
  }
  ds.push(eT);
  for (const d of ds) rows.push({ m: 'off', off: d, y: topY(P, d), kind: 0, d });
  // 3) the soft top edge
  for (let k = 1; k <= 16; k++) { const be = Math.PI / 2 * (k / 16); rows.push({ m: 'off', off: eT - eT * Math.sin(be), y: -eT + eT * Math.cos(be), kind: 1, d: eT - eT * Math.sin(be) }); }
  // 4) the side, a hair of bulge, down to the joint
  const ySide0 = -eT, ySide1 = jY + jr;
  for (let k = 1; k <= 10; k++) { const f = k / 10, y = ySide0 + (ySide1 - ySide0) * f; rows.push({ m: 'off', off: -P.bulge * Math.sin(Math.PI * f), y, kind: 1, d: 0 }); }
  // 5) the joint: a fine round groove that steps the base in
  for (let k = 1; k <= 14; k++) {
    const g = Math.PI * k / 14;
    rows.push({ m: 'off', off: jr * Math.sin(g) + ins * (1 - Math.cos(g)) / 2, y: jY + jr * Math.cos(g), kind: 2, d: 0 });
  }
  // 6) the base side (pale, set in), then its soft bottom edge
  const yB0 = jY - jr, yB1 = -H + eB;
  for (let k = 1; k <= 6; k++) rows.push({ m: 'off', off: ins, y: yB0 + (yB1 - yB0) * k / 6, kind: 3, d: 0 });
  for (let k = 1; k <= 12; k++) { const be = Math.PI / 2 * (k / 12); rows.push({ m: 'off', off: ins + eB - eB * Math.cos(be), y: -H + eB - eB * Math.sin(be), kind: 3, d: 0 }); }
  // 7) underneath: a shallow lens, scaled toward the center
  const NB = 50;
  for (let k = 1; k <= NB; k++) { const rho = 1 - k / NB; rows.push({ m: 'in', rho, off: ins + eB, y: -H - P.lens * (1 - rho * rho), kind: 3, d: 0 }); }
  return { rows, jointY: jY, bottom: -H - P.lens };
}

export function buildPlatform(P0, NT = 720) {
  const P = eff(P0);
  const { O, N, cz } = outline(P, NT), { rows, jointY, bottom } = profile(P);
  const nr = rows.length, nc = NT + 1, ST = 10;
  const pos = new Float32Array(nr * nc * 3);
  for (let i = 0; i < nr; i++) {
    const R = rows[i];
    for (let j = 0; j < nc; j++) {
      const o = O[j % NT], n = N[j % NT];
      let x = o[0] - n[0] * R.off, z = o[1] - n[1] * R.off;
      if (R.m === 'in') { x = x * R.rho; z = cz + (z - cz) * R.rho; }
      const q = (i * nc + j) * 3;
      pos[q] = x; pos[q + 1] = R.y; pos[q + 2] = z;
    }
  }
  const data = new Float32Array(nr * nc * ST);
  const cy = (jointY + bottom) / 2;
  // distance from the center to the plane's edge (the step), per column
  const Sd = O.map((o, j) => Math.hypot(o[0] - N[j][0] * P.trayD, o[1] - N[j][1] * P.trayD - cz));
  const at = (i, j) => { const q = (i * nc + j) * 3; return [pos[q], pos[q + 1], pos[q + 2]]; };
  for (let i = 0; i < nr; i++) for (let j = 0; j < nc; j++) {
    const p = at(i, j);
    const a = at(i, (j + 1) % NT), b = at(i, (j - 1 + NT) % NT);
    const c = at(Math.min(i + 1, nr - 1), j), d = at(Math.max(i - 1, 0), j);
    const t1 = [a[0] - b[0], a[1] - b[1], a[2] - b[2]], t2 = [c[0] - d[0], c[1] - d[1], c[2] - d[2]];
    let nx = t1[1] * t2[2] - t1[2] * t2[1], ny = t1[2] * t2[0] - t1[0] * t2[2], nz = t1[0] * t2[1] - t1[1] * t2[0];
    let l = Math.hypot(nx, ny, nz);
    if (l < 1e-9) { nx = 0; ny = i < nr / 2 ? 1 : -1; nz = 0; l = 1; }
    nx /= l; ny /= l; nz /= l;
    if (nx * p[0] + ny * (p[1] - cy) + nz * (p[2] - cz) < 0) { nx = -nx; ny = -ny; nz = -nz; }
    if (i === 0) { nx = 0; ny = 1; nz = 0; }
    if (i === nr - 1) { nx = 0; ny = -1; nz = 0; }
    const o = (i * nc + j) * ST;
    data[o] = p[0]; data[o + 1] = p[1]; data[o + 2] = p[2];
    data[o + 3] = nx; data[o + 4] = ny; data[o + 5] = nz;
    const inPlane = rows[i].kind === 0 && rows[i].d >= P.trayD - 0.03;
    data[o + 6] = rows[i].kind; data[o + 7] = rows[i].d;
    data[o + 8] = inPlane ? Math.hypot(p[0], p[2] - cz) / Sd[j % NT] : 0; data[o + 9] = 0;
  }
  const idx = new Uint32Array((nr - 1) * NT * 6);
  let k = 0;
  for (let i = 0; i < nr - 1; i++) for (let j = 0; j < NT; j++) {
    const a = i * nc + j, b = a + 1, c = a + nc, d = c + 1;
    idx[k++] = a; idx[k++] = c; idx[k++] = b; idx[k++] = b; idx[k++] = c; idx[k++] = d;
  }
  return { data, idx, tris: idx.length / 3, jointY, bottom, cz };
}

// the rings of light: a flat band around the platform at the joint's height, from the edge outward
export function buildRings(P0, reach, NT = 360, NR = 48) {
  const P = eff(P0);
  const { O, N } = outline(P, NT);
  const nc = NT + 1, data = new Float32Array((NR + 1) * nc * 4);
  const yPlane = -P.trayDepth;                       // the height of the plane (the shader adds how much it sinks)
  for (let i = 0; i <= NR; i++) for (let j = 0; j < nc; j++) {
    const r = reach * i / NR, o = O[j % NT], n = N[j % NT], q = (i * nc + j) * 4;
    data[q] = o[0] + n[0] * (r + 0.05); data[q + 1] = yPlane; data[q + 2] = o[1] + n[1] * (r + 0.05); data[q + 3] = r;
  }
  const idx = new Uint32Array(NR * NT * 6);
  let k = 0;
  for (let i = 0; i < NR; i++) for (let j = 0; j < NT; j++) {
    const a = i * nc + j, b = a + 1, c = a + nc, d = c + 1;
    idx[k++] = a; idx[k++] = c; idx[k++] = b; idx[k++] = b; idx[k++] = c; idx[k++] = d;
  }
  return { data, idx };
}
