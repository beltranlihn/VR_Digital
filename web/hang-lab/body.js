// body.js — Hang Lab geometry. Centimeters in, meters out (y up, the player in front on +z).
// The stone is one lathe of a profile (a lens: dome, defined edge, thin band, joint, shallow pale bottom set in)
// (the "layered stone" family of the sensor, the palette and the container). Each button is a PIECE OF SPHERE set
// into a nest of the stone: the nest is a hole a little bigger than the button's sphere with a round lip, so a fine
// dark joint rings every button and nothing ever cuts through anything.

// The dome is a sphere of radius domeR (55.2 = the hang in Unreal today). Its height comes from the profile below it:
// base → bottom shell (bottomH) → band (bandH) → the edge (edgeR) → the dome.
let G = null;
export function geomOf(P) {
  const RM = 26.2, R = P.domeR, eR = P.edgeR;
  let rE = RM - eR, aE = 0;
  for (let it = 0; it < 8; it++) { aE = Math.asin(rE / R); rE = RM - eR * (1 - Math.sin(aE)); }
  aE = Math.asin(rE / R);
  const yT = P.bottomH + P.bandH;                       // top of the band = where the edge ends
  const yE = yT + eR * Math.cos(aE);
  const S0Y = yE - R * Math.cos(aE);
  G = { RM, R, rE, aE, S0Y, Y_TOP: S0Y + R };
  return G;
}
const domeY = r => G.S0Y + Math.sqrt(G.R * G.R - r * r);
// each button is only drawn down to this depth below the stone (a flat bottom inside its nest), so the sphere
// never pokes out of a thin stone; the nest floor sits a little below it
export const BUTTON_CUT = 1.6;

// zigzag like a real handpan: the lowest note nearest to you, then left/right, going away from you
const ZIG = [-22.5, 22.5, -67.5, 67.5, -112.5, 112.5, -157.5, 157.5];

