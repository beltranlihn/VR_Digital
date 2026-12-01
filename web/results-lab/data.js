// data.js — a SAMPLE visitor (deterministic): what the Obra measures in each stage, and the drawing of Surrounding.
// In the Obra the numbers come from the stages (BioHub, the breath scores, La corriente's Calm, the hang's last loop,
// the drawing's strokes). This is only to design the results: the lab never pretends it is real data.
let seed = 11;
const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
const gauss = () => { let s = 0; for (let i = 0; i < 4; i++) s += rnd(); return (s - 2) * 0.87; };

export const STAGES = ['Entering', 'Recognizing', 'Loving', 'Attracting', 'Surrounding'];

function breath() {
  // six cycles, each one slower and deeper than the one before (the guided breathing works)
  const scores = [0.46, 0.58, 0.63, 0.72, 0.81, 0.86];
  const periods = [7.2, 8.0, 8.9, 9.6, 10.4, 10.9];
  const sig = []; let t = 0;
  const peaks = [];
  scores.forEach((s, i) => {
    const T = periods[i], n = Math.round(T * 10), inh = 0.42;
    for (let k = 0; k < n; k++) {
      const x = k / n;
      const y = x < inh ? 0.5 - 0.5 * Math.cos(Math.PI * x / inh) : 0.5 + 0.5 * Math.cos(Math.PI * (x - inh) / (1 - inh));
      sig.push({ t: t + k / 10, y: y * (0.45 + 0.55 * s) });
    }
    peaks.push({ t: t + T * inh, y: 0.45 + 0.55 * s, s });
    t += T;
  });
  const dur = t;
  return { scores, periods, sig, peaks, dur, rate: 60 / (dur / scores.length), deepest: scores.length };
}
function heart() {
  // 4 minutes: it settles from 84 to ~68 bpm; the breath rocks it a little (respiratory sinus arrhythmia)
  const N = 240, s = [];
  let n0 = 0;
  for (let i = 0; i < N; i++) {
    const t = i;
    n0 = n0 * 0.86 + gauss() * 0.32;
    const bpm = 84 - 16 * (1 - Math.exp(-t / 85)) + 2.2 * Math.sin(2 * Math.PI * t / 9.6) + n0;
    s.push(bpm);
  }
  const avg = s.reduce((a, b) => a + b, 0) / N;
  const head = s.slice(0, 15).reduce((a, b) => a + b, 0) / 15, tail = s.slice(-30).reduce((a, b) => a + b, 0) / 30;
  return { bpm: s, start: Math.round(head), end: Math.round(tail), avg: Math.round(avg), hrv: 46, dur: N };
}
function calm() {
  // La corriente's Calm (0..1) over Loving: it wanders, dips twice when the mind goes, and settles higher
  const N = 180, s = []; let v = 0.32, w = 0;
  for (let i = 0; i < N; i++) {
    w = w * 0.9 + gauss() * 0.012;
    const target = 0.36 + 0.5 * (1 - Math.exp(-i / 55)) - 0.22 * Math.exp(-(((i - 70) / 9) ** 2)) - 0.16 * Math.exp(-(((i - 128) / 7) ** 2));
    v += (target - v) * 0.08 + w;
    s.push(Math.min(0.98, Math.max(0.04, v)));
  }
  const avg = s.reduce((a, b) => a + b, 0) / N;
  let best = 0, run = 0; for (const x of s) { run = x > 0.62 ? run + 1 : 0; best = Math.max(best, run); }
  return { level: s, avg, pct: Math.round(avg * 100), longest: best, dur: N };
}
// the hang's scale (D Kurd, the one of BP_Harp_SC: the ding + 8 tone fields) and the loop's last 8 notes
export const HANG = [['D3', 146.83], ['A3', 220.0], ['Bb3', 233.08], ['C4', 261.63], ['D4', 293.66], ['E4', 329.63], ['F4', 349.23], ['G4', 392.0], ['A4', 440.0]];
function melody() {
  const idx = [4, 6, 8, 7, 6, 5, 4, 1];
  const vel = [0.9, 0.7, 0.85, 0.6, 0.75, 0.55, 0.8, 1.0];
  const beat = [0, 1, 2, 3, 4, 5, 6, 7.5];
  return { notes: idx.map((k, i) => ({ k, name: HANG[k][0], hz: HANG[k][1], v: vel[i], beat: beat[i] })), bpm: 72, loopBeats: 9 };
}

