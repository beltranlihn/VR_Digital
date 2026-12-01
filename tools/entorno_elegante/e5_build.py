# -*- coding: utf-8 -*-
"""e5_build.py - Entorno Elegante E5: hornea las tres poses, las chequea mezcladas y escribe lo que va a Unreal.

  python e5_build.py            -> out/e5/eleg_E5A.npz (la malla base, con la luz de A, + UV6 = texel de cada vertice)
                                   out/e5/T_ElegPosesPos.npy  (1024 x 256 x 4 float32: B | C = (dr cm, dz cm, Nx, Ny))
                                   out/e5/T_ElegPosesLuz.png  (1024 x 256 RGBA8 lineal: B | C = (Sun, Occ, Tuck, Line))
                                   out/e5/e5_check.txt
La FUNCION DE PESOS es la misma que la del shader (ElegPoseW en hlsl/ElegPose*.hlsl): w_i ~ (0,05 + 1 + cos fase_i)^2.
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

import comps_e5
import eleg_model as EM

AQUI = Path(__file__).resolve().parent
OUT = AQUI / "out" / "e5"
OUT.mkdir(parents=True, exist_ok=True)
TW, TH = 512, 256                       # texels por pose (512 x 256 = 131072 >= 108161 vertices)
T_POSE = (113.0, 157.0, 203.0)           # s: periodos de las tres poses (PoseBlendSpeed 1)
T_ROT = (337.0, 421.0, 529.0)          # s: giro del campo espacial de cada pose (1 por vuelta)
T_ROT2 = (251.0, 383.0, 467.0)         # s: idem, 2 por vuelta y al reves
K_STR = (0.11, -0.13, 0.17)            # vueltas por capa: cada capa va en otra fase
OFS = (0.0, 0.37, 0.71)
A1, A2 = 0.30, 0.18
Q0 = 1.35                              # pesos ~ (Q0 + cos)^2: con 1,05 el cambio de pose era brusco                    # amplitud del campo espacial (vueltas de fase) a 1 y 2 ciclos por vuelta


def pesos(t, Str, c, s, speed=1.0, deriv=False):
    """(3, ...) pesos convexos en el instante t (s). Dependen SOLO del azimut (c, s) y del tiempo: todo un sector lleva los
    mismos pesos, asi una combinacion convexa de anillos ordenados sigue ordenada. Con deriv=True devuelve tambien dw/dtheta
    (la misma cuenta que hace el VS para corregir la normal). Str no se usa."""
    tt = t * speed
    e, de = [], []
    c2, s2 = c * c - s * s, 2 * c * s
    for i in range(3):
        b1 = 2 * math.pi * tt / T_ROT[i]
        b2 = -2 * math.pi * tt / T_ROT2[i]
        spat = A1 * (c * math.cos(b1) + s * math.sin(b1)) + A2 * (c2 * math.cos(b2) + s2 * math.sin(b2))
        dsp = A1 * (-s * math.cos(b1) + c * math.sin(b1)) + 2 * A2 * (-s2 * math.cos(b2) + c2 * math.sin(b2))
        ph = 2 * math.pi * (tt / T_POSE[i] + spat + OFS[i])
        q = Q0 + np.cos(ph)
        e.append(q * q * np.ones_like(Str)); de.append(-2 * q * np.sin(ph) * 2 * math.pi * dsp * np.ones_like(Str))
    e, de = np.array(e), np.array(de)
    E = e.sum(0)
    w = e / E
    if not deriv:
        return w
    return w, (de - w * de.sum(0)) / E


def main():
    t0 = time.time()
    Ms = {}
    for nm in comps_e5.POSES:
        Ms[nm] = EM.bake(EM.build(nm, verbose=False), verbose=False)
        print(nm, "horneada (%.0f s)" % (time.time() - t0))
    A, B, C = (Ms[n] for n in comps_e5.POSES)
    assert np.allclose(A["az"], B["az"]) and np.allclose(A["az"], C["az"])
    R = {n: Ms[n]["R"] for n in Ms}; H = {n: Ms[n]["H"] for n in Ms}
    rep = []
    # ---- chequeos de la mezcla: orden de anillos, pendiente, velocidad de silueta, a lo largo de 15 minutos
    az = A["az"]; c, s = np.cos(az)[None, :], np.sin(az)[None, :]
    Str = A["Str"]
    worst_sep, worst_sl, worst_v = 1e9, 0.0, 0.0
    EYE = EM.EYE
    crest = np.array([k for k, (kd, i, p) in enumerate(A["plan"]) if kd == "crest" and p == -1.0])
    prevE = None
    for t in np.arange(0.0, 900.0, 7.5):
        w = pesos(t, Str, c, s)
        Rm = w[0] * R["E5A"] + w[1] * R["E5B"] + w[2] * R["E5C"]
        Hm = w[0] * H["E5A"] + w[1] * H["E5B"] + w[2] * H["E5C"]
        worst_sep = min(worst_sep, np.diff(Rm, axis=0).min())
        dz = np.diff(Hm, axis=0); dr = np.diff(Rm, axis=0)
        sl = np.degrees(np.arctan(np.abs(dz) / np.maximum(dr, 1e-4)))
        sl = sl[(Rm[1:] < EM.R_FAR * 1.001) & (dr > 0.02)]
        worst_sl = max(worst_sl, sl.max())
        E = np.degrees(np.arctan2(Hm[crest] - EYE, Rm[crest]))
        if prevE is not None:
            worst_v = max(worst_v, np.abs(E - prevE).max() / 7.5)
        prevE = E
    rep.append("mezcla 15 min (cada 7,5 s): separacion minima de anillos %.2f cm · pendiente max %.1f (por cuerda) · "
               "silueta max %.3f grados/s" % (100 * worst_sep, worst_sl, worst_v))
    # ---- desvio de la normal: mezcla (normal promediada) contra la normal real de la malla mezclada, a mitad de fusion
    w = pesos(40.0, Str, c, s)
    Rm = w[0] * R["E5A"] + w[1] * R["E5B"] + w[2] * R["E5C"]; Hm = w[0] * H["E5A"] + w[1] * H["E5B"] + w[2] * H["E5C"]
    Nb = w[0][..., None] * A["N"] + w[1][..., None] * B["N"] + w[2][..., None] * C["N"]
    Nb /= np.linalg.norm(Nb, axis=-1, keepdims=True)
    P = np.stack([Rm * c, Rm * s, Hm], -1)
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    dv = np.zeros_like(P); dv[1:-1] = P[2:] - P[:-2]
    Ng = np.cross(dv, du); Ng /= np.maximum(np.linalg.norm(Ng, axis=-1, keepdims=True), 1e-9)
    Ng *= np.sign(Ng[..., 2:3])
    kind = np.array([kd for (kd, i, p) in A["plan"]])
    ok = (kind != "crest") & (np.arange(len(kind)) > 0) & (np.arange(len(kind)) < len(kind) - 1)
    ok = ok[:, None] & (Rm < EM.R_FAR * 1.001) & A["Vis"]
    ang = np.degrees(np.arccos(np.clip((Nb * Ng).sum(-1), -1, 1)))[ok]
    rep.append("normal mezclada vs normal real de la malla mezclada (t = 40 s, visible, sin filas de cresta): p50 %.2f · "
               "p99 %.2f · max %.1f grados" % (np.percentile(ang, 50), np.percentile(ang, 99), ang.max()))
    # ---- viaje de las crestas: desvio de la normal sin y con la correccion tangencial del VS (TravelAmt 0,12)
    ta = 0.12
    th = np.arctan2(s, c) * np.ones_like(Rm)
    alpha = 0.7 - 1.3 * Str
    Dz = A["Dz"] / 100.0
    _tv = np.clip((A["R"] - 7.0) / 6.0, 0, 1); mvw = _tv * _tv * (3 - 2 * _tv)   # la misma rampa que el VS (7 -> 13 m)
    dzt = ta * Dz * mvw * np.sin(4 * th - alpha)
    P2 = np.stack([Rm * c, Rm * s, Hm + dzt], -1)
    du = np.roll(P2, -1, 1) - np.roll(P2, 1, 1); dv = np.zeros_like(P2); dv[1:-1] = P2[2:] - P2[:-2]
    Ng2 = np.cross(dv, du); Ng2 /= np.maximum(np.linalg.norm(Ng2, axis=-1, keepdims=True), 1e-9); Ng2 *= np.sign(Ng2[..., 2:3])
    kN = 1 + ta * mvw * np.sin(4 * th - alpha)
    gt = ta * Dz * mvw * 4 * np.cos(4 * th - alpha) / np.maximum(Rm, 1.0)
    tx, ty = -s * np.ones_like(Rm), c * np.ones_like(Rm)
    for lab, corr in (("sin correccion", 0.0), ("con correccion", 1.0)):
        Nt = np.stack([Nb[..., 0] * kN - corr * gt * tx * Nb[..., 2], Nb[..., 1] * kN - corr * gt * ty * Nb[..., 2], Nb[..., 2]], -1)
        Nt /= np.linalg.norm(Nt, axis=-1, keepdims=True)
        d = np.degrees(np.arccos(np.clip((Nt * Ng2).sum(-1), -1, 1)))[ok] - ang
        rep.append("viaje TravelAmt %.2f, %s: desvio agregado p99 %.2f · max %.1f grados" % (ta, lab, np.percentile(d, 99), d.max()))
    # ---- datos para Unreal
    NRg, S = A["R"].shape
    nv = 1 + NRg * S
    idx = np.arange(nv)
    u = (idx % TW + 0.5) / (2 * TW); v = (idx // TW + 0.5) / TH
    pos = np.zeros((TH, 2 * TW, 4), np.float32)
    luz = np.zeros((TH, 2 * TW, 4), np.uint8)
    for j, M in enumerate((B, C)):
        dr = np.concatenate([[0.0], (M["R"] - A["R"]).ravel()]) * 100.0
        dz = np.concatenate([[0.0], (M["H"] - A["H"]).ravel()]) * 100.0
        nx = np.concatenate([[0.0], M["N"][..., 0].ravel()]); ny = np.concatenate([[0.0], -M["N"][..., 1].ravel()])
        L = [np.concatenate([[M[k][0].mean() if k != "Tuck" else 1.0], M[k].ravel()]) for k in ("Sun", "Occ", "Tuck", "Line")]
        L[3][0] = 0.5
        ys, xs = idx // TW, idx % TW + j * TW
        pos[ys, xs] = np.stack([dr, dz, nx, ny], -1)
        luz[ys, xs] = np.clip(np.stack(L, -1) * 255.0 + 0.5, 0, 255).astype(np.uint8)
    np.save(OUT / "T_ElegPosesPos.npy", pos)
    Image.fromarray(luz, "RGBA").save(OUT / "T_ElegPosesLuz.png")
    EM.save(A, OUT / "eleg_E5A.npz")
    np.savez_compressed(OUT / "uv6.npz", u=u, v=v)
    rep.append("texturas: pos %s float32 (%.1f MB) · luz %s RGBA8 (%.1f MB) · |dr| max %.0f cm · |dz| max %.0f cm"
               % (pos.shape, pos.nbytes / 1e6, luz.shape, luz.nbytes / 1e6, np.abs(pos[..., 0]).max(), np.abs(pos[..., 1]).max()))
    txt = "\n".join(rep)
    print(txt)
    (OUT / "e5_check.txt").write_text(txt, encoding="utf-8")
    print("listo (%.0f s)" % (time.time() - t0))


if __name__ == "__main__":
    main()
