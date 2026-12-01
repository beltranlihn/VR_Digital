// anim.js — Alma's presence: appear / disappear / travel, with squash-stretch, teardrop lag and jiggle.
// One animator drives every viewport (in compare mode the four Almas move together).
// Curves are functions of normalized time x = t / duration, so each one maps to a Timeline / Curve asset in Unreal.

const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const easeInOutCubic = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const easeInOutSine = x => -(Math.cos(Math.PI * x) - 1) / 2;
const easeInCubic = x => x * x * x;
const easeOutCubic = x => 1 - Math.pow(1 - x, 3);
const easeInBack = x => { const c1 = 1.6, c3 = c1 + 1; return c3 * x * x * x - c1 * x * x; };
// damped spring from 0 to 1 (zeta < 1 overshoots)
const spring = (x, zeta, w) => {
  if (x <= 0) return 0;
  const wd = w * Math.sqrt(1 - zeta * zeta);
  return 1 - Math.exp(-zeta * w * x) * (Math.cos(wd * x) + (zeta * w / wd) * Math.sin(wd * x));
};
const lerp3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const len3 = v => Math.hypot(v[0], v[1], v[2]);

export class Animator {
  constructor(point) {
    this.pos = point.pos.slice(); this.pscale = point.scale;
    this.present = false; this.task = null; this.queue = [];
    this.prev = this.pos.slice();
    this.k = 0; this.kv = 0; this.sdir = [0, 1, 0];    // stretch spring
    this.lagA = 0; this.lagV = 0; this.ldir = [0, 0, -1];
    this.out = this.idleOut(0);
    this.onSound = null;   // (slotKey) => void
    this.onDone = null;    // (task) => void
  }
  idleOut(scale) {
    return { pos: this.pos.slice(), scale, excite: 0, flatten: 1, lift: 0, spin: 0, moteMode: 0, moteProg: 0, moteAmt: 0, presence: scale > 0 ? 1 : 0, sdir: this.sdir, k: 0, ldir: this.ldir, lag: 0 };
  }

  appearAt(point, style, dur) {
    if (this.present || this.task) { this.queue.push(() => this.appearAt(point, style, dur)); if (this.present && !this.task) this.disappear(this.lastOut || 'exhale', 0.9); return; }
    this.pos = point.pos.slice(); this.prev = this.pos.slice(); this.pscale = point.scale;
    this.task = { type: 'in', style, t: 0, dur, at: point.pos.slice() };
    this.present = true;
    this.onSound && this.onSound('in:' + style);
  }
  disappear(style, dur) {
    if (!this.present) return;
    if (this.task) { this.queue.push(() => this.disappear(style, dur)); return; }
    this.lastOut = style;
    this.task = { type: 'out', style, t: 0, dur };
    this.onSound && this.onSound('out:' + style);
  }
  moveTo(point, style, dur) {
    if (!this.present) { this.appearAt(point, 'bloom', 1.6); return; }
    if (this.task) { this.queue.push(() => this.moveTo(point, style, dur)); return; }
    this.task = { type: 'move', style, t: 0, dur, from: this.pos.slice(), to: point.pos.slice(), s0: this.pscale, s1: point.scale };
    this.onSound && this.onSound('move:' + style);
  }
  cancel() { this.task = null; this.queue = []; }

