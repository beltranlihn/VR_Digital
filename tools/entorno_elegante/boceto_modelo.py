# -*- coding: utf-8 -*-
"""boceto_modelo.py - Entorno Elegante (2026-11-22): modelo de referencia de la FORMA y dibujo desde el asiento. Solo numpy + Pillow.

NO es Unreal. Sirve para decidir composicion, perfiles, sombra larga y "metido" antes de construir nada, y es el punto de partida
de eleg_model.py (plan: docs/entorno-breath-elegante/PLAN.md, secciones 3.3 y 5).

  python boceto_modelo.py A P1 salida.png [yaw_grados] [ancho]      composicion A/B/C, paleta P1..P4, yaw 0 = frente (+ = izquierda)

EL MODELO (todo en polares del asiento; ojo en (0, 0, EYE)):
  - n pistas = n crestas que dan la vuelta al asiento, de cerca a lejos. Radio por construccion (nunca se cruzan):
        C_i(az) = suma_{j<=i} G_j * (1 + a_j * sk(kg_j*az + pg_j, 0.6)) ;  ln R_i = ln R_0 + ln(R_FAR/R_0) * C_i / C_n
  - La silueta de cada cresta se da en la VISTA: elevacion e_i(az) en grados = base + ondulacion lenta + oleadas locales
    asimetricas (centro, ancho, alto, sesgo). Altura de la cresta: Zc = EYE + R * tan(e).
  - Entre dos crestas hay un valle en Rv = R_i + f*(R_{i+1} - R_i), a Zv = smin(Zc_i, Zc_{i+1}) - dep (minimo SUAVE).
  - Perfil de valle (t=0) a cresta (t=1): K_m(t) = t^3 ((4-m) + (m-3) t). Plano C2 en el pie; llega a la cresta con pendiente m
    (0 = cima redonda, 3 = cuerno). m varia a lo largo de la cresta: el filo nace y se disuelve.
  - Asiento: meseta plana de radio SEAT_R, hondonada delante.
LO QUE DIBUJA: luz wrap + sombra larga blanda (horizonte hacia el sol) + oclusion del cielo + metido (despeje angular sobre la
silueta de las capas de adelante) + linea de luz en los filos, con la rampa de tres colores del plan. Sin grano y sin niebla.
LIMITES DEL DIBUJO (no del diseno): un rayo por columna y muestreo discreto de la sombra; puede dejar dientes finos en bordes de sombra.
"""
import sys
import numpy as np
from PIL import Image

EYE = 1.2                       # m
RMIN, RMAX, NR = 0.6, 820.0, 1100
NAZ = 2880
AZT = np.linspace(-np.pi, np.pi, NAZ + 1)
SEAT_R, HOLLOW = 1.6, 0.22      # m  (con esto la bajada a menos de 5 m del asiento no pasa de 19 grados en ningun azimut)
R_FAR = 640.0                   # m: radio de la ultima cresta (el anillo del horizonte)


