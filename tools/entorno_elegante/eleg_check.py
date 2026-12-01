# -*- coding: utf-8 -*-
"""eleg_check.py - Entorno Elegante (E0): las 10 aserciones del plan (§3.8) sobre la malla y los horneados.

  python eleg_check.py [A] [--controles]       sale con 1 si alguna aserción falla.
Con --controles corre además los dos controles positivos (aserción 10): una cresta corrida 1 m tiene que hacer fallar la 2,
y un min() en lugar del smin() tiene que hacer fallar la 9.
"""
import math
import sys

import numpy as np

import eleg_model as EM

PXDEG = 25.0
SIL_TOPE = 0.05       # px (E4: el coordinador pide p99 <= 0,05; el plan decia 0,3)
FRONT = 100.0          # grados a cada lado del frente


def el_deg(z, r):
    return np.degrees(np.arctan2(z - EM.EYE, r))


def silueta(M, name):
    """Error de la silueta (px) entre sectores y giro de la poligonal (grados), en los 200 grados de adelante.
    (a) filas de cresta: la cuerda entre dos sectores contra la cresta del modelo en el azimut del punto medio;
    (b) horizonte total: el horizonte de la malla (cuerdas de todos los anillos) contra el del modelo, a mitad de sector."""
    az, R, H, plan = M["az"], M["R"], M["H"], M["plan"]
    S = len(az)
    az2 = np.append(az, az[0] + 2 * np.pi)
    azm = 0.5 * (az2[:-1] + az2[1:])
    front = np.abs(np.degrees(np.angle(np.exp(1j * azm)))) <= FRONT
    Tm, _ = EM.comp_at(name, azm)
    errs, turns = [], []
    # una cresta solo es silueta donde asoma sobre las de adelante (las tapadas no dibujan contorno)
    Tv = M["T"]
    Ec = np.degrees(np.arctan2(Tv["Zc"] - EM.EYE, Tv["Rc"]))
    vis_c = Ec >= np.maximum.accumulate(np.vstack([np.full((1, S), -90.0), Ec[:-1]]), axis=0) - 0.05
    vis_m = vis_c & np.roll(vis_c, -1, 1)
    for k, (kind, i, p) in enumerate(plan):
        if kind != "crest" or p != -1.0:
            continue
        x = R[k] * np.cos(az); y = R[k] * np.sin(az); z = H[k]
        xm = 0.5 * (x + np.roll(x, -1)); ym = 0.5 * (y + np.roll(y, -1)); zm = 0.5 * (z + np.roll(z, -1))
        a_c = np.arctan2(ym, xm); r_c = np.hypot(xm, ym)
        Tc, _ = EM.comp_at(name, a_c)
        e, w = EM.eps_w(Tc["Rc"][i])
        r_t = Tc["Rc"][i] - e
        z_t = EM.ring_h(Tc, "crest", i, r_t, -1.0)
        err = np.abs(el_deg(zm, r_c) - el_deg(z_t, r_t)) * PXDEG
        errs.append(err[front & vis_m[i]])
        # giro en pantalla (az, el) en grados
        P = np.stack([np.degrees(az), el_deg(z, R[k])], 1)
        d1 = P - np.roll(P, 1, 0); d2 = np.roll(P, -1, 0) - P
        d1[0, 0] += 360.0; d2[-1, 0] += 360.0
        ang = np.degrees(np.abs(np.arctan2(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0], (d1 * d2).sum(1))))
        fr = np.abs(np.degrees(az)) <= FRONT
        turns.append(ang[fr & vis_c[i]])
    e_cr = np.concatenate(errs); t_cr = np.concatenate(turns)
    # horizonte total a mitad de sector
    Rm = 0.5 * (R + np.roll(R, -1, 1)); Hm = 0.5 * (H + np.roll(H, -1, 1))
    hz_mesh = el_deg(Hm, Rm).max(0)
    campo_exact = EM.Campo(name, NAZ=1 << 17)
    rf = 0.6 * (1.32 * EM.R_FAR / 0.6) ** (np.arange(6000) / 5999.0)
    Ef = el_deg(campo_exact.h_polar(np.repeat(azm[:, None], len(rf), 1), np.repeat(rf[None, :], S, 0)), rf[None, :])
    hz_model = Ef.max(1)
    # la grilla radial salta la arista de un filo (hasta ~1 px): el horizonte del modelo es ademas el de sus crestas EXACTAS
    Ecm = np.degrees(np.arctan2(Tm["Zc"] - EM.EYE, Tm["Rc"])).max(0)
    hz_model = np.maximum(hz_model, Ecm)
    dh = (hz_mesh - hz_model) * PXDEG
    # faceta = lo que la silueta se aparta de una curva suave (quitado el corrimiento parejo de las filas R - eps,
    # que bajan toda la cresta ~0,1-0,2 px por igual y no dibujan poligonos): pasa altos de 2 grados
    kk_ = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2); kk_ /= kk_.sum()
    lo = np.convolve(np.concatenate([dh[-12:], dh, dh[:12]]), kk_, mode="same")[12:-12]
    M["_hz_offset"] = np.abs(dh)[front]
    e_hz = np.abs(dh - lo)[front]
    M["_hz_diag"] = (np.degrees(azm)[front], e_hz, np.argmax(el_deg(Hm, Rm), 0)[front])
    return e_cr, t_cr, e_hz