  update(dt, P) {
    dt = Math.min(dt, 1 / 20);
    const o = { pos: this.pos.slice(), scale: this.present ? 1 : 0, excite: 0, flatten: 1, lift: 0, spin: 0, moteMode: 0, moteProg: 0, moteAmt: 0, presence: this.present ? 1 : 0 };
    let forceStretch = null;
    const T = this.task;
    if (T) {
      T.t += dt;
      const x = clamp01(T.t / T.dur);
      const ex = P.exciteAmt ?? 1;
      if (T.type === 'in') {
        o.presence = smooth(0, 0.55, x);
        if (T.style === 'bloom') {
          o.scale = Math.max(0, spring(x * 1.0, 0.36, 10.5));
          o.excite = 2.4 * Math.pow(1 - x, 2) * ex;
          o.lift = 0.55 * Math.pow(1 - x, 3);
        } else if (T.style === 'drop') {
          const fall = 0.55;
          if (x < fall) {
            const f = x / fall;
            o.pos[1] = T.at[1] + 0.55 * Math.pow(1 - f, 2);
            o.scale = 0.25 + 0.75 * easeOutCubic(f);
            forceStretch = { dir: [0, 1, 0], k: 0.38 * Math.sin(f * Math.PI * 0.5) };
          } else {
            const g = (x - fall) / (1 - fall);
            o.scale = 1;
            forceStretch = { dir: [0, 1, 0], k: -0.38 * Math.exp(-3.5 * g) * Math.cos(10 * g) };
          }
          o.excite = 1.0 * Math.pow(1 - x, 2) * ex;
          o.lift = 0.3 * Math.pow(1 - x, 2);
        } else if (T.style === 'gather') {
          o.moteMode = 1; o.moteProg = smooth(0, 0.85, x); o.moteAmt = 1 - smooth(0.7, 1, x);
          o.scale = Math.max(0, spring(clamp01((x - 0.42) / 0.58), 0.45, 9));
          o.excite = 1.3 * (1 - x) * ex;
          o.lift = 0.35 * Math.pow(1 - x, 2);
          o.presence = smooth(0.2, 0.9, x);
        } else if (T.style === 'unfold') {
          o.scale = smooth(0, 0.25, x);
          o.flatten = 0.08 + 0.92 * spring(clamp01((x - 0.12) / 0.88), 0.4, 9.5);
          o.excite = 0.9 * Math.pow(1 - x, 2) * ex;
          o.lift = 0.4 * Math.pow(1 - x, 3);
        } else { // linear (current BP)
          o.scale = x; o.presence = x;
        }
        if (x >= 1) this.finish();
      } else if (T.type === 'out') {
        o.presence = 1 - smooth(0.35, 1, x);
        if (T.style === 'exhale') {
          if (x < 0.24) o.scale = 1 + 0.12 * Math.sin((x / 0.24) * Math.PI * 0.5);
          else o.scale = 1.12 * (1 - easeInCubic((x - 0.24) / 0.76));
          o.excite = 0.9 * x * ex;
          o.lift = 0.5 * x * x;
        } else if (T.style === 'implode') {
          o.scale = Math.max(0, 1 - easeInBack(x));
          o.excite = 2.0 * x * ex;
          o.spin = 3.0 * x * x;
          o.lift = 0.3 * x;
        } else if (T.style === 'scatter') {
          o.scale = 1 - smooth(0, 0.75, x);
          o.moteMode = 2; o.moteProg = smooth(0.05, 1, x); o.moteAmt = 1;
          o.excite = 1.1 * x * ex;
          o.lift = 0.4 * x;
        } else if (T.style === 'rise') {
          o.pos[1] += 0.6 * easeInCubic(x);
          o.scale = 1 - smooth(0.2, 1, x);
          forceStretch = { dir: [0, 1, 0], k: 0.9 * Math.sin(Math.min(1, x * 1.2) * Math.PI * 0.5) };
          o.excite = 0.6 * x * ex;
          o.lift = 0.5 * x;
        } else {
          o.scale = 1 - x; o.presence = 1 - x;
        }
        if (x >= 1) { this.present = false; o.scale = 0; o.presence = 0; this.finish(); }
      } else if (T.type === 'move') {
        let p;
        if (T.style === 'arc') {
          p = lerp3(T.from, T.to, easeInOutSine(x));
          p[1] += (P.arcHeight ?? 0.35) * Math.sin(Math.PI * x);
        } else if (T.style === 'fold') {
          if (x < 0.3) { p = T.from.slice(); o.scale = 1 - 0.85 * easeInCubic(x / 0.3); o.excite = 0.8 * (x / 0.3) * ex; }
          else if (x < 0.7) { p = lerp3(T.from, T.to, easeInOutCubic((x - 0.3) / 0.4)); o.scale = 0.15; o.excite = 0.8 * ex; }
          else { p = T.to.slice(); o.scale = 0.15 + 0.85 * spring((x - 0.7) / 0.3, 0.38, 10); o.excite = 0.8 * (1 - (x - 0.7) / 0.3) * ex; }
        } else if (T.style === 'linear') {
          p = lerp3(T.from, T.to, easeInOutCubic(x));
        } else {
          p = lerp3(T.from, T.to, easeInOutCubic(x));
        }
        this.pscale = T.s0 + (T.s1 - T.s0) * easeInOutCubic(x);
        this.pos = p; o.pos = p.slice();
        if (x >= 1) { this.pos = T.to.slice(); this.pscale = T.s1; this.finish(); }
      }
    }
    o.scale *= this.pscale;

    // ---- secondary motion from velocity: stretch spring + teardrop lag (skipped for the "current" styles) ----
    const vel = [(o.pos[0] - this.prev[0]) / dt, (o.pos[1] - this.prev[1]) / dt, (o.pos[2] - this.prev[2]) / dt];
    this.prev = o.pos.slice();
    const sp = len3(vel);
    const plain = T && T.style === 'linear';
    if (sp > 0.05) { this.sdir = vel.map(v => v / sp); this.ldir = this.sdir.slice(); }
    const w = 2 * Math.PI * (P.springFreq ?? 3.2), z = P.springDamp ?? 0.32;
    const kt = plain ? 0 : Math.min(P.stretchMax ?? 0.45, sp * (P.stretchGain ?? 0.35));
    this.kv += (w * w * (kt - this.k) - 2 * z * w * this.kv) * dt; this.k += this.kv * dt;
    const lt = plain ? 0 : Math.min(0.5, sp * (P.lagAmt ?? 0.12));
    this.lagV += (w * w * 0.5 * (lt - this.lagA) - 2 * z * w * 0.7 * this.lagV) * dt; this.lagA += this.lagV * dt;
    if (forceStretch) { o.sdir = forceStretch.dir; o.k = forceStretch.k; }
    else { o.sdir = this.sdir; o.k = this.k; }
    o.ldir = this.ldir; o.lag = Math.max(0, this.lagA);
    this.out = o;
    return o;
  }
  finish() {
    const t = this.task; this.task = null;
    this.onDone && this.onDone(t);
    const next = this.queue.shift(); if (next) next();
  }
}
