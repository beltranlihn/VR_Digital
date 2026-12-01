# -*- coding: utf-8 -*-
"""comps_e4.py - Entorno Elegante, E4 (2026-11-22): composicion "E" = la A elevada tras la primera mirada.

Pedido (coordinador, sobre E2): formas mas altas y curvas, barlovento suave y sotavento tenso, alturas variadas entre capas
para que las siluetas se escalonen; pendiente <= 60 grados; silueta p99 <= 0,05 px. Misma gramatica que boceto_modelo.COMPS:
  e0, (amp, k, fase), oleadas [(centro, ancho, alto, sesgo)], G, a, kg, pg, mw, ml, f, dep, sp
Diferencias con A:
  - oleadas mas altas y mas angostas en las capas medias (2-6): 9-16 grados, 60-95 de ancho -> mas altura por ancho;
  - mw (barlovento, la cara que mira al asiento) bajo, 0,9-1,3: cara suave que se curva hasta el filo; ml (sotavento) alto;
  - valles mas hondos (dep) y f ~0,35-0,45 (barlovento largo): la cara visible es larga y la pendiente queda <= 60;
  - alturas alternadas (alta, media, alta...) para que cada capa asome sobre la de adelante en otro azimut;
  - sol bajo (13 grados) DETRAS a la derecha del asiento (az -135): al frente las caras que miran al asiento quedan en luz
    calida y cada cresta tira una sombra larga sobre el pie de la capa de atras (las capas se separan); atras, contraluz.
Uso: import comps_e4 (registra "E" en boceto_modelo.COMPS y ajusta la densidad de anillos de eleg_model).
"""
import boceto_modelo as BM
import eleg_model as EM

BM.COMPS["E"] = dict(R0=6.0, sun=(-135.0, 13.0), rows=[
    (-12.0, (0.6, 1, 0.6), [(55, 110, 4.5, 0.3)],                         0.00, 0.00, 1, 0.0, 1.0, 1.0, 0.45, 0.30, 0.3),
    (-10.5, (1.0, 1, 2.5), [(-40, 95, 8.0, -0.35), (150, 110, 5.0, 0.2)],  0.56, 0.40, 1, 1.2, 1.0, 1.0, 0.40, 0.45, 2.0),
    (-4.5,  (1.0, 2, 4.4), [(38, 95, 10.5, 0.35), (-125, 90, 6.0, -0.25)], 0.60, 0.40, 2, 0.4, 1.0, 1.3, 0.32, 1.0, 4.0),
    (-1.0,  (0.8, 1, 0.2), [(-55, 95, 14.0, -0.4), (105, 95, 7.0, 0.35)],  0.62, 0.30, 1, 3.0, 1.0, 1.5, 0.26, 1.6, 0.9),
    (2.0,   (0.8, 1, 3.4), [(14, 95, 11.0, 0.35), (-150, 100, 8.0, -0.3)], 0.80, 0.30, 2, 5.0, 1.0, 1.25, 0.36, 2.3, 3.1),
    (4.5,   (0.8, 2, 1.6), [(-18, 75, 9.5, -0.35), (80, 80, 8.5, 0.4)],    0.58, 0.35, 1, 2.0, 1.0, 1.5, 0.32, 4.0, 5.3),
    (6.5,   (0.8, 1, 5.3), [(62, 75, 6.5, 0.3), (-88, 70, 6.0, -0.35)],    0.56, 0.35, 2, 0.9, 1.0, 1.5, 0.34, 6.5, 1.5),
    (7.6,   (1.0, 2, 2.9), [(-28, 60, 4.5, 0.3), (122, 70, 4.0, 0.25)],    0.54, 0.30, 1, 4.1, 1.0, 1.4, 0.36, 9.0, 3.7),
    (8.2,   (0.9, 3, 0.8), [(32, 60, 3.0, -0.25)],                         0.54, 0.25, 2, 2.6, 1.0, 1.4, 0.40, 12.0, 0.2),
    (7.8,   (0.5, 2, 4.0), [],                                             0.46, 0.10, 1, 0.0, 1.0, 1.0, 0.50, 16.0, 2.2)])

# densidad: mas anillos arriba de cada barlovento (la silueta de una cima redonda cae entre anillos) y filas de cresta mas
# anchas (la linea de luz de 1,7 px titilaba: con 0,0025 r mide ~3,5 px en el Quest)
EM.WIND_N = (9, 10, 11, 11, 10, 9, 8, 7, 6)
EM.WIND0_N = 9
EM.WIND_EXP = 2.2
EM.W_FRAC = 0.0025


# ---------------------------------------------------------------- sectores adaptados a la curvatura de las siluetas
import numpy as _np


def sectores_curv(name="E", S=640, back_w=0.55, base=0.35):
    """Azimuts de los S sectores con densidad ~ sqrt(curvatura de la silueta): el error de una cuerda es e'' * paso^2 / 8,
    asi que repartir con densidad ~ sqrt(e'') lo empareja (equidistribucion). e'' = la mayor de las crestas VISIBLES en ese
    azimut (en grados/grado^2), mas un piso (base) para que ningun tramo quede ralo, y peso back_w en los 160 grados de
    atras. Continua y suave (filtrada), sin saltos de paso. az = 0 es un sector."""
    g = _np.radians(_np.linspace(-180.0, 180.0, 360 * 64 + 1))
    T, _ = EM.comp_at(name, g)
    E = _np.degrees(_np.arctan2(T["Zc"] - EM.EYE, T["Rc"]))
    vis = E >= _np.maximum.accumulate(_np.vstack([_np.full((1, len(g)), -90.0), E[:-1]]), axis=0) - 0.3
    d = _np.degrees(g[1] - g[0])
    e2 = _np.abs(_np.gradient(_np.gradient(E, d, axis=1), d, axis=1)) * vis
    c = e2.max(0)
    k = _np.exp(-0.5 * (_np.arange(-96, 97) / 32.0) ** 2); k /= k.sum()      # suavizado de ~1 grado
    c = _np.convolve(_np.concatenate([c[-96:], c, c[:96]]), k, mode="same")[96:-96]
    w = EM.q5((_np.abs(_np.degrees(g)) - 90.0) / 20.0)
    dens = _np.sqrt(c + base * c.mean() + 1e-9) * (1.0 - (1.0 - back_w) * w)
    cum = _np.concatenate([[0.0], _np.cumsum(0.5 * (dens[1:] + dens[:-1]))])
    cum = cum - _np.interp(0.0, g, cum)                     # az = 0 en un sector
    cum *= S / (cum[-1] - cum[0])
    tg = _np.arange(_np.ceil(cum[0]), _np.ceil(cum[0]) + S)
    return _np.interp(tg, cum, g)
EM.SECTORES_FN = sectores_curv

EM.TUCK_C0, EM.TUCK_G0 = 4.0, 0.9   # E4: el metido mas ancho y que se enciende antes: separa las capas sin niebla
EM.SMIN_R = 0.12   # E4: el minimo suave del valle tambien escala con la distancia entre crestas (sin pliegues)
EM.SUAVE_SUN, EM.SUAVE_TUCK = 6, 5   # E4: los quiebres que dejan el min de la sombra y el max del metido, redondeados (aserción 9)
