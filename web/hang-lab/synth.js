// synth.js — a handpan voice made of sines (no samples): the note, its octave and its compound fifth (how a
// handpan is tuned), a slow beating pair for shimmer, a soft touch noise, and a generated room.
// In Unreal this is the same as BP_Harp_SC's synths; here it only has to sound like a hang.

export class HangSynth {
  constructor() { this.ctx = null; }
  ensure() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const ctx = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    this.master = ctx.createGain();
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -16; comp.ratio.value = 3; comp.attack.value = 0.004; comp.release.value = 0.3;
    this.master.connect(comp).connect(ctx.destination);
    // the skin listens to what it plays: level, lows and highs of the real output
    this.an = ctx.createAnalyser(); this.an.fftSize = 1024; this.an.smoothingTimeConstant = 0.5;
    comp.connect(this.an);
    this.td = new Float32Array(this.an.fftSize); this.fd = new Uint8Array(this.an.frequencyBinCount);
    this.bus = ctx.createGain();
    this.dry = ctx.createGain(); this.wet = ctx.createGain();
    this.verb = ctx.createConvolver(); this.verb.buffer = room(ctx, 3.4);
    this.bus.connect(this.dry).connect(this.master);
    this.bus.connect(this.verb).connect(this.wet).connect(this.master);
    const n = ctx.sampleRate * 0.25, nb = ctx.createBuffer(1, n, ctx.sampleRate), d = nb.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    this.noise = nb;
  }
  levels() {
    if (!this.an) return [0, 0, 0];
    this.an.getFloatTimeDomainData(this.td);
    let s = 0; for (let i = 0; i < this.td.length; i++) s += this.td[i] * this.td[i];
    const rms = Math.sqrt(s / this.td.length);
    this.an.getByteFrequencyData(this.fd);
    const hz = this.ctx.sampleRate / this.an.fftSize, band = (a, b) => {
      let m = 0, n = 0; for (let i = Math.max(1, Math.floor(a / hz)); i <= Math.floor(b / hz); i++) { m += this.fd[i]; n++; }
      return n ? m / n / 255 : 0;
    };
    return [Math.min(1, rms * 4), band(60, 330), Math.min(1, band(1500, 6000) * 1.6)];
  }
  set(P) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    this.master.gain.setTargetAtTime(P.volume, t, 0.05);
    this.wet.gain.setTargetAtTime(P.reverb * 0.9, t, 0.05);
    this.dry.gain.setTargetAtTime(1 - P.reverb * 0.35, t, 0.05);
  }
  note(freq, vel, pan, P) {
    if (!this.ctx) return;
    const ctx = this.ctx, t = ctx.currentTime + 0.004;
    const out = ctx.createStereoPanner(); out.pan.value = Math.max(-1, Math.min(1, pan));
    out.connect(this.bus);
    const dec = P.decay * Math.pow(freq / 220, -0.4);
    const parts = [[1, 1.0, 1.0, 0.008], [1.0021, 0.24, 0.9, 0.01], [2, 0.36 * P.bright, 0.55, 0.004], [3, 0.13 * P.bright, 0.33, 0.003],
      [4.97, 0.03 * P.bright, 0.14, 0.002]];
    let end = t;
    for (const [m, a, dk, at] of parts) {
      if (a <= 0 || freq * m > 16000) continue;
      const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = freq * m;
      const g = ctx.createGain(); g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(a * vel * 0.2, t + at);
      g.gain.setTargetAtTime(0, t + at, dec * dk / 4);
      o.connect(g).connect(out);
      const stop = t + dec * dk * 2.2 + 0.1;
      o.start(t); o.stop(stop); end = Math.max(end, stop);
    }
    if (P.attack > 0) {
      const s = ctx.createBufferSource(); s.buffer = this.noise;
      const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = Math.min(freq * 3.1, 6000); bp.Q.value = 1.4;
      const g = ctx.createGain(); g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(0.09 * P.attack * vel, t + 0.002);
      g.gain.setTargetAtTime(0, t + 0.002, 0.012);
      s.connect(bp).connect(g).connect(out);
      s.start(t); s.stop(t + 0.2);
    }
    setTimeout(() => out.disconnect(), (end - ctx.currentTime + 0.5) * 1000);
  }
}

function room(ctx, secs) {
  const n = Math.floor(ctx.sampleRate * secs), b = ctx.createBuffer(2, n, ctx.sampleRate);
  const pre = Math.floor(ctx.sampleRate * 0.014);
  for (let ch = 0; ch < 2; ch++) {
    const d = b.getChannelData(ch);
    let lp = 0;
    for (let i = pre; i < n; i++) {
      const x = (i - pre) / (n - pre);
      lp += ((Math.random() * 2 - 1) - lp) * (0.55 - 0.4 * x);       // darker as it fades
      d[i] = lp * Math.pow(1 - x, 1.6) * Math.exp(-3.2 * x) * 0.9;
    }
  }
  return b;
}
