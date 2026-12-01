# -*- coding: utf-8 -*-
"""eleg_model.py - Entorno Elegante (2026-11-22, E0): el modelo de forma LIMPIO + la malla polar conforme + los horneados.

Sale de boceto_modelo.py (Fable): misma tabla COMPS, mismas funciones de forma (q5, km, sk, smin, oleada). Diferencias:
  - la tabla de pistas se evalua EXACTA en el azimut de cada sector (comp_at), no interpolada;
  - cada anillo conoce su tramo (meseta, hondonada, barlovento, cresta, sotavento, caida) y su altura se calcula con la
    formula de ESE tramo: las dos filas de una cresta (R - eps, R + eps) llevan la altura y la normal de su lado;
  - normal analitica = derivada del modelo (diferencias centradas de 1e-6 en doble precision, sin cruzar de tramo);
  - horneados: Sun (sombra larga blanda), Occ (cielo visto), Tuck (metido), Line, Dz/Ph, Mv/Tone, Str/StrMask.

Plan: docs/entorno-breath-elegante/PLAN.md §3.3-3.5. Coordenadas del MODELO: metros, X al frente, Y a la IZQUIERDA, Z arriba
(el importador de Unreal invierte Y: en Unreal queda X al frente, Y a la derecha, y la izquierda sigue siendo la izquierda).

  python eleg_model.py A [S] [salida.npz]      -> arma la malla y los horneados, y guarda todo en un .npz
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import boceto_modelo as BM  # noqa: E402  (COMPS y las funciones de forma)

EYE = BM.EYE                 # 1,2 m
SEAT_R = BM.SEAT_R           # 1,6 m
HOLLOW = BM.HOLLOW           # 0,30 m
R_FAR = BM.R_FAR             # 640 m
q5, km, sk, smin, oleada = BM.q5, BM.km, BM.sk, BM.smin, BM.oleada
SEAT_RINGS = (0.35, 0.80, 1.60)
WIND_N = (9, 9, 9, 8, 7, 7, 6, 5, 5)          # anillos de barlovento de las crestas 1..9
WIND_EXP = 1.6     # cuanto se aprietan los anillos del barlovento hacia la cresta
W_FRAC = 0.0012    # filas vecinas de la cresta: R +- W_FRAC * r (la linea de luz vive entre R +- eps y R +- w)
WIND0_N = 9        # anillos de la subida a la cresta 0 (+1)
SECTORES_FN = None # si no es None: fn(name, S) -> azimuts (comps_e4.sectores_curv)
TUCK_C0, TUCK_G0 = 3.0, 1.2   # metido: ancho de la franja oscura sobre la silueta de adelante (grados) y hondura que la enciende
SMIN_R = 0.0       # E4 lo sube (ver comp_at)
SUAVE_TUCK = 2     # idem sobre Tuck
SUAVE_SUN = 3      # pasadas del binomial de 5 a lo largo del anillo sobre Sun (los quiebres del min)
PEN_MIN = 5.0      # penumbra minima en celdas radiales locales: ninguna sombra mas angosta que la malla (sin dientes)
TONE = (0.0, 0.6, -0.5, 0.8, -0.7, 0.4, -0.3, 0.5, -0.4, 0.0)   # tono de cada capa (±1; ToneAmt lo escala)


def kmg(t, m, g):
    """E5d: perfil de ladera que en un paso (g -> 0) se vuelve recta. Con lomas altas, el perfil km (plano arriba y abajo)
    dejaba en el paso una escalera, y el borde de cada escalon formaba silueta entre dos anillos (horizonte de A 0,3 px)."""
    return g * km(t, m) + (1.0 - g) * np.clip(t, 0.0, 1.0)


def kmp(t, m):
    """K_m'(t)."""
    t = np.clip(t, 0.0, 1.0)
    return 3.0 * t * t * (4.0 - m) + 4.0 * t ** 3 * (m - 3.0)


GAP_SIG = 12.0   # grados: suavizado de la elevacion que decide los pasos
GAP_SIG_G = 10.0   # grados: suavizado del peso del paso
TONE_GAP = 0.5   # tono de las filas con pasos
RV0_F = 0.62   # donde empieza a subir la planicie: fraccion del camino asiento -> primera fila (E5d: antes)


