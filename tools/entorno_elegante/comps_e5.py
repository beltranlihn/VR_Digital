# -*- coding: utf-8 -*-
"""comps_e5.py - Entorno Elegante, E5 (2026-11-22): tres poses de la misma escena que el shader funde (A = la E de E4).

B y C salen de E con el mismo generador y otras "semillas": las oleadas corridas en azimut, alturas permutadas entre capas,
sesgo invertido, otra fase de pellizco (las crestas a otro radio) y otra fase del filo. E5b: la pista 0 (la primera linea, a 6 m) tambien cambia; solo la
meseta del asiento y la hondonada quedan casi quietas. Las tres comparten sectores (densidad por la curvatura mayor de las tres) y el
mismo plan de anillos, asi que el vertice (anillo k, sector s) cumple el mismo papel en las tres y se puede interpolar.
"""
import copy
import numpy as _np

import boceto_modelo as BM
import comps_e4  # noqa: F401  (registra "E" y el reparto de anillos)
import eleg_model as EM

POSES = ("E5A", "E5B", "E5C")
# E5c (Beltran: "el primer anillo luego del plano no se mueve; mas grande todavia, estar al centro de un lugar re grande"):
#  - sin anillo cerrado: la primera fila es de lomas sueltas con pasos entre ellas, y su DISTANCIA varia con el azimut
#    (R0var: 30-60 m) y entre poses (otras fases);
#  - escala de lugar vasto: primera fila a 30-60 m, capas medias de 100 m a 1 km, horizonte a 3 km; 12 capas;
#  - planicie del asiento sin borde: hondonada casi nula (HOLLOW 0,08 m), fija solo hasta 6 m.
# Las alturas siguen siendo ANGULARES (e0 en grados).
EM.SEAT_R = BM.SEAT_R = 6.0
EM.SEAT_RINGS = (1.5, 3.5, 6.0)
EM.HOLLOW = BM.HOLLOW = 0.08
EM.R_FAR = BM.R_FAR = 3000.0
EM.WIND_N = (9, 10, 11, 11, 10, 9, 8, 8, 7, 6, 6)
EM.TONE = (0.0, 0.6, -0.5, 0.8, -0.7, 0.4, -0.3, 0.5, -0.4, 0.3, -0.2, 0.1, 0.0, 0.0)   # E5c: 12 filas
_ROWS = [
    # e0     ondulacion          oleadas (centro, ancho, alto, sesgo)                                   G     a    kg  pg   mw   ml   f     dep   sp
    (-2.5, (0.4, 1, 0.6), [(50, 65, 8.0, 0.3), (-20, 55, 5.5, -0.25), (-95, 70, 7.0, 0.2), (150, 75, 6.0, -0.25)],
     0.00, 0.00, 1, 0.0, 1.0, 1.2, 0.45, 0.6, 0.3),
    (-0.5, (1.0, 1, 2.5), [(-40, 80, 7.0, -0.35), (150, 100, 5.0, 0.2), (60, 60, 4.0, 0.3)], 0.56, 0.40, 1, 1.2, 1.0, 1.2, 0.40, 1.5, 2.0),
    (1.5, (1.0, 2, 4.4), [(38, 90, 8.5, 0.35), (-125, 90, 6.0, -0.25)],                    0.60, 0.40, 2, 0.4, 1.0, 1.3, 0.32, 3.0, 4.0),
    (2.5, (0.8, 1, 0.2), [(-55, 95, 10.0, -0.4), (105, 95, 7.0, 0.35)],                    0.62, 0.30, 1, 3.0, 1.0, 1.5, 0.30, 5.0, 0.9),
    (3.5, (0.8, 1, 3.4), [(14, 95, 9.0, 0.35), (-150, 100, 7.0, -0.3)],                    0.80, 0.30, 2, 5.0, 1.0, 1.25, 0.32, 8.0, 3.1),
    (4.5, (0.8, 2, 1.6), [(-18, 75, 8.0, -0.35), (80, 80, 7.5, 0.4)],                      0.58, 0.35, 1, 2.0, 1.0, 1.5, 0.34, 12.0, 5.3),
    (5.5, (0.8, 1, 5.3), [(62, 75, 6.5, 0.3), (-88, 70, 6.0, -0.35)],                      0.56, 0.35, 2, 0.9, 1.0, 1.5, 0.36, 18.0, 1.5),
    (6.2, (1.0, 2, 2.9), [(-28, 60, 5.0, 0.3), (122, 70, 4.5, 0.25)],                      0.54, 0.30, 1, 4.1, 1.0, 1.4, 0.38, 26.0, 3.7),
    (6.8, (0.9, 3, 0.8), [(32, 60, 4.0, -0.25), (-140, 70, 3.5, 0.2)],                     0.54, 0.25, 2, 2.6, 1.0, 1.4, 0.40, 36.0, 0.2),
    (7.3, (0.8, 2, 1.9), [(-70, 80, 3.5, 0.3), (95, 60, 3.0, -0.2)],                       0.52, 0.25, 1, 1.3, 1.0, 1.4, 0.42, 48.0, 2.9),
    (7.8, (0.6, 3, 3.3), [(10, 70, 2.5, -0.3)],                                            0.50, 0.20, 2, 3.7, 1.0, 1.3, 0.45, 60.0, 4.4),
    (7.6, (0.5, 2, 4.0), [],                                                               0.46, 0.10, 1, 0.0, 1.0, 1.0, 0.50, 70.0, 2.2),
]
_ROWS = [r[:8] + (r[8] * 0.85, 0.5 * (r[9] + 0.42), r[10] * 0.65) + r[11:] for r in _ROWS]
_ROWS = [(r[0], r[1], [(cd, wd, hh * (0.82 if 1 <= k <= 8 else 1.0), p) for (cd, wd, hh, p) in r[2]]) + r[3:] for k, r in enumerate(_ROWS)]      # valles menos hondos: pendiente <= 60 con capas mas juntas en log
# E5d (Beltran: "sube la altura de las lomas cercanas y medias"): mismas distancias que E5c; las filas 1-4 suben 4-6,5 grados
# (cimas de ~9-14 grados, escalonadas: cada capa asoma sobre la anterior) y las 5-8 un poco. Un corrimiento de e0 no cambia
# los pasos (G depende de la elevacion por percentiles, que no cambian con un corrimiento). Horizonte igual.
E5D_UP = (1.7, 4.7, 3.0, 2.4, 2.4, 2.6, 3.4, 2.8, 2.4, 3.7, 4.4, 5.5)   # E5f: filas 1-4 -1,8 grados; 5-12 suben escalonadas (horizonte +5,5): se lee la extension
_ROWS = [(r[0] + E5D_UP[k],) + r[1:] for k, r in enumerate(_ROWS)]
EM.RV0_F = 0.35   # E5d: la planicie empieza a subir antes (a ~18 m en vez de ~28 m)
BM.COMPS["E5A"] = dict(R0=42.0, R0var=(0.35, 0.4, 1.9), sun=(-135.0, 13.0), rows=_ROWS,
                      gaps=[(0, 35, 85), (1, 35, 85), (2, 30, 80), (3, 25, 75), (4, 22, 72), (5, 20, 70)])   # E5c: pasos en las filas 1-6

