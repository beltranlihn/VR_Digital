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
# E5b (Beltran: "las primeras lomas estan muy cerca; por lo menos a 10-15 m, que se sienta super amplio"): la composicion entera
# hacia afuera. Primera cresta a R0 = 13 m (antes 6), planicie del asiento hasta 6 m (antes 1,6) y las capas siguientes se
# corren solas en proporcion (el radio de cada pista se reparte en escala log entre R0 y R_FAR). Las alturas son ANGULARES (e0 en
# grados): al alejar, las lomas crecen en metros y se ven igual de altas; la primera y la segunda suben un poco.
R0_E5 = 13.0
EM.SEAT_R = BM.SEAT_R = 6.0
EM.SEAT_RINGS = (1.5, 3.5, 6.0)
EM.R_FAR = BM.R_FAR = 760.0   # el horizonte un poco mas lejos: devuelve parte del espaciado entre capas (la caida de atras llega a 950 m < cielo 1000 m)
_E = copy.deepcopy(BM.COMPS["E"])
_E["R0"] = R0_E5
_r = list(_E["rows"])
_r[0] = (-7.5,) + tuple(_r[0][1:])
_r[1] = (_r[1][0] + 1.5,) + tuple(_r[1][1:])
# con las capas mas juntas en escala log, los valles hondos dejaban caras de 60 grados: valles un 25 % menos hondos
_r = [r[:10] + (r[10] * 0.75,) + r[11:] for r in _r]
_E["rows"] = _r
BM.COMPS["E5A"] = _E

# por pista (1..9): (corrimiento de las oleadas en grados, factor de alto, invierte el sesgo, delta de pg, delta de sp)
_MUT = {
    "E5B": [(-90, 1.7, True, 0.0, 1.6), (75, 1.3, True, 0.6, 1.3), (-35, 1.05, True, 1.0, 2.0), (95, 0.62, True, 1.3, 1.1), (-60, 0.92, True, 2.4, 2.6),
            (70, 0.66, True, 1.7, 1.9), (-50, 0.92, True, 2.2, 1.4), (80, 0.9, True, 1.5, 2.3), (-65, 1.0, True, 1.9, 1.7),
            (40, 1.0, False, 1.2, 0.9)],
    "E5C": [(-45, 0.45, True, 0.0, -1.9), (-95, 0.8, False, -0.6, -1.8), (40, 0.9, False, -1.0, -1.1), (-130, 0.68, False, -1.1, -2.2),
            (150, 0.95, True, -2.6, -1.5), (-100, 0.86, False, -1.8, -2.4), (125, 0.8, True, -2.3, -1.2), (-140, 1.1, False, -1.3, -2.0),
            (165, 0.95, False, -2.1, -1.4), (-90, 1.0, True, -1.5, -0.8)],
}
for name, muts in _MUT.items():
    c = copy.deepcopy(BM.COMPS["E5A"])
    rows = []
    for i, r in enumerate(c["rows"]):
        e0, und, ols, G, a, kg, pg, mw, ml, f, dep, sp = r
        if muts[i][0] is not None:
            dc, hf, flip, dpg, dsp = muts[i]
            ols = [(((cd + dc + 180) % 360) - 180, wd, hh * hf, -p if flip else p) for (cd, wd, hh, p) in ols]
            und = (und[0], und[1], und[2] + 0.37 * i)
            pg, sp = pg + dpg, sp + dsp
            a = a * 0.6          # pellizco mas suave: con la otra fase, dos crestas no quedan pegadas (pendiente <= 60)
        rows.append((e0, und, ols, G, a, kg, pg, mw, ml, f, dep, sp))
    c["rows"] = rows
    BM.COMPS[name] = c


def sectores_poses(name=None, S=640):
    """Los mismos azimuts para las tres poses: densidad ~ sqrt de la mayor curvatura de silueta de las tres."""
    g = _np.radians(_np.linspace(-180.0, 180.0, 360 * 64 + 1))
    cs = []
    for nm in POSES:
        T, _ = EM.comp_at(nm, g)
        E = _np.degrees(_np.arctan2(T["Zc"] - EM.EYE, T["Rc"]))
        vis = E >= _np.maximum.accumulate(_np.vstack([_np.full((1, len(g)), -90.0), E[:-1]]), axis=0) - 0.3
        d = _np.degrees(g[1] - g[0])
        cs.append((_np.abs(_np.gradient(_np.gradient(E, d, axis=1), d, axis=1)) * vis).max(0))
    c = _np.max(cs, axis=0)
    k = _np.exp(-0.5 * (_np.arange(-96, 97) / 32.0) ** 2); k /= k.sum()
    c = _np.convolve(_np.concatenate([c[-96:], c, c[:96]]), k, mode="same")[96:-96]
    w = EM.q5((_np.abs(_np.degrees(g)) - 90.0) / 20.0)
    dens = _np.sqrt(c + 0.35 * c.mean() + 1e-9) * (1.0 - 0.45 * w)
    cum = _np.concatenate([[0.0], _np.cumsum(0.5 * (dens[1:] + dens[:-1]))])
    cum = cum - _np.interp(0.0, g, cum)
    cum *= S / (cum[-1] - cum[0])
    tg = _np.arange(_np.ceil(cum[0]), _np.ceil(cum[0]) + S)
    return _np.interp(tg, cum, g)


EM.SECTORES_FN = sectores_poses
