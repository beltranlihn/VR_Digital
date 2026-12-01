// panel.js — the results, drawn with Canvas 2D on the HUD's centre window (where the EEG graph went). In Unreal this is
// the same idea the results card already uses: a Canvas drawn into a render target ONCE (plus a few redraws while it
// reveals). The designs, all on the light sheet (decision D36: the content must read on light):
//   R · Five rows     — (Beltrán 25-11: the graphs are in time, so horizontal) one row per stage, its time graph across.
//   A · Five chapters — one column per stage: its name, a small graph, one number.
//   B · One line      — the whole journey as one continuous line, a score of the 15 minutes.
//   C · Five rings    — (set aside 25-11: not in time) one circular glyph per stage.
// The window is 12.35 × 5.46 cm in the HUD (x −6.17..6.17, y −2.73..2.73) and its sides are concave: arcs of the cradles
// (centre ±9.387, radius 3.892). The canvas maps the window's rectangle; content stays inside the arcs.
import { DATA, STAGES, HANG } from './data.js';

export const WIN = { x0: -6.174, x1: 6.174, y0: -2.731, y1: 2.731, cx: 9.387, R: 3.892 };
export const W = 2048, H = Math.round(W * (WIN.y1 - WIN.y0) / (WIN.x1 - WIN.x0));
const X = cm => (cm - WIN.x0) / (WIN.x1 - WIN.x0) * W;
const Y = cm => (WIN.y1 - cm) / (WIN.y1 - WIN.y0) * H;
const PXCM = W / (WIN.x1 - WIN.x0);
// the window's inner edge at height y (cm): the concave arc
const edge = ycm => Math.min(WIN.x1, WIN.cx - Math.sqrt(Math.max(0, WIN.R * WIN.R - ycm * ycm)));

const INK = '#343a49', INK2 = '#6c7386', HAIR = 'rgba(70,80,105,0.16)';
const TITLE = 'Microgramma, "Michroma", "Eurostile", sans-serif';
const BODY = '"Segoe UI", "Helvetica Neue", Arial, sans-serif';
const toS = c => Math.round(255 * Math.min(1, c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055));
const rgb = (c, a = 1) => `rgba(${toS(c[0])},${toS(c[1])},${toS(c[2])},${a})`;
const mixC = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const clamp01 = x => Math.min(1, Math.max(0, x));
const ease = x => { x = clamp01(x); return 1 - Math.pow(1 - x, 3); };

// the stage colours (linear, from the Charge Lab): soft, deep → for a light sheet the INK of a stage is its deep colour
// darkened a little; its FILL is the soft one
let SP = [], SD = [];
export function setColors(P) { SP = [0, 1, 2, 3, 4].map(k => P[`s${k}P`]); SD = [0, 1, 2, 3, 4].map(k => P[`s${k}D`]); }
const inkOf = k => mixC(SD[k], [0.03, 0.035, 0.06], 0.28);
const fillOf = k => mixC(SP[k], SD[k], 0.25);

function spaced(g, text, x, y, track, align = 'left') {        // letter-spaced text (Microgramma wants air)
  const chars = [...text], ws = chars.map(c => g.measureText(c).width), em = parseFloat(g.font) || 20;
  const total = ws.reduce((a, b) => a + b, 0) + track * em * (chars.length - 1);
  let cx = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  const al = g.textAlign; g.textAlign = 'left';
  chars.forEach((c, i) => { g.fillText(c, cx, y); cx += ws[i] + track * em; });
  g.textAlign = al;
  return total;
}
function countUp(v, p, dec = 0) { const x = v * ease(p); return dec ? x.toFixed(dec) : String(Math.round(x)); }
// a polyline revealed along its length (p 0..1)
function strokePath(g, pts, p) {
  if (pts.length < 2 || p <= 0) return;
  const n = (pts.length - 1) * clamp01(p), k = Math.floor(n), f = n - k;
  g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i <= k; i++) g.lineTo(pts[i][0], pts[i][1]);
  if (k < pts.length - 1) { const a = pts[k], b = pts[k + 1]; g.lineTo(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); }
  g.stroke();
}
function areaPath(g, pts, p, yBase) {
  if (pts.length < 2 || p <= 0) return;
  const n = Math.max(1, Math.floor((pts.length - 1) * clamp01(p)));
  g.beginPath(); g.moveTo(pts[0][0], yBase);
  for (let i = 0; i <= n; i++) g.lineTo(pts[i][0], pts[i][1]);
  g.lineTo(pts[n][0], yBase); g.closePath(); g.fill();
}
const smoothArr = (a, w) => a.map((v, i) => { let s = 0, n = 0; for (let j = Math.max(0, i - w); j <= Math.min(a.length - 1, i + w); j++) { const k = 1 - Math.abs(j - i) / (w + 1); s += a[j] * k; n += k; } return s / n; });
const lerpPts = (arr, x0, x1, y0, y1, lo, hi) => arr.map((v, i) => [x0 + (x1 - x0) * i / (arr.length - 1), y1 - (y1 - y0) * (v - lo) / (hi - lo)]);