# por pista (0..11): (corrimiento de las oleadas en grados, factor de alto, invierte el sesgo, delta de pg, delta de sp)
_MUT = {
    "E5B": dict(R0var=(0.35, 2.6, -0.8), m=[(-90, 1.15, True, 0.0, 1.6), (75, 0.8, True, 0.6, 1.3), (-35, 1.05, True, 1.0, 2.0),
             (95, 0.7, True, 1.3, 1.1), (-60, 0.92, True, 2.4, 2.6), (70, 0.75, True, 1.7, 1.9), (-50, 0.92, True, 2.2, 1.4),
             (80, 0.9, True, 1.5, 2.3), (-65, 1.0, True, 1.9, 1.7), (40, 1.0, False, 1.2, 0.9), (-110, 1.1, True, 1.6, 1.2),
             (60, 1.0, False, 1.2, 0.9)]),
    "E5C": dict(R0var=(0.35, -2.2, 3.4), m=[(-45, 0.8, True, 0.0, -1.9), (-95, 0.85, False, -0.6, -1.8), (40, 0.9, False, -1.0, -1.1),
             (-130, 0.7, False, -1.1, -2.2), (150, 0.95, True, -2.6, -1.5), (-100, 0.86, False, -1.8, -2.4), (125, 0.8, True, -2.3, -1.2),
             (-140, 1.1, False, -1.3, -2.0), (165, 0.95, False, -2.1, -1.4), (-90, 1.0, True, -1.5, -0.8), (130, 0.9, False, -1.4, -2.1),
             (-90, 1.0, True, -1.5, -0.8)]),
}
for name, mm in _MUT.items():
    c = copy.deepcopy(BM.COMPS["E5A"])
    c["R0var"] = mm["R0var"]
    rows = []
    for i, r in enumerate(c["rows"]):
        e0, und, ols, G, a, kg, pg, mw, ml, f, dep, sp = r
        dc, hf, flip, dpg, dsp = mm["m"][i]
        ols = [(((cd + dc + 180) % 360) - 180, wd, hh * hf, -p if flip else p) for (cd, wd, hh, p) in ols]
        und = (und[0], und[1], und[2] + 0.37 * (i + 1))
        pg, sp = pg + dpg, sp + dsp
        a = a * 0.6
        rows.append((e0, und, ols, G, a, kg, pg, mw, ml, f, dep, sp))
    c["rows"] = rows
    BM.COMPS[name] = c


