import numpy as np, wave, os, sys
# make_drones.py (2026-11-16) - el bordon de Attracting: 3 capas largas (no loop) con fundido de entrada, solo Re-La-Mi (sin
# tercera: sirve para el hexatonico mayor del arpa y para Re Kurd del hang). 22,05 kHz mono. Sintetizado: placeholder.
SR = 22050
def layer(freqs, dur, fade_in, gain, lfo):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    rng = np.random.default_rng(7)
    for f, g in freqs:
        for det in (-0.12, 0.12):
            ph = rng.uniform(0, 6.28)
            y += g * np.sin(2 * np.pi * (f + det) * t + ph)
    am = 0.82 + 0.18 * np.sin(2 * np.pi * lfo * t)
    y *= am
    env = np.minimum(t / fade_in, 1.0) ** 2
    out = np.ones(n); m = int(4 * SR); out[-m:] = np.linspace(1, 0, m)
    y *= env * out
    return gain * y / np.max(np.abs(y))
def write(p, y):
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
d = sys.argv[1]
write(os.path.join(d, 'SND_AttractDrone_A.wav'), layer([(73.42, 1.0), (110.0, 0.6), (146.83, 0.35)], 170, 6, 0.5, 0.05))
write(os.path.join(d, 'SND_AttractDrone_B.wav'), layer([(146.83, 0.6), (220.0, 0.8), (329.63, 0.35)], 130, 8, 0.4, 0.07))
write(os.path.join(d, 'SND_AttractDrone_C.wav'), layer([(440.0, 0.5), (587.33, 0.4), (659.26, 0.35), (880.0, 0.12)], 100, 10, 0.3, 0.11))
print('ok')
