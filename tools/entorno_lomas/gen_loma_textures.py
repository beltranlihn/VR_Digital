# -*- coding: utf-8 -*-
"""gen_loma_textures.py - texturas procedurales del Entorno Lomas (2026-11-21). Todo periodico (ruido por FFT), 1024 x 1024, RGBA, lineal.

T_LomaDetail_SC:  R = hebra / estria (ruido anisotropo: largo en V, fino en U)
                  G = vetas (sin de una coordenada V deformada por ruido fractal, numero entero de ciclos), lineas finas
                  B = manchas y mechones (ruido de varias octavas)
                  A = derivada de las vetas a traves de la veta (d/dV), centrada en 0,5
T_LomaSky_SC:     R = cirros (estrias a lo largo de X, umbral suave) . G = cumulos (manchas con umbral)
                  BA = normal de las ondas del agua (gradiente de un campo de ondas direccionales), centrada en 0,5

Uso: python gen_loma_textures.py [sufijo]  -> Saved/ClaudeScripts/EntornoLomas/T_LomaDetail_SC<sufijo>.png, T_LomaSky_SC<sufijo>.png
(una textura que cambia se importa con nombre nuevo: gotcha 649)
"""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = 1024
RAIZ = Path(os.path.dirname(os.path.abspath(__file__))).parent.parent
SAL = RAIZ / "VR_Test" / "Saved" / "ClaudeScripts" / "EntornoLomas"
rng = np.random.default_rng(20261121)
f = np.fft.fftfreq(N) * N
FX, FY = np.meshgrid(f, f, indexing="xy")   # FX: frecuencia en U (columnas), FY: en V (filas)


def filt(amp):
    w = rng.standard_normal((N, N))
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * amp))
    out -= out.mean()
    return out / (out.std() + 1e-12)


def norm01(x, lo=0.02, hi=0.98):
    a, b = np.quantile(x, lo), np.quantile(x, hi)
    return np.clip((x - a) / (b - a), 0, 1)


def gauss(su, sv):
    return np.exp(-0.5 * ((FX / su) ** 2 + (FY / sv) ** 2))


def fractal(octs, base, gain=0.55):
    out, a = 0.0, 1.0
    for o in range(octs):
        fr = base * 2 ** o
        out = out + a * filt(np.exp(-0.5 * ((np.hypot(FX, FY) - fr) / (0.5 * fr)) ** 2))
        a *= gain
    return out


def detail():
    # R: hebras. Largas en V (fy chica), finas en U (fx grande) + un poco de variacion de grosor.
    fib = filt(gauss(220.0, 10.0)) + 0.35 * filt(gauss(90.0, 4.0))
    R = norm01(fib)
    # G: vetas. V deformada por ruido fractal (periodico) -> 24 ciclos enteros a lo alto.
    v = np.arange(N)[:, None] / N
    warp = 0.022 * fractal(3, 1.5) + 0.004 * fractal(3, 10.0)
    ph = 24.0 * (v + warp)
    s = 0.5 + 0.5 * np.cos(2 * np.pi * ph)
    lines = s ** 10 + 0.35 * (0.5 + 0.5 * np.cos(2 * np.pi * ph * 3.0 + 1.3)) ** 12
    lines *= 0.75 + 0.25 * norm01(fractal(3, 6.0))
    G = norm01(lines, 0.0, 0.995)
    # A: derivada de las vetas a lo largo de V (periodica, por diferencias centradas)
    dG = (np.roll(G, -1, axis=0) - np.roll(G, 1, axis=0)) * 0.5
    A = np.clip(0.5 + dG / (4.0 * np.std(dG) + 1e-9) * 0.5, 0, 1)
    # B: manchas y mechones
    B = norm01(0.7 * fractal(4, 4.0, 0.6) + 0.3 * filt(gauss(40.0, 40.0)))
    return np.stack([R, G, B, A], -1)


def sky():
    # cirros: velos largos y escasos (v2: menos estrias y mas grandes; la v1 parecia "salto al hiperespacio" por la perspectiva)
    cir = filt(gauss(2.5, 9.0)) + 0.5 * filt(gauss(6.0, 22.0))      # estrias suaves a lo largo de U (viento en X)
    cir = norm01(cir) * (0.35 + 0.65 * norm01(filt(gauss(2.0, 2.0))))  # grandes huecos sin nubes
    R = np.clip((cir - 0.40) / 0.5, 0, 1) ** 1.5
    cum = norm01(fractal(4, 3.0, 0.5))
    Gc = np.clip((cum - 0.58) / 0.3, 0, 1) ** 1.3
    # ondas: suma de ondas direccionales con numero entero de ciclos + ruido fino; normal = gradiente
    x = np.arange(N)[None, :] / N
    y = np.arange(N)[:, None] / N
    h = (np.sin(2 * np.pi * (9 * x + 5 * y)) + 0.7 * np.sin(2 * np.pi * (-6 * x + 11 * y) + 1.1)
         + 0.5 * np.sin(2 * np.pi * (14 * x - 3 * y) + 2.3) + 0.8 * fractal(3, 18.0, 0.5))
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    sc = 0.5 / (3.0 * max(gx.std(), gy.std()))
    Bc = np.clip(0.5 + gx * sc, 0, 1)
    Ac = np.clip(0.5 + gy * sc, 0, 1)
    return np.stack([R, Gc, Bc, Ac], -1)


if __name__ == "__main__":
    suf = sys.argv[1] if len(sys.argv) > 1 else ""
    os.makedirs(SAL, exist_ok=True)
    for name, arr in (("T_LomaDetail_SC", detail()), ("T_LomaSky_SC", sky())):
        p = SAL / (name + suf + ".png")
        Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA").save(p)
        print(p, [round(float(arr[..., i].mean()), 3) for i in range(4)])
