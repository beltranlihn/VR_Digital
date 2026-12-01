import numpy as np, wave, os, sys
# make_mind_sounds_v2.py (2026-11-16) - dos sonidos sintetizados para las tres versiones de Mind:
#  SND_MindBead: la cuenta de vidrio de cada paquete de energia que llega a la ameba (corta, suave, 0,45 s).
#  SND_MindNote: la nota de una amebita que despierta (La linterna), campana suave de 3 s. El director la transpone
#                con PitchMultiplier por una escala pentatonica.
SR = 48000
def env(n, a, d):
    t = np.arange(n) / SR
    e = np.minimum(t / a, 1.0) * np.exp(-t / d)
    return e
def bell(f, dur, parts, a, d, gain):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for r, g, dd in parts:
        y += g * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * dd))
    y *= np.minimum(t / a, 1.0)
    fade = np.ones(n); m = int(0.05 * SR); fade[-m:] = np.linspace(1, 0, m)
    y *= fade
    return gain * y / np.max(np.abs(y))
def write(path, y):
    y16 = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y16.tobytes())
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
# A5 = 880 Hz; parciales de vidrio (inarmonicos, los altos mueren rapido)
write(os.path.join(out, 'SND_MindBead.wav'), bell(880.0, 0.45, [(1, 1, 1), (2.76, 0.35, 0.45), (5.4, 0.12, 0.25)], 0.004, 0.11, 0.55))
# C5 = 523,25 Hz; campana suave con un poco de batido
write(os.path.join(out, 'SND_MindNote.wav'), bell(523.25, 3.2, [(1, 1, 1), (1.003, 0.6, 1), (2.0, 0.3, 0.6), (3.01, 0.12, 0.35), (4.2, 0.05, 0.2)], 0.012, 0.9, 0.6))
print('ok')
