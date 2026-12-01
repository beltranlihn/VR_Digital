# gen_grano.py - Entorno Elegante (plan §4.8): T_ElegGrano_SC.png, 512 x 512. R = grano fino, G = moteado medio (otra semilla).
# Ruido blanco pasado por un pasa altos en frecuencia (sin manchas grandes) y repetible sin costura (se filtra con FFT).
# Media 0,5, desvio ~0,16 (el material lo escala con GrainAmt). Uso: python gen_grano.py [salida.png]
import sys
import numpy as np
from PIL import Image
N = 512
out = sys.argv[1] if len(sys.argv) > 1 else "out/T_ElegGrano_SC.png"
fx = np.fft.fftfreq(N)[:, None]; fy = np.fft.fftfreq(N)[None, :]
f = np.sqrt(fx * fx + fy * fy)
def canal(seed, f0):
    w = np.random.default_rng(seed).standard_normal((N, N))
    hp = 1.0 - np.exp(-(f / f0) ** 2)                 # pasa altos suave: corta lo de menos de ~1/f0 texeles
    a = np.real(np.fft.ifft2(np.fft.fft2(w) * hp))
    a = a / a.std() * 0.16 + 0.5
    return np.clip(a, 0.0, 1.0)
R = canal(7, 0.08); G = canal(19, 0.05)
img = np.stack([R, G, np.full_like(R, 0.5)], -1)
Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(out)
print(out, "R std %.3f G std %.3f" % (R.std(), G.std()))