_SEC_CACHE = {}


def _horizonte_curv(nm, g):
    """E5d: curvatura del horizonte TOTAL del campo (no solo de las filas de cresta). Con lomas altas y pasos, la silueta
    puede formarla la ladera de atras de una fila en paso, o el cruce de dos filas (esquina): las crestas no la ven."""
    gh = _np.radians(_np.linspace(-180.0, 180.0, 360 * 16, endpoint=False))
    C = EM.Campo(nm, NAZ=1 << 15)
    rf = 5.0 * (1.32 * EM.R_FAR / 5.0) ** (_np.arange(700) / 699.0)
    hz = _np.empty(len(gh))
    for j0 in range(0, len(gh), 512):
        a = gh[j0:j0 + 512]
        H = C.h_polar(_np.repeat(a[:, None], len(rf), 1), _np.repeat(rf[None, :], len(a), 0))
        hz[j0:j0 + 512] = _np.degrees(_np.arctan2(H - EM.EYE, rf[None, :])).max(1)
    d = 360.0 / len(gh)
    c = _np.abs((_np.roll(hz, -1) - 2 * hz + _np.roll(hz, 1)) / (d * d))
    return _np.interp(g, _np.append(gh, gh[0] + 2 * _np.pi), _np.append(c, c[0]))


def sectores_poses(name=None, S=640):
    """Los mismos azimuts para las tres poses: densidad ~ sqrt de la mayor curvatura de silueta de las tres
    (crestas visibles y, desde E5d, el horizonte total del campo)."""
    key = (S, EM.R_FAR)
    if key in _SEC_CACHE:
        return _SEC_CACHE[key]
    g = _np.radians(_np.linspace(-180.0, 180.0, 360 * 64 + 1))
    cs = []
    for nm in POSES:
        T, _ = EM.comp_at(nm, g)
        E = _np.degrees(_np.arctan2(T["Zc"] - EM.EYE, T["Rc"]))
        vis = E >= _np.maximum.accumulate(_np.vstack([_np.full((1, len(g)), -90.0), E[:-1]]), axis=0) - 0.3
        d = _np.degrees(g[1] - g[0])
        cs.append((_np.abs(_np.gradient(_np.gradient(E, d, axis=1), d, axis=1)) * vis).max(0))
        if HZ_W > 0:
            cs.append(HZ_W * _horizonte_curv(nm, g))
    c = _np.max(cs, axis=0)
    k = _np.exp(-0.5 * (_np.arange(-96, 97) / 32.0) ** 2); k /= k.sum()
    c = _np.convolve(_np.concatenate([c[-96:], c, c[:96]]), k, mode="same")[96:-96]
    w = EM.q5((_np.abs(_np.degrees(g)) - 90.0) / 20.0)
    dens = _np.sqrt(c + 0.35 * c.mean() + 1e-9) * (1.0 - 0.45 * w)
    cum = _np.concatenate([[0.0], _np.cumsum(0.5 * (dens[1:] + dens[:-1]))])
    cum = cum - _np.interp(0.0, g, cum)
    cum *= S / (cum[-1] - cum[0])
    tg = _np.arange(_np.ceil(cum[0]), _np.ceil(cum[0]) + S)
    out = _np.interp(tg, cum, g)
    _SEC_CACHE[key] = out
    return out


HZ_W = 0.0   # E5d: probado con 1,0: las esquinas de los cruces se llevan los sectores y la cresta empeora (0,03 -> 0,06 px)
EM.SECTORES_FN = sectores_poses