def _row_e(row, az):
    """Elevacion (grados) de la cresta de una fila en los azimuts az."""
    e0, (amp, k, ph), ols = row[0], row[1], row[2]
    e = e0 + amp * sk(k * az + ph, 0.6)
    for (cd, wd, hh, p) in ols:
        e = e + hh * oleada(az, cd, wd, p)
    return e


def comp_at(name, az):
    """Tabla de la composicion evaluada EXACTA en los azimuts az (rad). Devuelve dict de arrays (n, len(az)) y el sol."""
    c = BM.COMPS[name]
    az = np.asarray(az, dtype=np.float64)
    rows = c["rows"]
    cum = np.cumsum(np.array([G * (1.0 + a * sk(kg * az + pg, 0.6)) for (_, _, _, G, a, kg, pg, _, _, _, _, _) in rows]), axis=0)
    lnR0 = np.log(c["R0"]) + 0.0 * az
    if c.get("R0var") is not None:         # E5c: la primera fila a distancia variable con el azimut (sin anillo cerrado)
        A0, p1, p2 = c["R0var"]
        lnR0 = lnR0 + A0 * (0.6 * sk(az + p1, 0.6) + 0.4 * np.sin(2.0 * az + p2))
    lnRs = lnR0 + (np.log(R_FAR) - lnR0) * (cum - cum[0]) / (cum[-1] - cum[0])
    out = {k: [] for k in ("Rc", "Zc", "MW", "ML", "F", "D", "SH")}
    for i, (e0, (amp, k, ph), ols, G, a, kg, pg, mw, ml, f, dep, sp) in enumerate(rows):
        R = np.exp(lnRs[i])
        e = e0 + amp * sk(k * az + ph, 0.6)
        for (cd, wd, hh, p) in ols:
            e = e + hh * oleada(az, cd, wd, p)
        sh = (0.5 + 0.5 * np.sin(az + sp)) ** 2
        out["Rc"].append(R)
        out["Zc"].append(EYE + R * np.tan(np.radians(e)))
        out["MW"].append(mw * (0.15 + 0.85 * sh))
        out["ML"].append(ml * (0.3 + 0.7 * sh))
        out["F"].append(f + 0.0 * az)
        out["D"].append(dep * (0.75 + 0.25 * np.sin(2 * az + sp)))
        out["SH"].append(sh)
    T = {k: np.array(v) for k, v in out.items()}
    n = T["Rc"].shape[0]
    # E5c: PASOS. En las filas de c["gaps"] la cresta se aplana hacia la recta que une la fila de adelante con la de atras
    # donde la fila es baja (g -> 0): la fila deja de ser un anillo y queda en lomas sueltas con pasos para ver lejos.
    # g = q5 de la elevacion de la fila entre dos percentiles medidos en una grilla FIJA (igual para malla y horneados).
    G_ = np.ones_like(T["Rc"])
    if c.get("gaps"):
        NF = 36000
        azf = np.linspace(-np.pi, np.pi, NF, endpoint=False)
        fk = np.fft.rfftfreq(NF, d=360.0 / NF)                   # ciclos por grado
        for (i, plo, phi) in c["gaps"]:
            # la elevacion de la fila suavizada en azimut (gaussiana de GAP_SIG grados, circular): los extremos de cada loma
            # quedan redondeados y anchos, no un corte radial
            ef = np.fft.irfft(np.fft.rfft(_row_e(rows[i], azf)) * np.exp(-0.5 * (2 * np.pi * fk * GAP_SIG) ** 2), NF)
            lo, hi = np.percentile(ef, plo), np.percentile(ef, phi)
            gf = q5((ef - lo) / (hi - lo))
            # y g misma suavizada (GAP_SIG_G grados): limita cuan rapido cambia en azimut; el valle de atras de un paso
            # pasa de surco a recta, y ese cambio de altura tiene que ser lento
            gf = np.fft.irfft(np.fft.rfft(gf) * np.exp(-0.5 * (2 * np.pi * fk * GAP_SIG_G) ** 2), NF)
            g = np.interp(np.mod(az + np.pi, 2 * np.pi) - np.pi, azf, gf, period=2 * np.pi)
            r0, z0 = (SEAT_R, 0.0 * az) if i == 0 else (T["Rc"][i - 1], T["Zc"][i - 1])
            r1, z1 = T["Rc"][i + 1], T["Zc"][i + 1]
            zl = z0 + (z1 - z0) * (T["Rc"][i] - r0) / (r1 - r0)
            T["Zc"][i] = zl + g * (T["Zc"][i] - zl)
            T["D"][i] = T["D"][i] * g
            G_[i] = g
    T["G"] = G_
    # valles: Rv[i], Zv[i] entre la cresta i y la i+1 (i = 0..n-2); Rv0/Zv0 = la hondonada del asiento
    T["Rv"] = T["Rc"][:-1] + T["F"][:-1] * (T["Rc"][1:] - T["Rc"][:-1])
    # ancho del minimo suave: 0,6 dep (el del boceto) + SMIN_R del espaciado entre crestas. Con valles poco hondos y crestas
    # que se cruzan rapido en azimut, solo 0,6 dep dejaba un pliegue de pocos grados en el fondo del valle (E4)
    wv = 0.6 * T["D"][:-1] + SMIN_R * (T["Rc"][1:] - T["Rc"][:-1])
    T["Zv"] = smin(T["Zc"][:-1], T["Zc"][1:], wv) - T["D"][:-1]
    gl = G_[:-1]                                                  # en el paso el valle es la recta (sin surco que dibuje el anillo)
    T["Zv"] = gl * T["Zv"] + (1.0 - gl) * (T["Zc"][:-1] + T["F"][:-1] * (T["Zc"][1:] - T["Zc"][:-1]))
    T["Rv0"] = SEAT_R + RV0_F * (T["Rc"][0] - SEAT_R)
    T["Zv0"] = smin(0.0 * T["Zc"][0], T["Zc"][0], 0.3) - HOLLOW
    T["n"] = n
    return T, c["sun"]


