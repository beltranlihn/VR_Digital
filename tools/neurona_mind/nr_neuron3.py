"""nr_neuron3.py - neurona v3 "liquida" (2026-11-23, tras "la forma es siempre igual, solo cambia de tamano; la
referencia es mucho mas liquida, en constante transformacion; revisa como se mueve el metaball").

Lo que hace al metaball de Breath tan vivo, y aca se copia:
  - cada gota se mueve una distancia DEL ORDEN DE SU TAMANO (CurlAmount ~ Spread) con periodos de ~15 s (CurlSpeed 0,42);
  - atraccion/apertura lenta de todas las gotas (sin(T*0,18));
  - las gotas se funden y se separan: la forma nunca se repite.
La v2 era un esqueleto rigido con un temblor chico; la v3 es un metaball con forma de neurona:
  - CUERPO = 5 gotas que orbitan como las de Breath (cada una con su icoesfera: pueden separarse);
  - BRAZOS = cadenas de gotas que siguen una curva cuya direccion MIGRA alrededor del cuerpo; las gotas de la cadena se
    mueven con el curl noise (mas cuanto mas lejos del cuerpo: las puntas latiguean);
  - entre gota y gota, un TEJIDO (segmento ahusado) que conserva volumen: si las gotas se alejan, se afina como goma
    estirada y, pasado un umbral, SE CORTA (desprendimiento); si se acercan, se vuelve a unir;
  - cada brazo se estira y se recoge a su ritmo propio (ruido lento), ademas de la actividad: la silueta cambia siempre.
La actividad (0..1, suavizada) escala cuanto se abre todo; el movimiento no para nunca.
"""
import math
import numpy as np

NPAR3 = dict(
    Seed=5, NBody=5, NArms=7, Beads=4,
    Tempo=1.7,                                                    # velocidad de TODO el movimiento de la forma (no de la actividad)
    Core=0.60, CoreHi=0.08,
    BodySpread=0.40, BodyCurl=0.36, BodyR=0.60, BodyK=0.48,      # cuerpo tipo Breath (x nucleo)
    BodySpeed=0.42, Attract=0.35, AttractSpeed=0.18,
    Len=0.7, LenHi=2.5, LenBreath=0.40, LenSpeed=0.21,            # largo fuera del cuerpo + su respiracion propia
    Drift=0.70, DriftSpeed=0.06,                                  # migracion de los brazos alrededor del cuerpo (rad)
    Base=0.17, BaseHi=0.38, Neck=0.055, NeckHi=0.03, Taper=1.6,
    Bead=0.0,                                                    # las gotas de la cadena, un poco mas gordas que el tejido
    Bulb=0.17, BulbHi=0.30, BulbBreath=0.20,
    TipFlare=0.80, TipK=0.55,                                     # puntas: cuello que se abre en gota + gotitas satelite (x radio de la punta)
    KArm=0.20, KArmHi=0.45, KBead=0.22, KBulb=0.12,
    Warp=0.28, WarpHi=0.40, WarpFreq=0.55, WarpSpeed=2.2,          # curl noise 3D (x nucleo); velocidad ~ la de Breath
    Stretch=1.5, Snap=2.3,                                        # el tejido se afina desde Stretch x su largo y se corta en Snap
)


def _perp(d, v):
    v = v - d * np.dot(v, d)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else np.zeros(3)