def q5(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * t * (t * (6.0 * t - 15.0) + 10.0)


def km(t, m):
    t = np.clip(t, 0.0, 1.0)
    return t * t * t * ((4.0 - m) + (m - 3.0) * t)


def sk(x, s):
    return np.sin(x + s * np.sin(x))


def smin(a, b, w):
    """Minimo suave (C-infinito). En el modelo no hay min, max, abs ni clamp: cada uno es un quiebre en azimut que se ve."""
    return 0.5 * (a + b - np.sqrt((a - b) ** 2 + w * w))


def oleada(az, c_deg, w_deg, p):
    """Oleada local C2 de ancho total w centrada en c; p en (-0.8, 0.8) corre la cima: p > 0 = sube lento hacia la izquierda y cae rapido."""
    x = (np.degrees(az) - c_deg + 180.0) % 360.0 - 180.0
    x = x / (0.5 * w_deg)
    return np.where(x < p, q5((x + 1.0) / (p + 1.0)), q5((1.0 - x) / (1.0 - p)))


# Composiciones. Por pista: e0, (amp, k, fase) de la ondulacion lenta, oleadas [(centro, ancho, alto, sesgo)], G, a, kg, pg, mw, ml, f, dep, sp
COMPS = {
    "A": dict(R0=6.0, sun=(40.0, 18.0), rows=[
        (-12.0, (0.6, 1, 0.6), [(55, 110, 4.5, 0.3)],                     0.00, 0.00, 1, 0.0, 1.6, 0.6, 0.55, 0.35, 0.3),
        (-12.5, (1.2, 1, 2.5), [(-38, 100, 7.5, -0.35), (150, 120, 4, 0.2)], 0.52, 0.45, 1, 1.2, 2.0, 1.0, 0.55, 0.7, 2.0),
        (-6.5,  (1.2, 2, 4.4), [(42, 110, 8.5, 0.4), (-120, 90, 5, -0.2)],  0.55, 0.50, 2, 0.4, 2.2, 1.4, 0.50, 1.2, 4.0),
        (-1.5,  (1.0, 1, 0.2), [(-52, 120, 11.5, -0.45), (110, 100, 6, 0.3)], 0.56, 0.45, 1, 3.0, 2.4, 1.8, 0.45, 2.2, 0.9),
        (2.2,   (1.0, 1, 3.4), [(18, 95, 9.5, 0.35), (-150, 110, 6, -0.3)], 0.56, 0.50, 2, 5.0, 2.4, 2.0, 0.45, 3.5, 3.1),
        (4.8,   (0.8, 2, 1.6), [(-12, 70, 6.5, -0.3), (88, 90, 5.5, 0.4)],  0.56, 0.40, 1, 2.0, 2.2, 2.0, 0.50, 6.0, 5.3),
        (6.6,   (0.8, 1, 5.3), [(58, 80, 4.2, 0.3), (-82, 70, 3.8, -0.4)],  0.56, 0.40, 2, 0.9, 2.0, 2.0, 0.50, 10.0, 1.5),
        (7.6,   (1.2, 2, 2.9), [(-25, 60, 2.6, 0.2)],                      0.54, 0.30, 1, 4.1, 1.6, 2.0, 0.50, 16.0, 3.7),
        (8.1,   (0.9, 3, 0.8), [],                                        0.54, 0.25, 2, 2.6, 1.4, 2.0, 0.50, 24.0, 0.2),
        (7.6,   (0.5, 2, 4.0), [],                                        0.46, 0.10, 1, 0.0, 1.0, 1.0, 0.50, 30.0, 2.2)]),
    # B: laminas. La cara empinada mira al asiento (mw bajo, ml alto, valle pegado a la cresta siguiente).
    "B": dict(R0=6.0, sun=(25.0, 30.0), rows=[
        (-14.5, (1.0, 1, 0.6), [(40, 140, 7.0, 0.5)],                     0.00, 0.00, 1, 0.0, 0.5, 2.7, 0.80, 0.3, 0.0),
        (-12.0, (1.0, 1, 0.9), [(30, 140, 9.0, 0.5)],                     0.50, 0.60, 1, 1.0, 0.5, 2.7, 0.80, 0.5, 0.7),
        (-6.5,  (1.0, 1, 1.2), [(20, 140, 10.5, 0.5)],                    0.52, 0.60, 1, 1.4, 0.5, 2.7, 0.80, 0.9, 1.4),
        (-1.5,  (1.0, 1, 1.5), [(10, 140, 11.0, 0.5), (-110, 90, 5, -0.3)], 0.54, 0.60, 1, 1.8, 0.5, 2.7, 0.80, 1.6, 2.1),
        (2.5,   (1.0, 1, 1.8), [(0, 140, 10.0, 0.5)],                     0.56, 0.55, 1, 2.2, 0.5, 2.7, 0.80, 3.0, 2.8),
        (5.2,   (0.9, 1, 2.1), [(-12, 130, 7.5, 0.5)],                    0.58, 0.50, 1, 2.6, 0.6, 2.4, 0.75, 6.0, 3.5),
        (7.0,   (0.9, 2, 2.4), [(-30, 110, 4.5, 0.4)],                    0.60, 0.40, 1, 3.0, 0.8, 2.0, 0.70, 12.0, 4.2),
        (8.0,   (0.8, 2, 2.7), [],                                        0.62, 0.30, 2, 0.5, 1.0, 2.0, 0.60, 22.0, 4.9),
        (7.6,   (0.5, 2, 3.0), [],                                        0.62, 0.10, 1, 0.0, 1.0, 1.0, 0.50, 30.0, 5.6)]),
    # C: seda. Masas barridas y cuernos; los pliegues convergen (pellizco fuerte hacia az = -50); contraluz rasante.
    "C": dict(R0=6.0, sun=(150.0, 13.0), rows=[
        (-14.5, (1.5, 1, 2.0), [(60, 120, 7.0, 0.5)],                     0.00, 0.00, 1, 0.0, 2.6, 0.8, 0.60, 0.4, 0.2),
        (-12.0, (1.5, 1, 2.4), [(48, 130, 10.0, 0.55)],                   0.60, 0.65, 1, 0.9, 2.8, 1.2, 0.50, 0.9, 1.4),
        (-5.5,  (1.5, 1, 2.8), [(36, 130, 13.0, 0.55)],                   0.60, 0.65, 1, 0.9, 2.8, 1.6, 0.45, 1.6, 2.6),
        (0.0,   (1.2, 1, 3.2), [(24, 130, 14.0, 0.6), (-120, 100, 6, -0.3)], 0.60, 0.65, 1, 0.9, 2.6, 2.0, 0.45, 3.0, 3.8),
        (4.0,   (1.0, 1, 3.6), [(10, 120, 11.0, 0.6)],                    0.60, 0.60, 1, 0.9, 2.2, 2.0, 0.50, 6.0, 5.0),
        (6.5,   (1.0, 1, 4.1), [(-45, 90, 6.0, -0.3)],                    0.62, 0.45, 1, 0.9, 1.8, 2.0, 0.50, 10.0, 0.9),
        (7.8,   (1.0, 2, 1.0), [],                                        0.62, 0.30, 2, 0.4, 1.4, 2.0, 0.50, 18.0, 2.0),
        (8.2,   (0.8, 2, 3.0), [],                                        0.62, 0.20, 1, 0.0, 1.0, 2.0, 0.50, 26.0, 4.0),
        (7.6,   (0.5, 1, 0.5), [],                                        0.50, 0.10, 1, 0.0, 0.8, 1.0, 0.50, 30.0, 0.0)]),
}


def comp(name):
    """Tabla de nodos por azimut: Rc, Zc, MW, ML, F, D con forma (n, NAZ+1)."""
    c = COMPS[name]
    az = AZT
    rows = c["rows"]
    cum = np.cumsum(np.array([G * (1.0 + a * sk(kg * az + pg, 0.6)) for (_, _, _, G, a, kg, pg, _, _, _, _, _) in rows]), axis=0)
    lnRs = np.log(c["R0"]) + np.log(R_FAR / c["R0"]) * (cum - cum[0]) / (cum[-1] - cum[0])      # pista 0 en R0, ultima en R_FAR, sin cruces
    Rc, Zc, MW, ML, F, D = [], [], [], [], [], []
    for i, (e0, (amp, k, ph), ols, G, a, kg, pg, mw, ml, f, dep, sp) in enumerate(rows):
        R = np.exp(lnRs[i])
        e = e0 + amp * sk(k * az + ph, 0.6)
        for (cd, wd, hh, p) in ols:
            e = e + hh * oleada(az, cd, wd, p)
        sh = (0.5 + 0.5 * np.sin(az + sp)) ** 2                 # filo que nace y se disuelve a lo largo de la cresta
        Rc.append(R); Zc.append(EYE + R * np.tan(np.radians(e)))
        MW.append(mw * (0.15 + 0.85 * sh)); ML.append(ml * (0.3 + 0.7 * sh)); F.append(f + 0 * az)
        D.append(dep * (0.75 + 0.25 * np.sin(2 * az + sp)))
    return [np.array(v) for v in (Rc, Zc, MW, ML, F, D)], c["sun"]


def nodes(T, az):
    x = (np.mod(az + np.pi, 2 * np.pi)) / (2 * np.pi) * NAZ
    i0 = np.clip(np.floor(x).astype(np.int64), 0, NAZ - 1)
    w = x - i0
    return [A[:, i0] * (1 - w) + A[:, i0 + 1] * w for A in T]


def height(T, az, r):
    """H(az, r) en metros. az y r arrays de la misma forma."""
    shp = az.shape
    az = az.ravel(); r = r.ravel()
    Rc, Zc, MW, ML, F, D = nodes(T, az)
    n = Rc.shape[0]
    Rv = SEAT_R + 0.62 * (Rc[0] - SEAT_R)
    Zv = smin(0.0 * Zc[0], Zc[0], 0.3) - HOLLOW
    H = Zv + (0.0 - Zv) * q5((Rv - r) / (Rv - SEAT_R))                       # meseta y bajada a la hondonada
    t = (r - Rv) / (Rc[0] - Rv)
    H = np.where((r > Rv) & (r <= Rc[0]), Zv + (Zc[0] - Zv) * km(t, MW[0]), H)
    for i in range(n - 1):
        Rv = Rc[i] + F[i] * (Rc[i + 1] - Rc[i])
        Zv = smin(Zc[i], Zc[i + 1], 0.6 * D[i]) - D[i]
        t = (Rv - r) / (Rv - Rc[i])
        H = np.where((r > Rc[i]) & (r <= Rv), Zv + (Zc[i] - Zv) * km(t, ML[i]), H)
        t = (r - Rv) / (Rc[i + 1] - Rv)
        H = np.where((r > Rv) & (r <= Rc[i + 1]), Zv + (Zc[i + 1] - Zv) * km(t, MW[i + 1]), H)
    t = (r - Rc[-1]) / (0.25 * Rc[-1])
    H = np.where(r > Rc[-1], Zc[-1] - (Zc[-1] + 30.0) * q5(t), H)           # detras de la ultima cresta: cae y queda oculto
    return H.reshape(shp)


PAL = {
    "P1": dict(lit="#F4F6F6", mid="#D2DAE0", sh="#A9B6C1", deep="#7F8E9C", rim="#FFFFFF", zen="#DCE3E8", hor="#F2F4F5", glow="#FFFFFF"),
    "P2": dict(lit="#F5ECE0", mid="#DCCFC1", sh="#B8A89D", deep="#978883", rim="#FFF9F0", zen="#DDD5CC", hor="#F1E7DA", glow="#FBE9D2"),
    "P3": dict(lit="#FBE6E4", mid="#E7D6EA", sh="#C2C6EA", deep="#A3AEDD", rim="#FFF4EC", zen="#F0EEF0", hor="#FAD9C6", glow="#FFEBCF"),
    "P4": dict(lit="#F6FBFE", mid="#BDDCF2", sh="#8FBCE2", deep="#6C9FCB", rim="#FFFFFF", zen="#CFE6FA", hor="#EEF7FD", glow="#FFFFFF"),
}


def lin(hx):
    c = np.array([int(hx[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def metido(E, c0=3.0, g0=1.2):
    """Tuck por columna. E (W, NR) = elevacion vista desde el ojo. Para cada cresta visible de adelante j (el borde donde
    empieza un tramo oculto): termino_j = S(g_j/g0) * (1 - S((E - E_j)/c0)), con E_j = elevacion de esa cresta y g_j = lo mas
    hondo que el terreno se hunde bajo el horizonte ENTRE esa cresta y el punto. Tuck = 1 - max_j. Es continuo en azimut: un
    tramo oculto que nace entra con peso 0, y dos tramos que se funden no cambian nada."""
    W, n = E.shape
    CM = np.maximum.accumulate(E, axis=1)
    vis = E >= CM - 1e-9
    tuck = np.ones_like(E)
    MAXJ = 16
    G = np.zeros((MAXJ, W)); MB = np.full((MAXJ, W), -90.0); cnt = np.zeros(W, dtype=np.int64)
    cur_g = np.zeros(W)
    S = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0.0, 1.0))
    for k in range(n):
        hid = ~vis[:, k]
        cur_g = np.where(hid, np.maximum(cur_g, CM[:, k] - E[:, k]), cur_g)
        closing = vis[:, k] & (cur_g > 0.0)
        if closing.any():
            cols = np.nonzero(closing)[0]
            G[:, cols] = np.maximum(G[:, cols], cur_g[cols][None, :])     # las crestas anteriores tambien tienen ese hueco delante del punto
            j = np.minimum(cnt[cols], MAXJ - 1)
            G[j, cols] = cur_g[cols]
            MB[j, cols] = CM[cols, max(k - 1, 0)]
            for jj in range(MAXJ):                                        # los casilleros sin usar no pesan
                G[jj, cols] = np.where(jj > j, 0.0, G[jj, cols])
            cnt[cols] += 1
            cur_g[cols] = 0.0
        Gk = np.maximum(G, np.where(np.arange(MAXJ)[:, None] < cnt[None, :], cur_g[None, :], 0.0))
        tk = 1.0 - np.max(S(Gk / g0) * (1.0 - S((E[:, k][None, :] - MB) / c0)), axis=0)
        tuck[:, k] = np.where(hid, np.minimum(tk, 1.0 - S(cur_g / g0)), tk)
    return tuck, CM, vis


def render(cname, pname, out, yaw=0.0, W=960, fovh=100.0, knobs=None):
    Hh = int(W * 0.625)
    K = dict(Wrap=0.35, ShadowAmt=0.85, OccAmt=0.7, TuckAmt=0.85, DeepAmt=0.9, RimAmt=0.55, NS=72)
    if knobs:
        K.update(knobs)
    T, (sunaz, sunel) = comp(cname)
    P = {k: lin(v) for k, v in PAL[pname].items()}
    f = (W / 2) / np.tan(np.radians(fovh / 2))
    u = (np.arange(W) + 0.5 - W / 2)
    az = np.radians(yaw) - np.arctan(u / f)                      # az positivo a la izquierda
    r = RMIN * (RMAX / RMIN) ** (np.arange(NR) / (NR - 1.0))
    AZ, RR = np.meshgrid(az, r, indexing="ij")                   # (W, NR)
    Hg = height(T, AZ, RR)
    E = np.degrees(np.arctan2(Hg - EYE, RR))
    # normal: derivadas del modelo por diferencias centradas chicas (no de la grilla)
    dr_ = 0.002 * RR
    dr = (height(T, AZ, RR + dr_) - height(T, AZ, RR - dr_)) / (2 * dr_)
    da = 0.0006
    gt = (height(T, AZ + da, RR) - height(T, AZ - da, RR)) / (2 * da) / RR
    gx = dr * np.cos(AZ) - gt * np.sin(AZ)
    gy = dr * np.sin(AZ) + gt * np.cos(AZ)
    N = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    # sombra larga y blanda
    sa, se = np.radians(sunaz), np.radians(sunel)
    L = np.array([np.cos(se) * np.cos(sa), np.cos(se) * np.sin(sa), np.sin(se)])
    X, Y = RR * np.cos(AZ), RR * np.sin(AZ)
    sunv = np.ones_like(Hg)
    NS = K["NS"]
    for j in range(NS):
        s = (0.08 + 1.75 * (j + 0.5) / NS) ** 2 * (0.35 * RR + 3.0)
        xs, ys = X + s * np.cos(sa), Y + s * np.sin(sa)
        hs = height(T, np.arctan2(ys, xs), np.maximum(np.hypot(xs, ys), 0.01))
        pen = 0.07 + 0.11 * (j + 0.5) / NS
        sunv = np.minimum(sunv, np.clip((Hg + s * np.tan(se) - hs) / s / pen + 0.5, 0.0, 1.0))
    sunv = sunv * sunv * (3 - 2 * sunv)
    # oclusion del cielo: horizonte en 6 direcciones
    occ = np.zeros_like(Hg)
    for d in range(6):
        a = sa + 0.5 + d * np.pi / 3
        hz = np.zeros_like(Hg)
        for j in range(6):
            s = (0.2 + 0.8 * (j + 0.5) / 6) ** 2 * (0.25 * RR + 2.0)
            xs, ys = X + s * np.cos(a), Y + s * np.sin(a)
            hs = height(T, np.arctan2(ys, xs), np.maximum(np.hypot(xs, ys), 0.01))
            hz = np.maximum(hz, (hs - Hg) / s)
        occ += 1.0 - np.sin(np.arctan(hz))
    occ /= 6.0
    tuck, CM, vis = metido(E)
    # linea de luz: solo en la muestra de la cresta, pesada por el filo (pendiente de llegada)
    Rc, Zc, MW, ML, F, D = nodes(T, az)
    rim = np.zeros_like(Hg)
    for i in range(Rc.shape[0]):
        wpx = 0.009 * Rc[i][:, None]
        rim = np.maximum(rim, np.clip(1.0 - np.abs(RR - Rc[i][:, None]) / wpx, 0, 1) * np.clip(MW[i][:, None] / 2.0, 0, 1))
    # --- imagen
    v = (Hh / 2 - (np.arange(Hh) + 0.5))
    img = np.zeros((Hh, W, 3))
    gl = np.radians(sunaz)
    for c in range(W):
        el = np.degrees(np.arctan(v * np.cos(np.arctan(u[c] / f)) / f))
        k = np.searchsorted(CM[c], el, side="left")
        hit = k < NR
        k1 = np.clip(k, 1, NR - 1)
        n = N[c][k1]
        sv, oc, tk, rl = sunv[c][k1], occ[c][k1], tuck[c][k1], rim[c][k1]
        d = np.clip((n @ L + K["Wrap"]) / (1 + K["Wrap"]), 0, 1)
        d = d * d * (3 - 2 * d)
        kk = np.clip(d * (1 - K["ShadowAmt"] * (1 - sv)), 0, 1)
        amb = (1 - K["OccAmt"] * (1 - oc)) * (1 - K["TuckAmt"] * (1 - tk))
        col = ((P["sh"][None] * (1 - kk)[:, None] + P["mid"][None] * kk[:, None]) * (1 - kk)[:, None]
               + (P["mid"][None] * (1 - kk)[:, None] + P["lit"][None] * kk[:, None]) * kk[:, None])
        dp = np.clip(K["DeepAmt"] * (1 - amb) * (1 - 0.6 * kk), 0, 1)[:, None]
        col = col * (1 - dp) + P["deep"][None] * dp
        rr_ = np.clip(K["RimAmt"] * rl, 0, 1)[:, None]
        col = col * (1 - rr_) + P["rim"][None] * rr_
        elr = np.radians(el)
        t = np.clip(np.sin(elr) / 0.75, 0, 1); t = t * t * (3 - 2 * t)
        sky = P["hor"][None] * (1 - t)[:, None] + P["zen"][None] * t[:, None]
        gaz = (0.5 + 0.5 * np.cos(az[c] - gl)) ** 3
        ge = np.clip(np.abs(np.sin(elr) - 0.05) / 0.5, 0, 1)
        gg = np.clip(0.8 * gaz * (1 - ge * ge * (3 - 2 * ge)), 0, 1)[:, None]
        sky = sky * (1 - gg) + P["glow"][None] * gg
        img[:, c] = np.where(hit[:, None], col, sky)
    rng = np.random.default_rng(1)
    out8 = (srgb(img) * 255.0 + rng.uniform(-0.5, 0.5, img.shape)).round().clip(0, 255).astype(np.uint8)
    Image.fromarray(out8).save(out)
    cielo = float(np.mean(~(np.searchsorted(CM[W // 2], np.degrees(np.arctan(v / f))) < NR)))
    print(out, "| sol az %.0f el %.0f | pendiente max %.2f | cielo en la columna central %.0f %% | R de las pistas al frente (m): %s"
          % (sunaz, sunel, np.abs(dr).max(), 100 * cielo, " ".join("%.0f" % x for x in Rc[:, W // 2])))


if __name__ == "__main__":
    cname, pname, out = sys.argv[1], sys.argv[2], sys.argv[3]
    yaw = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    W = int(sys.argv[5]) if len(sys.argv) > 5 else 960
    render(cname, pname, out, yaw, W)