# ------------------------------------------------------------------ sectores
def sectores(S=640, step_front=0.45, step_back=0.82, a0=90.0, a1=110.0):
    """Azimuts de los S sectores (rad, de -pi a pi, az = 0 incluido). Paso 0,45 grados adelante y 0,82 atras, con una
    transicion quintica entre |az| = a0 y a1 (el paso es continuo). Se normaliza para que entren exactamente S."""
    g = np.linspace(-180.0, 180.0, 360 * 400 + 1)
    w = q5((np.abs(g) - a0) / (a1 - a0))
    step = step_front + (step_back - step_front) * w
    dens = 1.0 / step
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (dens[1:] + dens[:-1]) * np.diff(g))])
    cum *= S / cum[-1]
    targets = np.arange(S, dtype=np.float64)              # cum(-180) = 0 ; cum(0) = S/2 (simetrico) -> az = 0 es un sector
    az_deg = np.interp(targets, cum, g)
    return np.radians(az_deg)


# ------------------------------------------------------------------ anillos
def ring_plan(T):
    """Lista de anillos (en orden de radio creciente). Cada anillo = (tipo, i, parametro). Los radios dependen del azimut."""
    n = T["n"]
    P = [("seat", -1, r) for r in SEAT_RINGS]
    P += [("down", -1, j / 6.0) for j in range(1, 7)]                          # meseta -> fondo de la hondonada (incluido)
    P += [("wind", 0, 1.0 - (1.0 - j / float(WIND0_N)) ** WIND_EXP) for j in range(1, WIND0_N)]      # fondo -> cresta 0 (sin el fondo ni la cresta)
    for i in range(n):
        P += [("crest", i, -2.0), ("crest", i, -1.0), ("crest", i, 1.0), ("crest", i, 2.0)]   # R-w, R-eps, R+eps, R+w
        if i < n - 1:
            P += [("lee", i, 1.0 - (j / 4.0) ** 1.6) for j in range(1, 4)]
            m = WIND_N[i]
            P += [("wind", i + 1, 1.0 - (1.0 - j / float(m)) ** WIND_EXP) for j in range(0, m)]   # j = 0 es el fondo del valle
    P += [("back", n - 1, j / 4.0) for j in range(1, 5)]
    return P


def eps_w(r):
    return np.maximum(0.005, 0.00035 * r), W_FRAC * r