def continuidad(M, chans, floors, ratio=8.0, half=6):
    """Caza QUIEBRES en azimut (un min/max/abs/clamp que quedó en el modelo): por anillo y canal, la segunda diferencia entre
    sectores vecinos no puede ser un pico aislado: |d2[s]| <= ratio x la mediana de |d2| en s-half..s+half (sin s-1..s+1),
    salvo que |d2| sea menor que el piso del canal (lo que no se ve). Devuelve (pares que fallan, peor cociente) por canal."""
    out = {}
    for nm, A in chans.items():
        az = M["az"]
        hp = np.mod(np.roll(az, -1) - az, 2 * np.pi)[None, :]; hm = np.mod(az - np.roll(az, 1), 2 * np.pi)[None, :]
        h0 = np.median(hp)
        # segunda derivada con paso desigual (los sectores son mas anchos atras), llevada a la escala del paso tipico
        d2 = np.abs(2.0 * ((np.roll(A, -1, 1) - A) / hp - (A - np.roll(A, 1, 1)) / hm) / (hp + hm)) * h0 * h0
        lft = np.median(np.stack([np.roll(d2, k, 1) for k in range(2, half + 1)], 0), 0)
        rgt = np.median(np.stack([np.roll(d2, -k, 1) for k in range(2, half + 1)], 0), 0)
        med = np.maximum(lft, rgt)          # una union C2 con un lado plano no cuenta: un quiebre es chico de los DOS lados
        q = d2 / np.maximum(med, 1e-12)
        bad = (q > ratio) & (d2 > floors[nm])
        out[nm] = (int(bad.sum()), float(np.where(d2 > floors[nm], q, 0).max()))
    return out