export const SCALES = {
  kurd: { name: 'D Kurd', ding: 'D3', notes: ['A3', 'Bb3', 'C4', 'D4', 'E4', 'F4', 'G4', 'A4'] },
  celtic: { name: 'D Celtic minor', ding: 'D3', notes: ['A3', 'C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'C5'] },
  pygmy: { name: 'F Pygmy', ding: 'F3', notes: ['G3', 'Ab3', 'C4', 'Eb4', 'F4', 'G4', 'Ab4', 'C5'] },
  hijaz: { name: 'D Hijaz', ding: 'D3', notes: ['A3', 'Bb3', 'C#4', 'D4', 'E4', 'F4', 'G4', 'A4'] },
};
const PC = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
export function noteFreq(name, tune = 0) {
  const m = /^([A-G])([#b]?)(-?\d)$/.exec(name);
  const midi = 12 * (+m[3] + 1) + PC[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + tune;
  return 440 * Math.pow(2, (midi - 69) / 12);
}

const norm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// ---------------------------------------------------------------- the pieces of the top
// A raised center plate (the ding), a ring of 8 petals (one piece per note, joints that turn like an iris), and the
// outer rim a step lower, which runs down over the round edge to the joint on the bowl.
const sst = x => { const t = Math.min(1, Math.max(0, (x + 1) / 2)); return t * t * t * (t * (t * 6 - 15) + 10); };
export function terrOff(P, r) {
  return P.stepRing * sst((P.ringR2 - r) / P.stepW) + P.stepCenter * sst((P.centerR - r) / P.stepW);
}
const Q8 = Math.PI / 4;
function jointAt(P, x, z) {         // distance (cm) to the nearest joint of the top, and the piece id
  const r = Math.hypot(x, z), th = Math.atan2(x, z);
  let jd = Math.min(Math.abs(r - P.centerR), Math.abs(r - P.ringR2)), piece;
  if (r < P.centerR) piece = 0;
  else if (r < P.ringR2) {
    const tw = P.twist * Math.PI / 180, span = P.ringR2 - P.centerR;
    const u = (th - tw * (r - P.ringR) / span) / Q8;
    const fr = u - Math.round(u);
    const cphi = Math.cos(Math.atan(r * tw / span));
    jd = Math.min(jd, Math.abs(fr) * Q8 * r * cphi);
    piece = 1 + (((Math.floor(u) % 8) + 8) % 8);
  } else piece = 9;
  return [jd, piece];
}
function topOff(P, x, z) {
  const [jd] = jointAt(P, x, z);
  const g = P.grooveD * Math.pow(1 - Math.min(1, jd / P.grooveW), 2);
  return terrOff(P, Math.hypot(x, z)) - g;
}

// ---------------------------------------------------------------- the buttons
export function padLayout(P) {
  const g = geomOf(P);
  const sc = SCALES[P.scale] || SCALES.kurd;
  const names = [sc.ding, ...sc.notes];
  return names.map((name, i) => {
    const ding = i === 0;
    let r = 0, th = 0, Dx, ratio;
    if (ding) { Dx = P.dingD; ratio = P.capRatio * 0.9; }
    else {
      const k = i - 1;
      r = P.ringR; th = ZIG[k] * Math.PI / 180;
      Dx = P.padD * (1 + P.spread * (0.5 - k / 7));
      ratio = P.capRatio;
    }
    ratio = Math.min(ratio, 0.48);
    const a = Dx / 2, h = ratio * Dx;
    const Rb = (a * a + h * h) / (2 * h);       // the button's sphere
    const c = Rb - h;                           // its center, below the stone surface
    const O0 = [r * Math.sin(th), domeY(r), r * Math.cos(th)];
    const n = norm([O0[0], O0[1] - g.S0Y, O0[2]]);   // the button's axis = the dome normal
    const tOff = terrOff(P, r);
    const O = [O0[0] + n[0] * tOff, O0[1] + n[1] * tOff, O0[2] + n[2] * tOff];
    const rhoO = Math.sqrt(Math.max((Rb + P.gap) ** 2 - c * c, 0));   // the nest's opening
    return { i, ding, name, freq: noteFreq(name, P.tune || 0), r, th, a, h, Rb, c, O, n, rhoO, k: i - 1 };
  });
}

// ---------------------------------------------------------------- the stone
function resample(poly, step) {
  const L = [0];
  for (let i = 1; i < poly.length; i++) L.push(L[i - 1] + Math.hypot(poly[i][0] - poly[i - 1][0], poly[i][1] - poly[i - 1][1]));
  const tot = L[L.length - 1], n = Math.max(2, Math.ceil(tot / step) + 1), out = [];
  let j = 1;
  for (let s = 0; s < n; s++) {
    const d = tot * s / (n - 1);
    while (j < poly.length - 1 && L[j] < d) j++;
    const t = (d - L[j - 1]) / Math.max(L[j] - L[j - 1], 1e-9);
    out.push([poly[j - 1][0] + (poly[j][0] - poly[j - 1][0]) * t, poly[j - 1][1] + (poly[j][1] - poly[j - 1][1]) * t]);
  }
  return out;
}
function profileRows(P) {
  // a lens like the Neotone: the top shell (dome) meets a DEFINED edge (small radius) and a thin vertical band;
  // a fine joint at the bottom of the band, then the bottom shell (pale, set in) as a shallow cap down to the base.
  const g = geomOf(P), RM = g.RM, eR = P.edgeR, yB = P.bottomH, jr = 0.16, ins = P.inset;
  const segs = [];
  let poly = [];
  for (let i = 0; i <= 2000; i++) { const f = g.aE * i / 2000; poly.push([g.R * Math.sin(f), g.S0Y + g.R * Math.cos(f)]); }
  segs.push({ pts: resample(poly, 0.09), kind: 0, dome: true });
  const E = poly[poly.length - 1], nE = [Math.sin(g.aE), Math.cos(g.aE)];
  const C = [E[0] - nE[0] * eR, E[1] - nE[1] * eR], a0 = Math.atan2(nE[1], nE[0]);
  poly = [];
  for (let i = 0; i <= 600; i++) { const a = a0 * (1 - i / 600); poly.push([C[0] + eR * Math.cos(a), C[1] + eR * Math.sin(a)]); }
  segs.push({ pts: resample(poly, Math.min(0.08, eR / 12)), kind: 0 });
  // the band (canto): vertical, white
  segs.push({ pts: resample([[RM, C[1]], [RM, yB + 2 * jr]], 0.06), kind: 0 });
  // the joint: a small round groove cut into the bottom of the band, which steps the bottom shell in
  poly = [];
  for (let i = 0; i <= 200; i++) {
    const a = Math.PI * i / 200;
    const along = jr * (1 - Math.cos(a)), deep = jr * Math.sin(a) + ins * (1 - Math.cos(a)) / 2;
    poly.push([RM - deep, yB + 2 * jr - along]);
  }
  segs.push({ pts: resample(poly, 0.02), kind: 1 });
  // the bottom shell: a shallow cap, flat at the center of the base
  const r0 = RM - ins;
  poly = [];
  for (let i = 0; i <= 3000; i++) { const r = r0 * (1 - i / 3000); poly.push([r, yB * Math.pow(r / r0, P.bottomP)]); }
  segs.push({ pts: resample(poly, 0.22), kind: 2 });
  const rows = [];
  segs.forEach((sg, si) => sg.pts.forEach((p, k) => {
    if (si > 0 && k === 0) return;
    rows.push({ r: Math.max(p[0], 0), y: p[1], kind: sg.kind, dome: !!sg.dome });
  }));
  // profile normals (2D, outward)
  for (let i = 0; i < rows.length; i++) {
    const a = rows[Math.max(i - 1, 0)], b = rows[Math.min(i + 1, rows.length - 1)];
    const tr = b.r - a.r, ty = b.y - a.y, l = Math.hypot(tr, ty) || 1;
    rows[i].nr = -ty / l; rows[i].ny = tr / l;
  }
  rows[0].nr = 0; rows[0].ny = 1;
  rows[rows.length - 1].nr = 0; rows[rows.length - 1].ny = -1;
  return rows;
}
let ROWS = null, ROWS_KEY = '';

// The nest: depth below the stone along the button axis as a function of the distance to the axis.
// A quarter-circle lip of radius f, then a steep wall down to the floor (hidden by the button).
function nestDepth(rho, rhoO, f, floor) {
  const e = rhoO + f - rho;
  if (e <= 0) return [0, 0];
  if (e <= f) {
    const s = Math.sqrt(Math.max(f * f - e * e, f * f * 0.0004));
    return [f - s, -e / s];                 // depth, d(depth)/d(rho)
  }
  const d = f + (e - f) * 10;
  return d >= floor ? [floor, 0] : [d, -10];
}

const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// version A: buttons are separate pieces of sphere in nests of the stone.
// version B: ONE continuous skin: each button is a dome of the same surface, ringed by a fine groove (its division).
export function buildStone(P, pads, NT = 1024) {
  const g = geomOf(P), B = P.version === 'B';
  const key = [P.edgeR, P.bandH, P.bottomH, P.bottomP, P.domeR, P.inset].join();
  if (!ROWS || key !== ROWS_KEY) { ROWS = profileRows(P); ROWS_KEY = key; }
  const rows = ROWS, nr = rows.length, nc = NT + 1, N = nr * nc;
  const ST = 12;
  // pos xyz, normal xyz, kind, (A) nest depth | (B) how much the skin moves, joint distance (cm), piece,
  // (B) nearest button, cm to its outline (negative inside)
  const data = new Float32Array(N * ST);
  const f = P.lip;
  const sn = new Float32Array(nc), cs = new Float32Array(nc);
  for (let j = 0; j < nc; j++) { const t = 2 * Math.PI * (j % NT) / NT; sn[j] = Math.sin(t); cs[j] = Math.cos(t); }
  for (let i = 0; i < nr; i++) {
    const R = rows[i];
    for (let j = 0; j < nc; j++) {
      let px = R.r * sn[j], py = R.y, pz = R.r * cs[j];
      let nx = R.nr * sn[j], ny = R.ny, nz = R.nr * cs[j];
      let dep = 0, jd = 99, piece = R.kind === 2 ? 10 : 9, btn = -1, bsd = 99;
      if (R.dome) {
        // the pieces: terraces and fine grooves along the joints (offset along the dome normal)
        const h = 0.03;
        const o0 = topOff(P, px, pz);
        const gx = (topOff(P, px + h, pz) - topOff(P, px - h, pz)) / (2 * h);
        const gz = (topOff(P, px, pz + h) - topOff(P, px, pz - h)) / (2 * h);
        [jd, piece] = jointAt(P, px, pz);
        px += nx * o0; py += ny * o0; pz += nz * o0;
        const gd = gx * nx + gz * nz;
        const mx = nx - (gx - nx * gd), my = ny + ny * gd, mz = nz - (gz - nz * gd);
        const ml = Math.hypot(mx, my, mz); nx = mx / ml; ny = my / ml; nz = mz / ml;
        if (B) {
          let best = 1e9, bp = null, bux = 0, buy = 0, buz = 0;
          for (const p of pads) {
            const vx = px - p.O[0], vy = py - p.O[1], vz = pz - p.O[2];
            const w = vx * p.n[0] + vy * p.n[1] + vz * p.n[2];
            const ux = vx - p.n[0] * w, uy = vy - p.n[1] * w, uz = vz - p.n[2] * w;
            const rho = Math.hypot(ux, uy, uz);
            if (rho - p.a < best) { best = rho - p.a; bp = p; bux = ux; buy = uy; buz = uz; }
          }
          const p = bp, rho = best + p.a;
          btn = p.i; bsd = best;
          let H = 0, dH = 0;
          if (rho < p.a) { const s = Math.sqrt(p.Rb * p.Rb - rho * rho); H = s - p.c; dH = -rho / s; }
          const gw = P.gap, xg = (rho - p.a - gw) / gw;
          if (Math.abs(xg) < 1) { const q = 1 - xg * xg; H -= P.bGroove * q * q; dH += 4 * P.bGroove * q * xg / gw; }
          px += p.n[0] * H; py += p.n[1] * H; pz += p.n[2] * H;
          if (rho > 1e-6) { nx -= dH * bux / rho; ny -= dH * buy / rho; nz -= dH * buz / rho; }
          const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
          dep = 1 - smooth(g.rE - 2.2, g.rE - 0.2, R.r);      // the edge holds the skin still
        } else for (const p of pads) {
          const vx = px - p.O[0], vy = py - p.O[1], vz = pz - p.O[2];
          const w = vx * p.n[0] + vy * p.n[1] + vz * p.n[2];
          const ux = vx - p.n[0] * w, uy = vy - p.n[1] * w, uz = vz - p.n[2] * w;
          const rho = Math.hypot(ux, uy, uz);
          if (rho >= p.rhoO + f) continue;
          const [D, dD] = nestDepth(rho, p.rhoO, f, BUTTON_CUT + 0.6);
          px -= p.n[0] * D; py -= p.n[1] * D; pz -= p.n[2] * D;
          if (rho > 1e-6) { nx += dD * ux / rho; ny += dD * uy / rho; nz += dD * uz / rho; }
          const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
          dep = D;
          break;
        }
      }
      const o = (i * nc + j) * ST;
      data[o] = px * 0.01; data[o + 1] = py * 0.01; data[o + 2] = pz * 0.01;
      data[o + 3] = nx; data[o + 4] = ny; data[o + 5] = nz;
      data[o + 6] = R.kind; data[o + 7] = dep; data[o + 8] = jd; data[o + 9] = piece; data[o + 10] = btn; data[o + 11] = bsd;
    }
  }
  const idx = new Uint32Array((nr - 1) * NT * 6);
  let k = 0;
  for (let i = 0; i < nr - 1; i++) for (let j = 0; j < NT; j++) {
    const a = i * nc + j, b = a + 1, c = a + nc, d = c + 1;
    idx[k++] = a; idx[k++] = c; idx[k++] = b; idx[k++] = b; idx[k++] = c; idx[k++] = d;
  }
  return { data, idx, verts: N, tris: idx.length / 3 };
}