def ring_r(T, kind, i, p):
    """Radio del anillo para todos los sectores."""
    Rc = T["Rc"]
    if kind == "seat":
        return np.full(Rc.shape[1], p)
    if kind == "down":
        return SEAT_R + p * (T["Rv0"] - SEAT_R)
    if kind == "wind":
        rv = T["Rv0"] if i == 0 else T["Rv"][i - 1]
        e, w = eps_w(Rc[i])
        return rv + p * (Rc[i] - 2.0 * w - rv)          # el ultimo anillo nunca pasa la fila R - w de la cresta
    if kind == "crest":
        e, w = eps_w(Rc[i])
        return Rc[i] + (e if abs(p) == 1.0 else w) * np.sign(p)
    if kind == "lee":
        e, w = eps_w(Rc[i])
        return T["Rv"][i] - p * (T["Rv"][i] - Rc[i] - 2.0 * w)
    if kind == "back":
        return Rc[i] * (1.0 + 0.25 * p)
    raise ValueError(kind)


def ring_h(T, kind, i, r, p=0.0):
    """Altura (m) con la formula del tramo del anillo, en el radio r (array por sector)."""
    Rc, Zc = T["Rc"], T["Zc"]
    if kind == "seat":
        return 0.0 * r
    if kind == "down":
        rv, zv = T["Rv0"], T["Zv0"]
        return zv + (0.0 - zv) * q5((rv - r) / (rv - SEAT_R))
    side = kind
    if kind == "crest":
        side = "wind_c" if p < 0 else "lee_c"
    if side in ("wind", "wind_c"):
        rv = T["Rv0"] if i == 0 else T["Rv"][i - 1]
        zv = T["Zv0"] if i == 0 else T["Zv"][i - 1]
        t = (r - rv) / (Rc[i] - rv)
        return zv + (Zc[i] - zv) * kmg(t, T["MW"][i], T["G"][i])
    if side in ("lee", "lee_c"):
        if i == T["n"] - 1:                                           # la ultima cresta cae y queda oculta
            t = (r - Rc[i]) / (0.25 * Rc[i])
            return Zc[i] - (Zc[i] + 30.0) * q5(t)
        t = (T["Rv"][i] - r) / (T["Rv"][i] - Rc[i])
        return T["Zv"][i] + (Zc[i] - T["Zv"][i]) * kmg(t, T["ML"][i], T["G"][i])
    if kind == "back":
        t = (r - Rc[i]) / (0.25 * Rc[i])
        return Zc[i] - (Zc[i] + 30.0) * q5(t)
    raise ValueError(kind)


# ------------------------------------------------------------------ altura en cualquier punto (para la sombra y el metido)
class Campo:
    """H(x, y) con la tabla de pistas muestreada fino en azimut (NAZ) e interpolada. Solo para los horneados."""

    def __init__(self, name, NAZ=16384):
        self.az = np.linspace(-np.pi, np.pi, NAZ + 1)
        self.T, self.sun = comp_at(name, self.az)
        self.NAZ = NAZ
        self.keys = ("Rc", "Zc", "MW", "ML", "F", "D", "G")

    def nodes(self, az):
        x = (np.mod(az + np.pi, 2 * np.pi)) / (2 * np.pi) * self.NAZ
        i0 = np.clip(np.floor(x).astype(np.int64), 0, self.NAZ - 1)
        w = x - i0
        return [self.T[k][:, i0] * (1 - w) + self.T[k][:, i0 + 1] * w for k in self.keys]

    def h_polar(self, az, r):
        shp = np.shape(az)
        az = np.ravel(az); r = np.ravel(r)
        Rc, Zc, MW, ML, F, D, Gp = self.nodes(az)
        n = Rc.shape[0]
        Rv = SEAT_R + RV0_F * (Rc[0] - SEAT_R)
        Zv = smin(0.0 * Zc[0], Zc[0], 0.3) - HOLLOW
        H = Zv + (0.0 - Zv) * q5((Rv - r) / (Rv - SEAT_R))
        t = (r - Rv) / (Rc[0] - Rv)
        H = np.where((r > Rv) & (r <= Rc[0]), Zv + (Zc[0] - Zv) * kmg(t, MW[0], Gp[0]), H)
        for i in range(n - 1):
            Rv = Rc[i] + F[i] * (Rc[i + 1] - Rc[i])
            Zv = smin(Zc[i], Zc[i + 1], 0.6 * D[i] + SMIN_R * (Rc[i + 1] - Rc[i])) - D[i]
            Zv = Gp[i] * Zv + (1.0 - Gp[i]) * (Zc[i] + F[i] * (Zc[i + 1] - Zc[i]))
            t = (Rv - r) / (Rv - Rc[i])
            H = np.where((r > Rc[i]) & (r <= Rv), Zv + (Zc[i] - Zv) * kmg(t, ML[i], Gp[i]), H)
            t = (r - Rv) / (Rc[i + 1] - Rv)
            H = np.where((r > Rv) & (r <= Rc[i + 1]), Zv + (Zc[i + 1] - Zv) * kmg(t, MW[i + 1], Gp[i + 1]), H)
        t = (r - Rc[-1]) / (0.25 * Rc[-1])
        H = np.where(r > Rc[-1], Zc[-1] - (Zc[-1] + 30.0) * q5(t), H)
        return H.reshape(shp)

    def h_xy(self, x, y):
        return self.h_polar(np.arctan2(y, x), np.maximum(np.hypot(x, y), 1e-4))


