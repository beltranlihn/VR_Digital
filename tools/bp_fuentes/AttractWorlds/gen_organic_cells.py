# -*- coding: utf-8 -*-
"""gen_organic_cells.py (2026-11-18) - T_AttractOrganic_SC: la trama del piso de Attracting, ORGANICA.

Beltran: "ahora es como un voronoi bastante similar uno con otro; probemos formas mas organicas, algunas mas grandes, otras
mas pequenas". Mismo formato que T_SaltCells_SC (gen_salt_cells.py de la skill) para no tocar el material:
R = distancia al BORDE de la celda en px / 64 (64 px = media celda de la textura vieja: 1024 px, 8 celdas), recortada a 1;
PERIODICA (se repite sin costura). Lo que cambia:
  - Voronoi PONDERADO MULTIPLICATIVO: cada semilla tiene un peso; la celda crece con el peso y el borde entre dos celdas
    de distinto peso es un ARCO (no recta). Pesos lognormales -> unas pocas grandes, muchas chicas.
  - Semillas por "dardos" con radio proporcional al peso (las grandes no se pisan con chicas pegadas).
  - Ondulacion suave del dominio (senos de frecuencia entera = periodica) -> bordes que respiran.
Uso: python gen_organic_cells.py [semilla]  ->  VR_Test/Saved/ClaudeScripts/T_AttractOrganic_SC.png (+ _preview.png)
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.abspath(os.path.join(AQUI, "..", "T_AttractOrganic_SC.png"))
RES = 1024
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 11
N_TRY = 6000          # dardos
SIGMA = 0.55          # dispersion lognormal del peso (tamano)
R0 = 0.125            # radio de exclusion base (fraccion de la textura) para peso 1
WARP = 0.018          # amplitud de la ondulacion (fraccion de la textura)


def main():
    rng = np.random.default_rng(SEED)
    pts, ws = [], []
    for _ in range(N_TRY):
        p = rng.random(2)
        w = float(np.exp(rng.normal(0.0, SIGMA)))
        ok = True
        for q, wq in zip(pts, ws):
            d = p - q
            d -= np.round(d)
            if np.hypot(*d) < R0 * 0.5 * (w + wq):
                ok = False
                break
        if ok:
            pts.append(p)
            ws.append(w)
    pts = np.array(pts)
    ws = np.array(ws)
    u = (np.arange(RES) + 0.5) / RES
    X, Y = np.meshgrid(u, u)
    # ondulacion periodica del dominio
    wx = np.zeros_like(X)
    wy = np.zeros_like(X)
    for k, (fx, fy, ph) in enumerate([(2, 1, 0.3), (1, 3, 1.7), (3, 2, 4.1), (5, 4, 2.2)]):
        a = WARP / (1.0 + 0.6 * k)
        wx += a * np.sin(2 * np.pi * (fx * X + fy * Y) + ph)
        wy += a * np.sin(2 * np.pi * (fy * X - fx * Y) + ph * 1.3)
    Xw = X + wx
    Yw = Y + wy
    best = np.full(X.shape, 1e9)
    lab = np.zeros(X.shape, np.int32)
    for i, (p, w) in enumerate(zip(pts, ws)):
        dx = Xw - p[0]
        dy = Yw - p[1]
        dx -= np.round(dx)
        dy -= np.round(dy)
        d = np.sqrt(dx * dx + dy * dy) / w
        m = d < best
        best = np.where(m, d, best)
        lab = np.where(m, i, lab)
    edge = (lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))
    big = np.tile(~edge, (3, 3))
    dist = ndimage.distance_transform_edt(big)[RES:2 * RES, RES:2 * RES]
    val = np.clip(dist / 64.0, 0.0, 1.0)
    Image.fromarray(np.round(val * 255).astype(np.uint8), mode="L").save(SALIDA)
    # vista previa: la linea fina como la dibuja el material (2 x 2 repeticiones)
    line = np.clip(1.0 - (val - 0.012) / 0.02, 0.0, 1.0)
    prev = np.tile(line, (2, 2))
    Image.fromarray(np.round(255 - prev * 200).astype(np.uint8), mode="L").resize((1024, 1024)).save(
        SALIDA.replace(".png", "_preview.png"))
    areas = np.bincount(lab.ravel(), minlength=len(pts)) / float(RES * RES)
    print("escrito %s  celdas=%d  area min %.4f  mediana %.4f  max %.4f  (relacion %.1f)"
          % (SALIDA, len(pts), areas.min(), np.median(areas), areas.max(), areas.max() / max(areas.min(), 1e-9)))


if __name__ == "__main__":
    main()