// ---------------------------------------------------------------- the drawing of Surrounding
// Drawn around the visitor (seated at the origin, eyes ~1.2 m, looking −Z), like the gestures people make there: a big arc
// in front, a spiral rising beside them, a figure-eight, petals around, a ring over the head, flames behind... The four
// colours of the palette ("terrazas"): terracota, ochre, sage, blue. Each stroke: points (m), width (m), colour (linear),
// brush ('ribbon' = the flat Tilt Brush-like ribbon), and when it was drawn (order).
const hexLin = h => [1, 3, 5].map(i => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
export const INK = { terracota: hexLin('#C8735A'), ocre: hexLin('#D6A84E'), salvia: hexLin('#8DB08C'), azul: hexLin('#5E86D6') };
function drawing() {
  const S = [];
  const jit = (p, a) => [p[0] + gauss() * a, p[1] + gauss() * a, p[2] + gauss() * a];
  const add = (pts, w, col) => S.push({ pts, w, col });
  const N = (n, f) => { const o = []; for (let i = 0; i <= n; i++) o.push(f(i / n)); return o; };
  // 1 · the first gesture: a big arc in front, at shoulder height, a little wavy
  add(N(90, u => { const a = -1.1 + 2.3 * u; return [0.95 * Math.sin(a), 1.25 + 0.12 * Math.sin(u * 7.0), -0.95 * Math.cos(a)]; }), 0.032, INK.azul);
  // 2 · a spiral rising on the right
  add(N(160, u => { const a = 0.4 + u * Math.PI * 4.2, r = 0.62 - 0.22 * u; return [0.75 + r * Math.cos(a) * 0.55, 0.55 + 1.5 * u, -0.25 + r * Math.sin(a) * 0.55]; }), 0.022, INK.salvia);
  // 3 · a figure-eight in front, tilted
  add(N(140, u => { const a = u * Math.PI * 2; return [0.5 * Math.sin(a), 1.05 + 0.32 * Math.sin(2 * a), -0.78 - 0.18 * Math.cos(a)]; }), 0.026, INK.terracota);
  // 4 · six petals around, at different heights
  for (let k = 0; k < 6; k++) {
    const c = -1.8 + k * 0.72, h = 0.85 + 0.35 * Math.sin(k * 1.7);
    add(N(44, u => { const a = u * Math.PI * 2, r = 1.15 + 0.16 * Math.sin(a); return [r * Math.sin(c + 0.18 * Math.sin(a)), h + 0.22 * Math.sin(a) * Math.cos(a * 0.5), -r * Math.cos(c + 0.18 * Math.sin(a))]; }), 0.015, k % 2 ? INK.ocre : INK.terracota);
  }
  // 5 · a low wave around the left
  add(N(120, u => { const a = -2.6 + 1.9 * u; return [1.05 * Math.sin(a), 0.6 + 0.08 * Math.sin(u * 22), -1.05 * Math.cos(a)]; }), 0.018, INK.azul);
  // 6 · a ring over the head
  add(N(100, u => { const a = u * Math.PI * 2.05; return [0.5 * Math.cos(a), 2.0 + 0.05 * Math.sin(a * 3), 0.5 * Math.sin(a) - 0.1]; }), 0.012, INK.ocre);
  // 7 · flames behind: short upward strokes, curving
  for (let k = 0; k < 7; k++) {
    const c = Math.PI * (0.62 + 0.11 * k), r = 1.0 + 0.1 * Math.sin(k * 2.1), h0 = 0.45 + 0.1 * (k % 3);
    add(N(36, u => { const a = c + 0.12 * Math.sin(u * 4 + k); return [r * Math.sin(a), h0 + 0.75 * u, -r * Math.cos(a) + 0.06 * Math.sin(u * 6)]; }), 0.014, INK.salvia);
  }
  // 8 · a long line that climbs across, the last gesture
  add(N(130, u => { const a = 1.5 - 3.4 * u; return [1.25 * Math.sin(a), 0.7 + 1.1 * u + 0.1 * Math.sin(u * 9), -1.25 * Math.cos(a)]; }), 0.02, INK.terracota);
  // a little hand tremor on every point, and the length of each stroke
  let total = 0;
  for (const s of S) {
    s.pts = s.pts.map(p => jit(p, 0.004));
    let L = 0; s.len = [0];
    for (let i = 1; i < s.pts.length; i++) { const a = s.pts[i - 1], b = s.pts[i]; L += Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); s.len.push(L); }
    s.L = L; total += L;
  }
  // when each one was drawn (0..1 over the whole drawing, by length, with a pause between strokes)
  let acc = 0; const gap = total * 0.012, T = total + gap * S.length;
  for (const s of S) { s.t0 = acc / T; acc += s.L; s.t1 = acc / T; acc += gap; }
  const cols = Object.entries(INK).map(([k, c]) => ({ name: k, col: c, len: S.filter(s => s.col === c).reduce((a, s) => a + s.L, 0) }));
  return { strokes: S, count: S.length, length: total, cols };
}

export const DATA = { minutes: 14.5, breath: breath(), heart: heart(), calm: calm(), melody: melody(), drawing: drawing() };