# ------------------------------------------------------------------ la malla
def build(name="A", S=640, perturb=None, use_min=False, verbose=True):
    t0 = time.time()
    az = SECTORES_FN(name, S) if SECTORES_FN is not None else sectores(S)
    T, sun = comp_at(name, az)
    if perturb is not None:                         # control positivo: corre una cresta (indice, metros) solo en la malla
        T["Rc"][perturb[0]] = T["Rc"][perturb[0]] + perturb[1]
    plan = ring_plan(T)
    NRg = len(plan)
    R = np.zeros((NRg, S)); H = np.zeros((NRg, S))
    for k, (kind, i, p) in enumerate(plan):
        R[k] = ring_r(T, kind, i, p)
        H[k] = ring_h(T, kind, i, R[k], p)
    # --- normal analitica: derivadas del tramo de cada anillo (sin cruzar de tramo)
    da = 1e-6
    Tp, _ = comp_at(name, az + da)
    Tm, _ = comp_at(name, az - da)
    for TT in (Tp, Tm):
        if perturb is not None:
            TT["Rc"][perturb[0]] = TT["Rc"][perturb[0]] + perturb[1]
    dHr = np.zeros_like(R); dHa = np.zeros_like(R)
    for k, (kind, i, p) in enumerate(plan):
        r = R[k]
        dr = 1e-6 * np.maximum(r, 1.0)
        if kind == "crest":            # la fila de la cresta queda de SU lado: derivada unilateral en r (orden 2)
            sgn = -1.0 if p < 0 else 1.0
            h0 = H[k]
            h1 = ring_h(T, kind, i, r + sgn * dr, p)
            h2 = ring_h(T, kind, i, r + 2 * sgn * dr, p)
            dHr[k] = sgn * (-3 * h0 + 4 * h1 - h2) / (2 * dr)
        else:
            dHr[k] = (ring_h(T, kind, i, r + dr, p) - ring_h(T, kind, i, r - dr, p)) / (2 * dr)
        dHa[k] = (ring_h(Tp, kind, i, r, p) - ring_h(Tm, kind, i, r, p)) / (2 * da)
    gt = dHa / np.maximum(R, 1e-6)
    ca, sa = np.cos(az)[None, :], np.sin(az)[None, :]
    gx = dHr * ca - gt * sa
    gy = dHr * sa + gt * ca
    N = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    X = R * ca; Y = R * sa
    if verbose:
        print("malla: anillos %d sectores %d vertices %d  (%.1f s)" % (NRg, S, 1 + NRg * S, time.time() - t0))
    return dict(name=name, az=az, T=T, sun=sun, plan=plan, R=R, H=H, X=X, Y=Y, N=N, dHr=dHr)