def chequear(M, name, quiet=False):
    ok_all = True
    res = []

    def chk(n, ok, msg):
        nonlocal ok_all
        ok_all &= bool(ok)
        res.append("%s %2d. %s" % ("OK  " if ok else "FALLA", n, msg))

    R, H, N = M["R"], M["H"], M["N"]
    NRg, S = R.shape
    # 1. orden
    sep = np.diff(R, axis=0)
    chk(1, sep.min() > 0.002, "orden de anillos: separación mínima %.2f cm" % (100 * sep.min()))
    # 2. silueta
    e_cr, t_cr, e_hz = silueta(M, name)
    chk(2, np.percentile(e_cr, 99) <= SIL_TOPE and np.percentile(e_hz, 99) <= SIL_TOPE and t_cr.max() <= 2.5,
        "silueta: crestas p99 %.3f px (máx %.3f) · faceta del horizonte p99 %.3f px (máx %.3f; corrimiento parejo p99 %.2f px) · giro máx %.2f°"
        % (np.percentile(e_cr, 99), e_cr.max(), np.percentile(e_hz, 99), e_hz.max(), np.percentile(M["_hz_offset"], 99), t_cr.max()))
    # 3-4. pendientes
    slope = np.degrees(np.arccos(np.clip(N[..., 2], -1, 1)))
    s_seat = slope[R < 1.6].max() if (R < 1.6).any() else 0.0
    s5 = slope[R < 5.0].max()
    chk(3, s_seat < 1.0 and s5 <= 20.0, "asiento: pendiente %.2f° (r < 1,6 m) y %.1f° (r < 5 m)" % (s_seat, s5))
    vis = R < EM.R_FAR * 1.001
    chk(4, slope[vis].max() <= 60.0, "pendiente máxima %.1f° (hasta la última cresta); detrás %.1f°" % (slope[vis].max(), slope.max()))
    # 5. penumbra
    Sun = M["Sun"]
    plan = M["plan"]
    edge = np.array([plan[k][0] == "crest" and plan[k][2] == -1.0 for k in range(len(plan) - 1)])   # par R-eps -> R+eps
    V = M["Vis"]
    vr = (V[:-1] & V[1:])[~edge]
    dR = np.abs(np.diff(Sun, axis=0))[~edge][vr]
    dS = dR.max()
    dA = np.abs(np.roll(Sun, -1, 1) - Sun)[V & np.roll(V, -1, 1)]
    p99r = np.percentile(dR, 99.5)
    p99a = np.percentile(dA, 99.5)
    chk(5, p99r <= 0.4 and p99a <= 0.4, "penumbra de Sun en lo VISIBLE (sin el filo de cada cresta): salto entre vecinos p99,5 %.2f (radial) / %.2f (azimut); máx %.2f / %.2f (tope 0,4 = 2,5 celdas)"
        % (p99r, p99a, dS, dA.max()))
    # 6. canales
    plan = M["plan"]
    special = np.zeros_like(H, dtype=bool)
    valley = np.zeros_like(H, dtype=bool)
    for k, (kind, i, p) in enumerate(plan):
        if kind == "crest" and abs(p) == 1.0:
            special[k] = True
        if kind == "wind" and p == 0.0:
            special[k] = True; valley[k] = True
    ln_off = np.abs(M["Line"][~special] - 0.5).max()
    chk(6, ln_off <= 1 / 255 and np.abs(M["Dz"][valley]).max() < 1e-6,
        "canales: Line fuera de crestas/grietas ±%.4f · Dz en los valles %.2e cm" % (ln_off, np.abs(M["Dz"][valley]).max()))
    # 7. movimiento
    w = 0.65 * 2 * np.pi / 47.0 + 0.35 * 2 * np.pi / 71.0
    vel = np.degrees(np.abs(M["Dz"]) / 100.0 * 0.10 * M["Mv"] * w / np.maximum(R, 0.1))
    crest_rows = np.array([kind == "crest" for (kind, i, p) in plan])
    chk(7, vel[crest_rows].max() <= 0.3, "movimiento (MorphAmt 0,10, MorphSpeed 1): silueta máx %.3f°/s (con 1,5: %.3f°/s)"
        % (vel[crest_rows].max(), 1.5 * vel[crest_rows].max()))
    # 8. vertices
    nv = 1 + NRg * S
    chk(8, nv <= 110000, "vértices %d (triángulos %d)" % (nv, S + 2 * S * (NRg - 1)))
    # 9. continuidad en azimut
    chans = dict(Nx=N[..., 0], Ny=N[..., 1], Nz=N[..., 2], Sun=M["Sun"], Occ=M["Occ"], Tuck=M["Tuck"], Line=M["Line"],
                 Dz=M["Dz"], Tone=M["Tone"], H=H)
    floors = dict(Nx=2e-3, Ny=2e-3, Nz=2e-3, Sun=0.02, Occ=0.01, Tuck=0.02, Line=0.01, Dz=2.0, Tone=0.01, H=0.01)
    cont = continuidad(M, chans, floors)
    nbad = sum(v[0] for v in cont.values())
    chk(9, nbad == 0, "continuidad en azimut (quiebres: pico aislado de la 2a diferencia > 8x su vecindad): %s"
        % ", ".join("%s %d" % (k, v[0]) for k, v in cont.items()))
    if not quiet:
        print("\n".join(res))
    return ok_all, res, dict(e_cr=e_cr, e_hz=e_hz, t_cr=t_cr, cont=cont)


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "A"
    if name == "E":
        import comps_e4  # noqa: F401  (registra la composicion E y su reparto de anillos y sectores)
    M = EM.bake(EM.build(name), verbose=False)
    ok, res, info = chequear(M, name)
    if "--controles" in sys.argv:
        print("--- control positivo A: cresta 3 corrida 1 m en la malla")
        Mp = EM.bake(EM.build(name, perturb=(3, 1.0), verbose=False), verbose=False)
        okp, resp, _ = chequear(Mp, name, quiet=True)
        f2 = [x for x in resp if " 2." in x][0]
        print(("OK   10a. la aserción 2 falla: " if f2.startswith("FALLA") else "FALLA 10a. la aserción 2 NO falla: ") + f2)
        ok &= f2.startswith("FALLA")
        print("--- control positivo B: min() en lugar de smin() en los valles")
        orig = EM.smin
        EM.smin = lambda a, b, w: np.minimum(a, b)
        try:
            Mm = EM.bake(EM.build(name, verbose=False), verbose=False)
        finally:
            EM.smin = orig
        okm, resm, _ = chequear(Mm, name, quiet=True)
        f9 = [x for x in resm if " 9." in x][0]
        print(("OK   10b. la aserción 9 falla: " if f9.startswith("FALLA") else "FALLA 10b. la aserción 9 NO falla: ") + f9)
        ok &= f9.startswith("FALLA")
    print("TODO OK" if ok else "HAY FALLAS")
    sys.exit(0 if ok else 1)