def _sm(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def neuron3(act, T, par=NPAR3, body_level=4, tube_mk=(16, 40), bulb_levels=(3, 4)):
    rng = np.random.default_rng(par['Seed'])
    a = min(max(act, 0.0), 1.0)
    T = T * par['Tempo']
    nb, na, nk = par['NBody'], par['NArms'], par['Beads']
    Rc = par['Core'] + par['CoreHi'] * a
    ph = rng.uniform(0, 2 * math.pi, (64, 6))
    gains = np.array([1.5, 0.65, 1.15, 0.5, 1.3, 0.8, 0.95])[:na]
    az0 = np.linspace(0, 2 * math.pi, na, endpoint=False) + rng.uniform(-0.3, 0.3, na)
    el0 = rng.uniform(-0.5, 0.5, na)
    namp = Rc * (par['Warp'] + par['WarpHi'] * a)
    nkf = par['WarpFreq'] / Rc
    tn = T * par['WarpSpeed']

    def warp(p, amt=1.0):
        out = np.zeros(3)
        for o, (kk, am, sp) in enumerate(((nkf, 1.0, 1.0),)):     # UNA capa, grande y lenta: liso (la 2.a capa tiritaba)
            x, y, z = p * kk
            t = tn * sp
            c = (1.3 * math.cos(1.3 * y + t * 0.171 + 2.1 * o) - math.cos(z + t * 0.137 + 0.7),
                 1.3 * math.cos(1.3 * z + t * 0.193 + 1.3) - math.cos(x + t * 0.151 + 4.1 * o),
                 1.3 * math.cos(1.3 * x + t * 0.127 + 3.3) - math.cos(y + t * 0.163 + 5.2 + o))
            out += am * np.array(c)
        return out * namp * amt / 1.8

    prims = []; groups = []; pieces = []
    # ---- cuerpo: gotas que orbitan como las de Breath
    cs = par['BodySpeed']
    att = par['Attract'] * (0.5 + 0.5 * math.sin(T * par['AttractSpeed'])) * (1 - 0.5 * a)
    bdirs = rng.normal(size=(nb, 3)); bdirs[:, 0] *= 0.6
    bdirs /= np.linalg.norm(bdirs, axis=1, keepdims=True)
    body_c = []
    for j in range(nb):
        c = np.array([math.sin(T * cs + j * 1.7), math.cos(T * cs * 0.83 + j * 2.3), math.sin(T * cs * 1.31 + j * 0.9)])
        c[0] *= 0.6
        P = bdirs[j] * Rc * par['BodySpread'] * (1 + 0.5 * a) * (1 - att) + c * Rc * par['BodyCurl'] * (0.7 + 0.5 * a)
        R = Rc * par['BodyR'] * (1 + 0.25 * math.sin(T * 0.3 + ph[j, 0])) * (0.9 + 0.2 * a)
        prims.append([0, *P, 0, 0, 0, R, 0, par['BodyK'] + 0.15 * a]); groups.append(j)
        pieces.append(dict(kind='ico', group=j, center=P, radius=R * 1.6, level=body_level, body=True))
        body_c.append(P)
    body_c = np.array(body_c); bc0 = body_c.mean(0)

    # ---- brazos: cadenas de gotas con tejido que se estira y se corta
    gid = nb
    for i in range(na):
        g = 1.0 + (gains[i] - 1.0) * (0.4 + 0.6 * a)
        az = az0[i] + par['Drift'] * (math.sin(T * par['DriftSpeed'] + ph[i, 0]) + 0.5 * math.sin(T * par['DriftSpeed'] * 2.3 + ph[i, 1]))
        el = el0[i] + 0.45 * math.sin(T * par['DriftSpeed'] * 1.7 + ph[i, 2])
        d = np.array([math.sin(el) * 0.5, math.cos(el) * math.cos(az), math.cos(el) * math.sin(az)])   # poco hacia/desde la camara: de frente se apilan
        d /= np.linalg.norm(d)
        breathe = 1 + par['LenBreath'] * math.sin(T * par['LenSpeed'] * (0.8 + 0.4 * i / na) + ph[i, 3])
        L = Rc * (par['Len'] + par['LenHi'] * a * g) * breathe
        # la raiz sale de la gota del cuerpo mas cercana a esa direccion: el brazo "pertenece" a una gota que se mueve
        wgt = np.exp((body_c - bc0) @ d / (0.25 * Rc)); wgt /= wgt.sum()   # mezcla suave: elegir UNA gota hacia saltos
        root = (wgt @ body_c) * 0.6 + bc0 * 0.4
        b1 = _perp(d, np.array([math.sin(ph[i, 4]), math.cos(ph[i, 5]), 0.6]))
        bend = L * (0.15 + 0.25 * a) * math.sin(T * 0.23 + ph[i, 4])
        # una CURVA suave por brazo: 4 puntos de control (el curl los mueve, mas hacia la punta) y 7 muestras
        Ltot = Rc * 0.45 + L
        cps = []
        for u in (0.0, 1 / 3, 2 / 3, 1.0):
            p = root + d * (Rc * 0.45 + L * u) + b1 * bend * math.sin(math.pi * u)
            cps.append(p + warp(p, 0.25 + 1.1 * u))
        us = np.linspace(0, 1, nk + 5)                   # 8 tramos: la curva no se quiebra
        pts = [((1 - u) ** 3) * cps[0] + 3 * ((1 - u) ** 2) * u * cps[1] + 3 * (1 - u) * u * u * cps[2] + (u ** 3) * cps[3] for u in us]
        arc = sum(np.linalg.norm(pts[k + 1] - pts[k]) for k in range(len(pts) - 1))
        thin = min(1.0, par['Stretch'] * Ltot / max(arc, 1e-6)) ** 1.0      # todo el brazo se afina parejo si se estira
        rB = Rc * (par['Base'] + par['BaseHi'] * a) * (0.6 + 0.4 * g)
        rN = Rc * (par['Neck'] + par['NeckHi'] * a) * (0.75 + 0.3 * g) * thin
        rad = [rN + (rB - rN) * (1 - u) ** par['Taper'] for u in us]
        ga = gid; gid += 1
        for s_ in range(len(pts) - 1):
            k_ = (par['KArm'] + par['KArmHi'] * a) if s_ == 0 else 0.12 * min(rad[s_], rad[s_ + 1])   # juntas: suavidad ~ al grosor, sin anillos
            prims.append([1, *pts[s_], *pts[s_ + 1], rad[s_], rad[s_ + 1], k_]); groups.append(ga)
        pieces.append(dict(kind='tube', group=ga, spine=pts, radius=rB * 1.3, M=tube_mk[0], K=tube_mk[1], ref=b1))
        # el BULBO deriva por su cuenta: el cuello (punta -> bulbo) se estira, se afina, se corta y se vuelve a unir
        Rb = Rc * (par['Bulb'] + par['BulbHi'] * a * g ** 1.2) * (1 + par['BulbBreath'] * math.sin(T * 0.37 + ph[i, 5]))
        tdir = pts[-1] - pts[-2]; tdir /= (np.linalg.norm(tdir) + 1e-9)
        wob = np.array([math.sin(T * 0.31 + ph[i, 0]), math.sin(T * 0.27 + ph[i, 2]), math.sin(T * 0.35 + ph[i, 4])])
        gap = Rb * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(T * 0.19 + ph[i, 3])))   # el cuello se estira y se recoge
        bcen = pts[-1] + tdir * gap + wob * Rb * 0.35
        nl = np.linalg.norm(bcen - pts[-1]) / max(Rb, 1e-6)
        rneck = rad[-1] * max(min(1.0, 1.0 / max(nl, 1e-6)) ** 0.5, 0.55)   # estirado = mas fino, pero no se corta
        gb = gid; gid += 1
        prims.append([1, *pts[-1], *bcen, rneck, rneck * 1.3, par['KBulb'] * Rc]); groups.append(gb)
        prims.append([0, *bcen, 0, 0, 0, Rb, 0, par['TipFlare'] * Rb]); groups.append(gb)   # el cuello se abre en gota
        # la punta es un METABALL: 2 gotitas satelite que giran con el curl alrededor de la gota principal y se funden con
        # ella (siempre unidas: las dibuja la icoesfera de la punta). La silueta de la punta nunca es una esfera.
        for q in range(2):
            w = np.array([math.sin(T * 0.55 + ph[i, q] + 1.3 * q), math.cos(T * 0.47 + ph[i, q + 2]),
                          math.sin(T * 0.61 + ph[i, q + 4] - 0.7 * q)])
            dq = w / (np.linalg.norm(w) + 1e-9) + tdir * 0.6
            dq /= np.linalg.norm(dq)
            off = Rb * (0.52 + 0.20 * math.sin(T * 0.43 + ph[i, q + 1]))
            rq = Rb * (0.58 - 0.14 * q) * (1 + 0.15 * math.sin(T * 0.71 + ph[i, q + 3]))
            prims.append([0, *(bcen + dq * off), 0, 0, 0, rq, 0, par['TipK'] * Rb]); groups.append(gb)
        pieces.append(dict(kind='ico', group=gb, center=bcen, radius=Rb + gap, level=bulb_levels[1] if gains[i] > 1.0 else bulb_levels[0]))
    from nr_field import group_cols
    G = np.array(groups, np.int64)
    return group_cols(np.array(prims, float), G), G, pieces, Rc