def bake(M, NS=64, verbose=True):
    """Horneados por vertice: Sun, Occ, Tuck, Line, Dz, Ph, Mv, Tone, Str, StrMask."""
    t0 = time.time()
    name, T, plan, R, H, X, Y = M["name"], M["T"], M["plan"], M["R"], M["H"], M["X"], M["Y"]
    NRg, S = R.shape
    campo = Campo(name)
    sunaz, sunel = M["sun"]
    sa, se = math.radians(sunaz), math.radians(sunel)
    # ---- Sun: 64 muestras hacia el sol, de 20 cm a 0,5 r + 150 m; penumbra 0,06 -> 0,16; minimo; smoothstep
    smax = 0.5 * R + 150.0
    sun = np.ones_like(H)
    dRl = np.maximum(np.abs(np.diff(R, axis=0, prepend=R[:1])), np.abs(np.diff(R, axis=0, append=R[-1:])))
    pmin = PEN_MIN * dRl                     # penumbra minima = PEN_MIN celdas radiales locales (anti dientes)
    s0 = 0.02 * R + 0.3                      # la autosombra cercana la hace N.L en el pixel; aca solo la sombra arrojada
    for j in range(NS):
        s = s0 * (smax / s0) ** (j / (NS - 1.0))
        hs = campo.h_xy(X + s * math.cos(sa), Y + s * math.sin(sa))
        pen = 0.06 + 0.10 * j / (NS - 1.0)
        sun = np.minimum(sun, np.clip((H + s * math.tan(se) - hs) / (s * pen + pmin) + 0.5, 0.0, 1.0))
    # sin smoothstep final: el minimo ya es blando y el smoothstep afilaba la penumbra x1,5 (aserción 5)
    if verbose:
        print("  Sun %.1f s" % (time.time() - t0))
    # ---- Occ: horizonte en 8 direcciones x 8 muestras
    occ = np.zeros_like(H)
    for d in range(8):
        a = sa + 0.3 + d * np.pi / 4.0
        hz = np.zeros_like(H)
        for j in range(8):
            s = (0.2 + 0.8 * (j + 0.5) / 8.0) ** 2 * (0.25 * R + 2.0)
            hs = campo.h_xy(X + s * math.cos(a), Y + s * math.sin(a))
            hz = np.maximum(hz, (hs - H) / s)
        occ += 1.0 - np.sin(np.arctan(hz))
    occ /= 8.0
    if verbose:
        print("  Occ %.1f s" % (time.time() - t0))
    # ---- Tuck: el metido de boceto_modelo, sobre una grilla radial fina + los radios de los vertices, por sector
    rf = 0.6 * (1.32 * R_FAR / 0.6) ** (np.arange(1500) / 1499.0)
    rr = np.concatenate([np.repeat(rf[None, :], S, 0), R.T], axis=1)        # (S, 1500 + NRg)
    order = np.argsort(rr, axis=1, kind="stable")
    rs = np.take_along_axis(rr, order, 1)
    hh = campo.h_polar(np.repeat(M["az"][:, None], rs.shape[1], 1), rs)
    # los vertices con su altura EXACTA (no la interpolada)
    isv = order >= 1500
    vidx = np.where(isv, order - 1500, 0)
    hh = np.where(isv, H.T[np.arange(S)[:, None], vidx], hh)
    E = np.degrees(np.arctan2(hh - EYE, rs))
    tk, CM, vis = BM.metido(E, c0=TUCK_C0, g0=TUCK_G0)
    tuck = np.ones_like(H)
    visv = np.ones_like(H, dtype=bool)
    rows_, cols_ = np.nonzero(isv)
    tuck[vidx[rows_, cols_], rows_] = tk[rows_, cols_]
    visv[vidx[rows_, cols_], rows_] = vis[rows_, cols_]
    # filtro de horneado a lo largo de cada anillo (binomial de 5, dos pasadas): el min de la sombra y el max del metido
    # dejan quiebres de pendiente entre sectores; esto los redondea sin correr los bordes
    def suave(A, n=2):
        for _ in range(n):
            A = (np.roll(A, 2, 1) + 4 * np.roll(A, 1, 1) + 6 * A + 4 * np.roll(A, -1, 1) + np.roll(A, -2, 1)) / 16.0
        return A
    sun = suave(sun, SUAVE_SUN); occ = suave(occ, 1); tuck = suave(tuck, SUAVE_TUCK)
    if verbose:
        print("  Tuck %.1f s" % (time.time() - t0))
    # ---- canales por anillo
    line = np.full_like(H, 0.5)
    Dz = np.zeros_like(H); Ph = np.zeros_like(H); Tone = np.zeros_like(H); Str = np.zeros_like(H)
    n = T["n"]
    PH = [((0.6180339887 * (i + 1)) % 1.0) for i in range(n)]
    zvp = [T["Zv0"]] + [T["Zv"][i] for i in range(n - 1)]                    # valle de adelante de la cresta i
    zvn = [T["Zv"][i] for i in range(n - 1)] + [None]                         # valle de atras
    # E5c: en un paso (G -> 0) la fila no tiene linea (la linea va en la textura de cada pose). El tono NO depende de G:
    # el tono solo vive en la malla de la pose A, y si siguiera a los pasos de A dibujaria cunas fijas en B y C. Las filas
    # con pasos llevan el tono a la mitad (TONE_GAP): menos banda de anillo, igual en las tres poses.
    Gt = T.get("G", np.ones_like(T["Rc"]))
    gapr = [gp[0] for gp in (BM.COMPS[name].get("gaps") or [])]
    TE = [TONE[i] * (TONE_GAP if i in gapr else 1.0) + 0.0 * Gt[i] for i in range(n)]
    tone_v = [TONE[0] + 0.0 * TE[0]] + [0.5 * (TE[i] + TE[i + 1]) for i in range(n - 1)]
    for k, (kind, i, p) in enumerate(plan):
        r = R[k]
        if kind in ("seat", "down"):
            Tone[k] = TONE[0]; Str[k] = -0.5
            continue
        zback = zvn[i] if zvn[i] is not None else zvp[i]
        relief = T["Zc"][i] - 0.5 * (zvp[i] + zback)
        if kind == "crest":
            Dz[k] = relief
            Ph[k] = PH[i]
            Tone[k] = TE[i]
            Str[k] = i
            if abs(p) == 1.0:
                line[k] = 0.5 + 0.5 * np.clip(T["MW"][i] / 2.0, 0.0, 1.0) * Gt[i]
        elif kind == "wind":
            rv = T["Rv0"] if i == 0 else T["Rv"][i - 1]
            t = (r - rv) / (T["Rc"][i] - rv)
            Dz[k] = km(t, T["MW"][i]) * relief
            Ph[k] = PH[i]
            tv = tone_v[i]
            Tone[k] = tv + (TE[i] - tv) * t
            Str[k] = i - 0.5 * (1.0 - t)
            if p == 0.0 and i > 0:                     # fondo del valle: grieta al pie de una cara empinada
                line[k] = 0.5 - 0.5 * np.clip((T["ML"][i - 1] - 1.2) / 1.2, 0.0, 1.0) * Gt[i - 1]
        elif kind == "lee":
            t = (T["Rv"][i] - r) / (T["Rv"][i] - T["Rc"][i])
            Dz[k] = km(t, T["ML"][i]) * relief
            Ph[k] = PH[i]
            tv = tone_v[i + 1]
            Tone[k] = tv + (TE[i] - tv) * t
            Str[k] = i + 0.5 * (1.0 - t)
        elif kind == "back":
            Dz[k] = relief * (1.0 - q5(p))
            Ph[k] = PH[i]
            Tone[k] = TE[i]
            Str[k] = i + 0.5
    Mv = q5((R - 6.0) / (25.0 - 6.0))
    if verbose:
        print("horneados listos (%.1f s)" % (time.time() - t0))
    M.update(Sun=sun, Occ=occ, Tuck=tuck, Line=line, Dz=Dz * 100.0, Ph=Ph, Mv=Mv, Tone=Tone, Str=Str,
             StrMask=np.zeros_like(H), Vis=visv)
    return M


def save(M, path):
    keys = ["az", "R", "H", "X", "Y", "N", "Sun", "Occ", "Tuck", "Line", "Dz", "Ph", "Mv", "Tone", "Str", "StrMask"]
    np.savez_compressed(path, **{k: M[k] for k in keys}, sun=np.array(M["sun"]), name=M["name"])


if __name__ == "__main__":
    import eleg_model as _EM          # la copia importable: comps_e4 ajusta ESA (no __main__)
    name = sys.argv[1] if len(sys.argv) > 1 else "A"
    if name == "E":
        import comps_e4  # noqa: F401
    S = int(sys.argv[2]) if len(sys.argv) > 2 else 640
    out = sys.argv[3] if len(sys.argv) > 3 else str(AQUI / "out" / ("eleg_%s_%d.npz" % (name, S)))
    M = _EM.bake(_EM.build(name, S))
    _EM.save(M, out)
    print("guardado", out)
