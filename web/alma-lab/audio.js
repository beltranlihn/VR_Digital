// audio.js — voice, effects and the analysis that drives Alma.
// Voice chain:  source → voGain → analyserVO → master      (what she says)
// Effects:      source → slotGain → sfxBus → analyserSFX → master
// Features per frame: env (Unreal-style envelope with the BP curve 1-e^(-g·√x)), 3 bands, syllable onsets,
// a 64-sample history of env (for proposal C) and the effects envelope.

export class AudioEngine {
  constructor() {
    this.ctx = null;
    this.lib = new Map();       // id → { id, name, url, text, dur, buffer?, kind }
    this.voSrc = null; this.voGainNode = null; this.voItem = null; this.voStart = 0;
    this.onVOEnd = null;
    this.f = { env: 0, low: 0, mid: 0, high: 0, onset: 0, sfxEnv: 0, raw: 0, fast: 0, slow: 0, b: [0, 0, 0, 0, 0] };
    this.lastOnset = -1; this.onsetEvents = [];
    this.hist = new Float32Array(64); this.histAcc = 0;
    this.presenceSrc = null; this.presenceGain = null;
  }

  ensure() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const ctx = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    this.master = ctx.createGain(); this.master.connect(ctx.destination);
    this.anVO = ctx.createAnalyser(); this.anVO.fftSize = 2048; this.anVO.smoothingTimeConstant = 0;
    this.anVO.connect(this.master);
    this.voBus = ctx.createGain(); this.voBus.connect(this.anVO);
    this.anSFX = ctx.createAnalyser(); this.anSFX.fftSize = 1024; this.anSFX.smoothingTimeConstant = 0;
    this.anSFX.connect(this.master);
    this.sfxBus = ctx.createGain(); this.sfxBus.connect(this.anSFX);
    this.td = new Float32Array(this.anVO.fftSize);
    this.fd = new Float32Array(this.anVO.frequencyBinCount);
    this.tdS = new Float32Array(this.anSFX.fftSize);
    if (this._G) this.setLevels(this._G);
  }

  setLevels(G) {
    this._G = G;
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    this.master.gain.setTargetAtTime(G.master, t, 0.03);
    this.voBus.gain.setTargetAtTime(G.voVol, t, 0.03);
    this.sfxBus.gain.setTargetAtTime(G.sfxVol, t, 0.03);
    if (this.presenceGain) this.presenceGain.gain.setTargetAtTime(this.presenceTarget * G.presenceVol, t, 0.4);
  }

  addLibrary(manifest) {
    for (const v of manifest.vo || []) this.lib.set(v.id, { ...v, kind: 'vo' });
    for (const v of manifest.vo_original || []) this.lib.set(v.id, { ...v, kind: 'vo' });
    for (const v of manifest.sfx || []) this.lib.set(v.id, { ...v, kind: 'sfx' });
  }

  async addFile(file, kind) {
    this.ensure();
    const buf = await this.ctx.decodeAudioData(await file.arrayBuffer());
    const id = 'upload:' + file.name;
    this.lib.set(id, { id, name: '⇪ ' + file.name, url: null, text: '', dur: +buf.duration.toFixed(2), buffer: buf, kind });
    return id;
  }

  async buffer(id) {
    const it = this.lib.get(id);
    if (!it) throw new Error('audio not found: ' + id);
    if (it.buffer) return it.buffer;
    if (!it._loading) {
      it._loading = fetch(encodeURI(it.url)).then(r => { if (!r.ok) throw new Error(r.status + ' ' + it.url); return r.arrayBuffer(); })
        .then(b => this.ctx.decodeAudioData(b)).then(b => { it.buffer = b; it.dur = +b.duration.toFixed(2); return b; });
    }
    return it._loading;
  }

  // ---- voice ----
  async playVO(id, { loop = false } = {}) {
    this.ensure();
    this.stopVO(0.25);
    const buf = await this.buffer(id);
    const src = this.ctx.createBufferSource(); src.buffer = buf; src.loop = loop;
    const g = this.ctx.createGain(); g.gain.value = 1;
    src.connect(g); g.connect(this.voBus);
    src.start();
    this.voSrc = src; this.voGainNode = g; this.voItem = this.lib.get(id); this.voStart = this.ctx.currentTime;
    src.onended = () => { if (this.voSrc === src) { this.voSrc = null; this.voItem = null; if (this.onVOEnd) this.onVOEnd(); } };
    return buf.duration;
  }
  stopVO(fade = 0.3) {   // like BP_Alma_SC.StopSpeaking: the voice leaves in a fade
    if (!this.voSrc) return;
    const src = this.voSrc, g = this.voGainNode, t = this.ctx.currentTime;
    this.voSrc = null; this.voItem = null;
    g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + fade);
    src.onended = null;
    try { src.stop(t + fade + 0.02); } catch (e) { /* already stopped */ }
  }
  get speaking() { return !!this.voSrc; }

  // ---- effects ----
  async playSFX(id, vol = 1, delay = 0, rate = 1) {
    if (!id) return;
    this.ensure();
    let buf; try { buf = await this.buffer(id); } catch (e) { console.warn(e); return; }
    const src = this.ctx.createBufferSource(); src.buffer = buf; src.playbackRate.value = rate;
    const g = this.ctx.createGain(); g.gain.value = vol;
    src.connect(g); g.connect(this.sfxBus);
    src.start(this.ctx.currentTime + Math.max(0, delay));
  }

  async setPresence(on, id, G) {
    if (!on && !this.presenceSrc) { this.presenceTarget = 0; return; }
    this.ensure();
    this.presenceTarget = on ? 1 : 0;
    if (on && (!this.presenceSrc || this.presenceId !== id)) {
      if (this.presenceSrc) { try { this.presenceSrc.stop(); } catch (e) { } }
      let buf; try { buf = await this.buffer(id); } catch (e) { return; }
      const src = this.ctx.createBufferSource(); src.buffer = buf; src.loop = true;
      this.presenceGain = this.presenceGain || this.ctx.createGain();
      this.presenceGain.gain.value = 0;
      src.connect(this.presenceGain); this.presenceGain.connect(this.master);
      src.start(); this.presenceSrc = src; this.presenceId = id;
    }
    this.setLevels(G);
  }

  // ---- analysis ----
  update(dt, G) {
    const f = this.f;
    if (!this.ctx) return f;
    dt = Math.min(dt, 1 / 20);
    // voice RMS
    this.anVO.getFloatTimeDomainData(this.td);
    let s = 0; for (let i = 0; i < this.td.length; i++) s += this.td[i] * this.td[i];
    const rms = Math.sqrt(s / this.td.length);
    // the BP curve: soft knee and a ceiling, never above 1
    const target = 1 - Math.exp(-G.gain * Math.sqrt(rms));
    f.raw = target;
    const fol = (cur, tgt, a, r) => cur + (tgt - cur) * (1 - Math.exp(-dt / (tgt > cur ? a : r)));
    f.env = fol(f.env, target, G.attack, G.release);
    // syllables: fast vs slow follower of the same curve
    f.fast = fol(f.fast, target, 0.008, 0.06);
    f.slow = fol(f.slow, target, 0.16, 0.3);
    const now = this.ctx.currentTime;
    const rise = f.fast - f.slow;
    if (rise > G.onsetThresh && now - this.lastOnset > G.onsetGap && f.fast > 0.12) {
      this.lastOnset = now;
      const strength = Math.min(1, 0.35 + rise * 3);
      this.onsetEvents.push(strength);
      f.onset = Math.max(f.onset, strength);
    }
    f.onset *= Math.exp(-dt / 0.16);
    // bands (dB → 0..1)
    this.anVO.getFloatFrequencyData(this.fd);
    const sr = this.ctx.sampleRate, bin = sr / this.anVO.fftSize;
    const band = (lo, hi) => {
      const a = Math.max(1, Math.floor(lo / bin)), b = Math.min(this.fd.length - 1, Math.ceil(hi / bin));
      let p = 0; for (let i = a; i <= b; i++) p += Math.pow(10, this.fd[i] / 10);
      const db = 10 * Math.log10(p / (b - a + 1) + 1e-12);
      return Math.min(1, Math.max(0, (db + 78) / 46));
    };
    const live = this.speaking ? 1 : 0.0;
    f.low = fol(f.low, band(80, 300) * G.lowGain * (rms > 1e-4 ? 1 : live), 0.03, 0.22);
    f.mid = fol(f.mid, band(300, 2000) * G.midGain * (rms > 1e-4 ? 1 : live), 0.03, 0.22);
    f.high = fol(f.high, band(2000, 8000) * G.highGain * (rms > 1e-4 ? 1 : live), 0.02, 0.15);
    // five bands for the speaking sign (dots / lines / bars / ring)
    const B5 = [[90, 250, G.lowGain], [250, 600, G.lowGain], [600, 1400, G.midGain], [1400, 3200, G.midGain], [3200, 8000, G.highGain]];
    for (let k = 0; k < 5; k++) f.b[k] = fol(f.b[k], band(B5[k][0], B5[k][1]) * B5[k][2] * (rms > 1e-4 ? 1 : 0), 0.025, 0.16);
    // effects envelope
    this.anSFX.getFloatTimeDomainData(this.tdS);
    s = 0; for (let i = 0; i < this.tdS.length; i++) s += this.tdS[i] * this.tdS[i];
    f.sfxEnv = fol(f.sfxEnv, 1 - Math.exp(-3 * Math.sqrt(Math.sqrt(s / this.tdS.length))), 0.03, 0.25);
    // env history at 32 Hz (2 s)
    this.histAcc += dt;
    while (this.histAcc >= 1 / 32) {
      this.histAcc -= 1 / 32;
      this.hist.copyWithin(1, 0, 63);
      this.hist[0] = f.env;
    }
    return f;
  }

  takeOnsets() { const e = this.onsetEvents; this.onsetEvents = []; return e; }
}