// ---------------------------------------------------------------- the five small graphs (box: x, y, w, h in px)
// the breath as a body that breathes: a band, mirrored around its middle, as thick as the breath is deep — each cycle
// a little wider (slower) and fuller (deeper)
function gBreath(g, b, k, p, o = {}) {
  const B = DATA.breath, x0 = b.x, x1 = b.x + b.w, ym = b.y + b.h / 2, hh = b.h / 2;
  const n = Math.max(2, Math.floor(B.sig.length * clamp01(p)));
  const xs = i => x0 + (x1 - x0) * B.sig[i].t / B.dur, th = i => 2 + hh * 0.92 * B.sig[i].y;
  g.beginPath(); g.moveTo(xs(0), ym - th(0));
  for (let i = 1; i < n; i++) g.lineTo(xs(i), ym - th(i));
  for (let i = n - 1; i >= 0; i--) g.lineTo(xs(i), ym + th(i));
  g.closePath();
  const gr = g.createLinearGradient(x0, 0, x1, 0); gr.addColorStop(0, rgb(fillOf(k), 0.35)); gr.addColorStop(1, rgb(mixC(fillOf(k), inkOf(k), 0.35), 0.75));
  g.fillStyle = gr; g.fill();
  g.strokeStyle = rgb(inkOf(k), 0.85); g.lineWidth = o.lw ? o.lw * 0.6 : 2; g.lineJoin = 'round';
  g.beginPath(); for (let i = 0; i < n; i++) i ? g.lineTo(xs(i), ym - th(i)) : g.moveTo(xs(i), ym - th(i)); g.stroke();
  g.beginPath(); for (let i = 0; i < n; i++) i ? g.lineTo(xs(i), ym + th(i)) : g.moveTo(xs(i), ym + th(i)); g.stroke();
  g.strokeStyle = 'rgba(70,80,105,0.18)'; g.lineWidth = 1.4; g.beginPath(); g.moveTo(x0, ym); g.lineTo(xs(n - 1), ym); g.stroke();
}
function gHeart(g, b, k, p, o = {}) {
  const Hd = DATA.heart, sm = smoothArr(Hd.bpm, 7);
  const lo = Math.min(...sm) - 3, hi = Math.max(...sm) + 3;     // its own range: the settling must be seen
  const pts = lerpPts(sm, b.x, b.x + b.w, b.y, b.y + b.h, lo, hi);
  const gr = g.createLinearGradient(0, b.y, 0, b.y + b.h); gr.addColorStop(0, rgb(fillOf(k), 0.5)); gr.addColorStop(1, rgb(fillOf(k), 0));
  g.fillStyle = gr; areaPath(g, pts, p, b.y + b.h);
  g.strokeStyle = rgb(inkOf(k), 0.9); g.lineWidth = o.lw || 3.2; g.lineJoin = 'round'; strokePath(g, pts, p);
  if (o.labels !== false) {
    g.font = `300 ${o.small || 26}px ${BODY}`; g.fillStyle = INK2;
    g.textAlign = 'left'; g.fillText(String(Hd.start), b.x, pts[0][1] - 14);
    if (p > 0.98) { g.textAlign = 'right'; g.fillText(String(Hd.end), b.x + b.w, pts[pts.length - 1][1] - 16); }
    g.textAlign = 'left';
  }
  if (p > 0.98) { const e = pts[pts.length - 1]; g.fillStyle = rgb(inkOf(k), 1); g.beginPath(); g.arc(e[0], e[1], 7, 0, Math.PI * 2); g.fill(); }
}
function gCalm(g, b, k, p, o = {}) {
  const C = DATA.calm;
  const pts = lerpPts(C.level, b.x, b.x + b.w, b.y, b.y + b.h, 0, 1);
  const gr = g.createLinearGradient(0, b.y, 0, b.y + b.h); gr.addColorStop(0, rgb(fillOf(k), 0.75)); gr.addColorStop(1, rgb(fillOf(k), 0.04));
  g.fillStyle = gr; areaPath(g, pts, p, b.y + b.h);
  // the calm threshold, dotted
  const ty = b.y + b.h * (1 - 0.62);
  g.strokeStyle = 'rgba(70,80,105,0.28)'; g.lineWidth = 1.6; g.setLineDash([3, 9]);
  g.beginPath(); g.moveTo(b.x, ty); g.lineTo(b.x + b.w * clamp01(p * 1.2), ty); g.stroke(); g.setLineDash([]);
  g.strokeStyle = rgb(inkOf(k), 0.95); g.lineWidth = o.lw || 3.2; g.lineJoin = 'round'; strokePath(g, pts, p);
}
function gMelody(g, b, k, p, o = {}) {
  const M = DATA.melody, n = HANG.length, play = o.play ?? -1;
  // nine faint lanes: the hang's tone fields, low to high
  for (let i = 0; i < n; i++) {
    const y = b.y + b.h - b.h * i / (n - 1);
    g.strokeStyle = i === 0 ? 'rgba(70,80,105,0.18)' : 'rgba(70,80,105,0.08)'; g.lineWidth = 1.4;
    g.beginPath(); g.moveTo(b.x, y); g.lineTo(b.x + b.w * clamp01(p * 1.3), y); g.stroke();
  }
  const pos = M.notes.map(nt => [b.x + b.w * (0.04 + 0.92 * nt.beat / 7.5), b.y + b.h - b.h * nt.k / (n - 1)]);
  // the line that joins them, very soft
  g.strokeStyle = rgb(fillOf(k), 0.7); g.lineWidth = 2; g.beginPath();
  pos.forEach((q, i) => { if (i === 0) g.moveTo(q[0], q[1]); else { const a = pos[i - 1]; const mx = (a[0] + q[0]) / 2; g.bezierCurveTo(mx, a[1], mx, q[1], q[0], q[1]); } });
  if (p > 0.3) g.stroke();
  M.notes.forEach((nt, i) => {
    const show = clamp01((p - i / 10) * 4); if (show <= 0) return;
    const glow = play >= 0 ? Math.max(0, 1 - Math.abs(play - i) * 1.6) : 0;
    const r = (6 + 7 * nt.v) * (0.6 + 0.4 * show) * (1 + 0.45 * glow);
    if (glow > 0) { g.fillStyle = rgb(fillOf(k), 0.45 * glow); g.beginPath(); g.arc(pos[i][0], pos[i][1], r * 2.4, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = rgb(inkOf(k), show); g.beginPath(); g.arc(pos[i][0], pos[i][1], r, 0, Math.PI * 2); g.fill();
  });
}
// the drawing, flattened: front view (o.top: seen from above, the visitor at the centre)
function gDrawing(g, b, k, p, o = {}) {
  const D = DATA.drawing;
  let mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9;
  const proj = q => o.top ? [q[0], q[2]] : [q[0], -q[1]];
  for (const s of D.strokes) for (const q of s.pts) { const v = proj(q); mnx = Math.min(mnx, v[0]); mxx = Math.max(mxx, v[0]); mny = Math.min(mny, v[1]); mxy = Math.max(mxy, v[1]); }
  const sc = Math.min(b.w / (mxx - mnx), b.h / (mxy - mny)), cx = b.x + b.w / 2 - sc * (mnx + mxx) / 2, cy = b.y + b.h / 2 - sc * (mny + mxy) / 2;
  if (o.top) { g.fillStyle = 'rgba(70,80,105,0.35)'; g.beginPath(); g.arc(cx, cy, 5, 0, Math.PI * 2); g.fill(); }
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (const s of D.strokes) {
    const q = clamp01((p - s.t0) / (s.t1 - s.t0)); if (q <= 0) continue;
    g.strokeStyle = rgb(mixC(s.col, [0.02, 0.03, 0.05], 0.18), 0.92); g.lineWidth = Math.max(1.4, s.w * sc * 0.55);
    strokePath(g, s.pts.map(v => { const w = proj(v); return [cx + w[0] * sc, cy + w[1] * sc]; }), q);
  }
}
const GRAPH = [gBreath, gHeart, gCalm, gMelody, gDrawing];
function values() {
  const B = DATA.breath, Hd = DATA.heart, C = DATA.calm, M = DATA.melody, D = DATA.drawing;
  return [
    { v: B.rate, dec: 1, unit: 'breaths / min', cap: `${B.scores.length} breaths, each one deeper` },
    { v: Hd.end, dec: 0, unit: 'bpm', cap: `it settled from ${Hd.start}` },
    { v: C.pct, dec: 0, unit: '% calm', cap: `longest calm ${Math.floor(C.longest / 60)}:${String(C.longest % 60).padStart(2, '0')}` },
    { v: M.notes.length, dec: 0, unit: 'notes', cap: 'the melody you left' },
    { v: D.count, dec: 0, unit: 'strokes', cap: `${Math.round(D.length)} m of light around you` },
  ];
}
function header(g, S, wide) {
  const a = ease(S.head);
  if (a <= 0) return;
  g.globalAlpha = a;
  const yT = Y(2.08), xl = X(-edge(2.08)) + 0.35 * PXCM, xr = X(edge(2.08)) - 0.35 * PXCM;
  g.fillStyle = INK2; g.font = `30px ${TITLE}`; g.textBaseline = 'alphabetic';
  spaced(g, 'YOUR JOURNEY', xl, yT, 0.32);
  const mm = Math.floor(DATA.minutes), ss = Math.round((DATA.minutes - mm) * 60);
  const wR = spaced(g, '5 STAGES', xr, yT, 0.22, 'right');
  g.beginPath(); g.arc(xr - wR - 26, yT - 10, 3.5, 0, Math.PI * 2); g.fill();
  spaced(g, `${mm}:${String(ss).padStart(2, '0')} MIN`, xr - wR - 52, yT, 0.22, 'right');
  g.strokeStyle = HAIR; g.lineWidth = 2; g.beginPath(); g.moveTo(xl, yT + 22); g.lineTo(xl + (xr - xl) * a, yT + 22); g.stroke();
  g.globalAlpha = 1;
}
// the five charges, the container's ring unrolled, at the foot
function chargeStrip(g, S, y, xa, xb) {
  const gap = 0.18 * PXCM, w = (xb - xa - 4 * gap) / 5;
  for (let k = 0; k < 5; k++) {
    const x = xa + k * (w + gap), f = ease(S.rev[k]);
    g.fillStyle = 'rgba(70,80,105,0.10)'; roundRect(g, x, y, w, 8, 4); g.fill();
    if (f > 0) { g.fillStyle = rgb(fillOf(k), 1); roundRect(g, x, y, w * f, 8, 4); g.fill(); }
  }
}
function roundRect(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
const dimOf = (S, k) => (S.hl >= 0 && S.hl !== k ? 0.38 : 1);

// the drawing over TIME: each stroke a bar from when it began to when it ended, as high as it was drawn (m), in its ink
function gDrawTime(g, b, k, p) {
  const D = DATA.drawing, lo = 0.3, hi = 2.3;
  g.strokeStyle = 'rgba(70,80,105,0.10)'; g.lineWidth = 1.4;
  for (const h of [0.8, 1.2, 1.8]) { const y = b.y + b.h * (1 - (h - lo) / (hi - lo)); g.beginPath(); g.moveTo(b.x, y); g.lineTo(b.x + b.w * clamp01(p * 1.2), y); g.stroke(); }
  g.lineCap = 'round';
  for (const s of D.strokes) {
    if (s.t0 > p) continue;
    const t1 = Math.min(s.t1, p), hm = s.pts.reduce((a, q) => a + q[1], 0) / s.pts.length;
    const y = b.y + b.h * (1 - (hm - lo) / (hi - lo));
    g.strokeStyle = rgb(mixC(s.col, [0.02, 0.03, 0.05], 0.15), 0.9); g.lineWidth = 5 + 260 * s.w;
    g.beginPath(); g.moveTo(b.x + b.w * s.t0, y); g.lineTo(b.x + b.w * Math.max(s.t0 + 0.004, t1), y); g.stroke();
  }
}

// ---------------------------------------------------------------- R · five rows (Beltrán 25-11: "the graphs are in time, so they must be horizontal")
// One row per stage, all the width: its name and one line on the left, its time graph across the middle (time runs left
// to right, like everything that happened), its number on the right. The HUD is big: the type is big.
function layoutR(g, S) {
  const a0 = ease(S.head);
  if (a0 > 0) {
    g.globalAlpha = a0;
    const yT = Y(2.28), xl = X(-5.35), xr = X(5.35);
    g.fillStyle = INK2; g.font = `32px ${TITLE}`; g.textBaseline = 'alphabetic';
    spaced(g, 'YOUR JOURNEY', xl, yT, 0.32);
    const mm = Math.floor(DATA.minutes), ss = Math.round((DATA.minutes - mm) * 60);
    const wR = spaced(g, '5 STAGES', xr, yT, 0.22, 'right');
    g.beginPath(); g.arc(xr - wR - 26, yT - 11, 4, 0, Math.PI * 2); g.fill();
    spaced(g, `${mm}:${String(ss).padStart(2, '0')} MIN`, xr - wR - 54, yT, 0.22, 'right');
    g.globalAlpha = 1;
  }
  const V = values(), top = 1.98, rowH = (top + 2.58) / 5;
  const xa = X(-5.3), xg0 = X(-2.55), xg1 = X(3.05), xb = X(5.3);
  for (let k = 0; k < 5; k++) {
    const r = S.rev[k], yc = top - rowH * (k + 0.5), y0 = Y(yc + rowH / 2), y1 = Y(yc - rowH / 2);
    // the hairline between rows (always there once the title is: the empty score waits for its words)
    g.globalAlpha = a0;
    g.strokeStyle = HAIR; g.lineWidth = 2; g.beginPath(); g.moveTo(xa, y0); g.lineTo(xb, y0); g.stroke();
    if (r <= 0) { g.globalAlpha = 1; continue; }
    const a = ease(r * 2.5), dm = dimOf(S, k);
    g.globalAlpha = a * dm;
    // the stage's colour mark, its name and its line
    g.fillStyle = rgb(fillOf(k), 1); roundRect(g, xa, Y(yc + 0.3), 7, Y(yc - 0.3) - Y(yc + 0.3), 3.5); g.fill();
    g.fillStyle = rgb(inkOf(k), 1); g.font = `34px ${TITLE}`;
    spaced(g, STAGES[k].toUpperCase(), xa + 26, Y(yc + 0.06), 0.12);
    g.fillStyle = INK2; g.font = `300 27px ${BODY}`;
    g.fillText(V[k].cap, xa + 26, Y(yc - 0.26));
    // the time graph, drawing itself from left to right
    g.globalAlpha = dm;
    const p = clamp01((r - 0.08) / 0.8), gb = { x: xg0, y: Y(yc + 0.34), w: xg1 - xg0, h: Y(yc - 0.34) - Y(yc + 0.34) };
    if (k === 4) gDrawTime(g, gb, k, p);
    else GRAPH[k](g, gb, k, p, { play: S.play, lw: 3.4, small: 24 });
    // the number, on the right
    g.globalAlpha = a * dm;
    const v = V[k];
    g.font = `300 27px ${BODY}`; const wu = g.measureText(v.unit).width;
    g.fillStyle = INK2; g.fillText(v.unit, xb - wu, Y(yc - 0.16));
    g.fillStyle = INK; g.font = `74px ${TITLE}`;
    spaced(g, countUp(v.v, clamp01(r * 1.4), v.dec), xb - wu - 14, Y(yc - 0.16), 0.02, 'right');
    g.globalAlpha = 1;
  }
}

// ---------------------------------------------------------------- A · five chapters
function layoutA(g, S) {
  header(g, S);
  const xa = X(-5.3), xb = X(5.3), cw = (xb - xa) / 5, V = values();
  for (let k = 0; k < 5; k++) {
    const r = S.rev[k]; if (r <= 0) continue;
    const x = xa + k * cw, pad = 0.42 * PXCM, a = ease(r * 2.5);
    g.globalAlpha = a * dimOf(S, k);
    if (k > 0) { g.strokeStyle = HAIR; g.lineWidth = 2; g.beginPath(); g.moveTo(x, Y(1.55)); g.lineTo(x, Y(-1.95)); g.stroke(); }
    g.fillStyle = rgb(inkOf(k), 1); g.font = `27px ${TITLE}`; g.textBaseline = 'alphabetic';
    spaced(g, STAGES[k].toUpperCase(), x + pad, Y(1.38), 0.16);
    g.fillStyle = INK2; g.font = `300 22px ${BODY}`; g.fillText(`0${k + 1}`, x + pad, Y(1.38) - 40);
    g.globalAlpha = dimOf(S, k);
    GRAPH[k](g, { x: x + pad, y: Y(1.05), w: cw - 2 * pad, h: Y(-0.55) - Y(1.05) }, k, clamp01((r - 0.1) / 0.75), { play: S.play, top: true });
    g.globalAlpha = a * dimOf(S, k);
    const v = V[k];
    g.fillStyle = INK; g.font = `86px ${TITLE}`;
    const num = countUp(v.v, clamp01(r * 1.4), v.dec);
    const wN = spaced(g, num, x + pad, Y(-1.28), 0.02);
    g.font = `300 27px ${BODY}`; g.fillStyle = INK2; g.fillText(v.unit, x + pad + wN + 12, Y(-1.28));
    g.font = `300 26px ${BODY}`; g.fillText(v.cap, x + pad, Y(-1.68));
    g.globalAlpha = 1;
  }
  chargeStrip(g, S, Y(-2.2), X(-5.0), X(5.0));
}

// ---------------------------------------------------------------- B · one line
function layoutB(g, S) {
  header(g, S);
  const xa = X(-5.35), xb = X(5.35), V = values();
  const dur = [3.2, 3.6, 3.0, 2.6, 2.6], T = dur.reduce((a, b) => a + b, 0);
  const yTop = Y(1.25), yBot = Y(-0.45), yMid = (yTop + yBot) / 2;
  let x = xa;
  const gap = 0.34 * PXCM;
  for (let k = 0; k < 5; k++) {
    const w = (xb - xa - 4 * gap) * dur[k] / T, r = S.rev[k];
    if (r > 0) {
      g.globalAlpha = dimOf(S, k);
      const b = { x, y: yTop, w, h: yBot - yTop }, p = clamp01((r - 0.05) / 0.8);
      if (k === 3) GRAPH[k](g, { x, y: yTop + 0.18 * (yBot - yTop), w, h: 0.64 * (yBot - yTop) }, k, p, { play: S.play });
      else if (k === 4) GRAPH[k](g, { x: x + w * 0.08, y: yTop - 0.05 * (yBot - yTop), w: w * 0.84, h: 1.1 * (yBot - yTop) }, k, p, { top: true });
      else GRAPH[k](g, b, k, p, { labels: false, lw: 3.4 });
      const a = ease(r * 2.5);
      g.globalAlpha = a * dimOf(S, k);
      // the time ruler under it, in the stage's colour
      g.fillStyle = rgb(fillOf(k), 1); roundRect(g, x, Y(-0.78), w * ease(r * 1.6), 6, 3); g.fill();
      g.fillStyle = rgb(inkOf(k), 1); g.font = `22px ${TITLE}`; spaced(g, STAGES[k].toUpperCase(), x, Y(-1.18), 0.1);
      const v = V[k];
      g.fillStyle = INK; g.font = `62px ${TITLE}`; const wN = spaced(g, countUp(v.v, clamp01(r * 1.4), v.dec), x, Y(-1.82), 0.02);
      g.font = `300 25px ${BODY}`; g.fillStyle = INK2; g.fillText(v.unit, x + wN + 10, Y(-1.82));
      g.fillText(v.cap, x, Y(-2.16));
      g.globalAlpha = 1;
    }
    x += w + gap;
  }
  // the minutes over it
  g.globalAlpha = ease(S.head) * 0.9; g.fillStyle = INK2; g.font = `300 22px ${BODY}`;
  const tk = [0, 5, 10, 14.5];
  tk.forEach(m => { const px = xa + (xb - xa) * m / 14.5; g.textAlign = m === 0 ? 'left' : m === 14.5 ? 'right' : 'center'; g.fillText(m === 14.5 ? '14:30' : `${m}'`, px, Y(1.55)); });
  g.textAlign = 'left'; g.globalAlpha = 1;
}

// ---------------------------------------------------------------- C · five rings
function ringBreath(g, c, R, k, p) {
  const B = DATA.breath, n = B.scores.length;
  B.scores.forEach((s, i) => {
    const q = clamp01(p * (n + 1) - i); if (q <= 0) return;
    g.strokeStyle = rgb(inkOf(k), 0.25 + 0.7 * s); g.lineWidth = 1.5 + 6 * s;
    g.beginPath(); g.arc(c[0], c[1], R * (0.28 + 0.72 * (i + 1) / n), -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * ease(q)); g.stroke();
  });
}
function ringHeart(g, c, R, k, p) {
  const Hd = DATA.heart, N = Hd.bpm.length, lo = 60, hi = 90;
  const sm = smoothArr(Hd.bpm, 8);
  const pts = sm.map((v, i) => { const th = -Math.PI / 2 + 2 * Math.PI * i / N, rr = R * (0.45 + 0.55 * (v - lo) / (hi - lo)); return [c[0] + rr * Math.cos(th), c[1] + rr * Math.sin(th)]; });
  g.strokeStyle = 'rgba(70,80,105,0.12)'; g.lineWidth = 1.5; g.beginPath(); g.arc(c[0], c[1], R * (0.45 + 0.55 * (Hd.end - lo) / (hi - lo)), 0, Math.PI * 2); g.stroke();
  g.strokeStyle = rgb(fillOf(k), 0.55); g.lineWidth = 9; strokePath(g, pts, p);
  g.strokeStyle = rgb(inkOf(k), 0.9); g.lineWidth = 2.6; strokePath(g, pts, p);
  if (p > 0.98) { const e = pts[pts.length - 1]; g.fillStyle = rgb(inkOf(k), 1); g.beginPath(); g.arc(e[0], e[1], 6, 0, Math.PI * 2); g.fill(); }
}
function ringCalm(g, c, R, k, p) {
  const C = DATA.calm, N = C.level.length;
  for (let i = 0; i < N; i += 2) {
    if (i / N > p) break;
    const th = -Math.PI / 2 + 2 * Math.PI * i / N, v = C.level[i];
    g.strokeStyle = rgb(v > 0.62 ? inkOf(k) : fillOf(k), 0.35 + 0.6 * v); g.lineWidth = 3.2;
    g.beginPath(); g.moveTo(c[0] + R * 0.3 * Math.cos(th), c[1] + R * 0.3 * Math.sin(th)); g.lineTo(c[0] + R * (0.3 + 0.7 * v) * Math.cos(th), c[1] + R * (0.3 + 0.7 * v) * Math.sin(th)); g.stroke();
  }
}
function ringMelody(g, c, R, k, p, play) {
  // the hang seen from above: the ding at the centre, the eight tone fields around (the order of BP_Harp_SC: low to high, zigzag)
  const at = i => { if (i === 0) return c; const th = -Math.PI / 2 + Math.PI * 2 * [0, 0, 4, 1, 5, 2, 6, 3, 7][i] / 8; return [c[0] + R * 0.72 * Math.cos(th), c[1] + R * 0.72 * Math.sin(th)]; };
  for (let i = 0; i < 9; i++) { const q = at(i); g.strokeStyle = 'rgba(70,80,105,0.16)'; g.lineWidth = 1.6; g.beginPath(); g.arc(q[0], q[1], i === 0 ? R * 0.2 : R * 0.15, 0, Math.PI * 2); g.stroke(); }
  const M = DATA.melody, pos = M.notes.map(n => at(n.k));
  g.strokeStyle = rgb(fillOf(k), 0.8); g.lineWidth = 2.2; strokePath(g, pos, clamp01(p * 1.1));
  M.notes.forEach((nt, i) => {
    if (i / 8 > p) return;
    const glow = play >= 0 ? Math.max(0, 1 - Math.abs(play - i) * 1.6) : 0, r = (5 + 6 * nt.v) * (1 + 0.5 * glow);
    if (glow > 0) { g.fillStyle = rgb(fillOf(k), 0.45 * glow); g.beginPath(); g.arc(pos[i][0], pos[i][1], r * 2.6, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = rgb(inkOf(k), 1); g.beginPath(); g.arc(pos[i][0], pos[i][1], r, 0, Math.PI * 2); g.fill();
  });
}
function layoutC(g, S) {
  header(g, S);
  const xa = X(-5.3), xb = X(5.3), cw = (xb - xa) / 5, V = values(), R = 0.78 * PXCM, cy = Y(0.42);
  for (let k = 0; k < 5; k++) {
    const r = S.rev[k]; if (r <= 0) continue;
    const cx = xa + cw * (k + 0.5), p = clamp01((r - 0.05) / 0.8), a = ease(r * 2.5);
    g.globalAlpha = a * dimOf(S, k);
    g.strokeStyle = HAIR; g.lineWidth = 2; g.beginPath(); g.arc(cx, cy, R * 1.12, 0, Math.PI * 2); g.stroke();
    g.globalAlpha = dimOf(S, k);
    if (k === 0) ringBreath(g, [cx, cy], R, k, p);
    if (k === 1) ringHeart(g, [cx, cy], R, k, p);
    if (k === 2) ringCalm(g, [cx, cy], R, k, p);
    if (k === 3) ringMelody(g, [cx, cy], R, k, p, S.play);
    if (k === 4) { g.save(); g.beginPath(); g.arc(cx, cy, R * 1.05, 0, Math.PI * 2); g.clip(); gDrawing(g, { x: cx - R, y: cy - R, w: 2 * R, h: 2 * R }, k, p, { top: true }); g.restore(); }
    g.globalAlpha = a * dimOf(S, k);
    g.fillStyle = rgb(inkOf(k), 1); g.font = `24px ${TITLE}`; spaced(g, STAGES[k].toUpperCase(), cx, Y(-0.82), 0.16, 'center');
    const v = V[k];
    g.fillStyle = INK; g.font = `60px ${TITLE}`; spaced(g, countUp(v.v, clamp01(r * 1.4), v.dec), cx, Y(-1.42), 0.02, 'center');
    g.font = `300 25px ${BODY}`; g.fillStyle = INK2; g.textAlign = 'center'; g.fillText(v.unit, cx, Y(-1.78)); g.fillText(v.cap, cx, Y(-2.1)); g.textAlign = 'left';
    g.globalAlpha = 1;
  }
}

const LAYOUTS = { R: layoutR, A: layoutA, B: layoutB, C: layoutC };
// S: { layout, head 0..1, rev: [5 × 0..1], hl: −1 | stage, play: −1 | note (float) } → draws on a transparent canvas
export function drawPanel(cv, S) {
  const g = cv.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
  g.textBaseline = 'alphabetic'; g.lineCap = 'round';
  (LAYOUTS[S.layout] || layoutR)(g, S);
  if (S.guides) {                                            // the window's edge (to design inside it)
    g.strokeStyle = 'rgba(255,0,80,0.5)'; g.lineWidth = 2; g.beginPath();
    for (let i = 0; i <= 60; i++) { const y = WIN.y0 + (WIN.y1 - WIN.y0) * i / 60; g.lineTo(X(-edge(y)), Y(y)); } g.stroke();
    g.beginPath(); for (let i = 0; i <= 60; i++) { const y = WIN.y0 + (WIN.y1 - WIN.y0) * i / 60; g.lineTo(X(edge(y)), Y(y)); } g.stroke();
  }
}
// which stage is under a point of the window (cm), for the hover
export function stageAt(layout, xcm, ycm) {
  if (Math.abs(ycm) > 2.6 || Math.abs(xcm) > edge(ycm)) return -1;
  if (layout === 'R' || !layout) { const k = Math.floor((1.98 - ycm) / ((1.98 + 2.58) / 5)); return k >= 0 && k < 5 ? k : -1; }
  if (layout === 'B') {
    const dur = [3.2, 3.6, 3.0, 2.6, 2.6], T = dur.reduce((a, b) => a + b, 0), gap = 0.34, w = 10.7 - 4 * gap;
    let x = -5.35; for (let k = 0; k < 5; k++) { const ww = w * dur[k] / T; if (xcm < x + ww + gap / 2) return k; x += ww + gap; } return 4;
  }
  return Math.max(0, Math.min(4, Math.floor((xcm + 5.3) / 2.12)));
}
