"""nr_neuron2.py - neurona v2 "organica" (2026-11-23, tras "se ve muy geometrico; quiero lo de la refe").

Lo que hace que la referencia se vea organica y la v1 no:
  - brazos = PSEUDOPODOS curvos (curva cubica, 4 tramos ahusados) que bajan de una base carnosa a un cuello fino;
  - el cuerpo es una masa APLASTADA de lobulos (uno hacia cada brazo) que se funde con las bases: estrella de mar;
  - mucha variedad: 7 brazos de largo y grosor muy distintos, ramitas con bulbito, bultitos en el cuerpo;
  - el cuello se ABRE hacia el bulbo (suavidad grande bulbo-cuello), el bulbo no es una esfera pegada a un palo;
  - el color sigue al grosor (nr_mesh.shade): grueso = violeta profundo, fino = lila-rosado.
Mismo campo, misma malla deformada en el VS, mismas reglas de propiedad que la v1.
"""
import math
import numpy as np

NPAR2 = dict(
    NArms=7, Seed=11,
    Core=0.55, CoreHi=0.08,              # radio del nucleo (el cuerpo lo hacen sobre todo los lobulos)
    LobeOff=0.18, LobeOffHi=0.22,        # lobulos hacia cada brazo (x radio del nucleo): aplastan el cuerpo en el plano
    LobeR=0.50, Flat=0.75,               # radio del lobulo; Flat: cuanto se aplasta el cuerpo en profundidad
    Len=0.95, LenHi=2.4,                 # largo del brazo fuera del cuerpo (x nucleo): Len + LenHi * act * ganancia
    Base=0.17, BaseHi=0.62,              # radio de la base del brazo (x nucleo)
    Neck=0.060, NeckHi=0.030,            # radio del cuello
    Taper=1.7,                           # que tan rapido se afina (exponente)
    Bulb=0.20, BulbHi=0.30,              # radio del bulbo (x nucleo)
    KBase=0.14, KBaseHi=0.55,            # membrana brazo-cuerpo
    KBulb=0.10, KBulbHi=0.10,            # el cuello se abre hacia el bulbo
    Curl=0.10, CurlHi=0.30,              # curvatura en S de los brazos (fraccion del largo)
    CurlSpeed=0.22, Sway=0.18,
    Noise=0.14, NoiseHi=0.30, NoiseFreq=0.75, NoiseSpeed=1.0,   # curl noise 3D sobre el esqueleto (x nucleo)
    Twigs=2, Nubs=4,
)


def _perp(d, v):
    v = v - d * np.dot(v, d)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else np.zeros(3)


def neuron2(act, T, par=NPAR2, soma_level=4, tube_mk=(16, 40), bulb_levels=(3, 4), twig_mk=(10, 12)):
    rng = np.random.default_rng(par['Seed'])
    a = min(max(act, 0.0), 1.0)
    na = par['NArms']
    gains = np.array([1.55, 0.60, 1.05, 0.45, 1.30, 0.70, 0.85])[:na]   # los largos repartidos, como en la referencia
    az = np.linspace(0, 2 * math.pi, na, endpoint=False) + rng.uniform(-0.35, 0.35, na) + rng.uniform(0, 6.3)
    el = rng.uniform(-0.55, 0.55, na)
    ph = rng.uniform(0, 2 * math.pi, (na + 8, 6))
    cs = par['CurlSpeed']
    Rc = par['Core'] + par['CoreHi'] * a
    namp = Rc * (par['Noise'] + par['NoiseHi'] * a)
    nk = par['NoiseFreq'] / Rc
    tn = T * par['NoiseSpeed']

    def warp(p):
        # curl de un potencial de senos con frecuencias y velocidades inconmensurables: suave, sin divergencia, en las
        # 3 direcciones, y nunca se repite a la vista. Los puntos lejos del centro se mueven mas (los brazos ondulan).
        out = np.zeros(3)
        for o, (kk, am, sp) in enumerate(((nk, 1.0, 1.0), (nk * 2.13, 0.45, 1.7))):
            x, y, z = p * kk
            t = tn * sp
            c = (1.3 * math.cos(1.3 * y + t * 0.171 + 2.1 * o) - math.cos(z + t * 0.137 + 0.7),
                 1.3 * math.cos(1.3 * z + t * 0.193 + 1.3) - math.cos(x + t * 0.151 + 4.1 * o),
                 1.3 * math.cos(1.3 * x + t * 0.127 + 3.3) - math.cos(y + t * 0.163 + 5.2 + o))
            out += am * np.array(c)
        far = 0.35 + 0.65 * min(np.linalg.norm(p) / (2.0 * Rc), 1.6)
        return out * namp * far / 2.6

    prims = []; groups = []; pieces = []
    prims.append([0, 0, 0, 0, 0, 0, 0, Rc, Rc, 0.35]); groups.append(0)
    dirs = []
    for i in range(na):
        sw = par['Sway'] * (0.4 + 0.6 * a)
        azi = az[i] + sw * math.sin(T * cs * 0.7 + ph[i, 0])
        eli = el[i] * (1 - 0.3 * a) + sw * 0.8 * math.sin(T * cs * 0.55 + ph[i, 1])
        d = np.array([math.sin(eli), math.cos(eli) * math.cos(azi), math.cos(eli) * math.sin(azi)])
        dirs.append(d)
        off = d * Rc * (par['LobeOff'] + par['LobeOffHi'] * a)
        off[0] *= par['Flat']
        off = off + warp(off) * 0.6
        prims.append([0, *off, 0, 0, 0, Rc * par['LobeR'] * (0.85 + 0.2 * gains[i] ** 0.5), 0, 0.35]); groups.append(0)

    gid = 1
    arm_tips = []
    for i in range(na):
        d = dirs[i]; g = 1.0 + (gains[i] - 1.0) * (0.45 + 0.55 * a)
        L = Rc * (par['Len'] + par['LenHi'] * a * g)
        p0 = d * Rc * 0.5
        # curva cubica con dos dobleces que respiran (curl): S suaves, nunca rectas
        b1 = _perp(d, np.array([math.sin(T * cs + ph[i, 2]), math.cos(T * cs * 0.8 + ph[i, 3]), math.sin(T * cs * 1.2 + ph[i, 4])]))
        b2 = _perp(d, np.array([math.cos(T * cs * 0.9 + ph[i, 5]), math.sin(T * cs * 1.1 + ph[i, 2]), math.cos(T * cs * 0.7 + ph[i, 0])]))
        cu = L * (par['Curl'] + par['CurlHi'] * a)
        c1 = p0 + d * L * 0.33 + b1 * cu
        c2 = p0 + d * L * 0.66 - b1 * cu * 0.6 + b2 * cu * 0.8
        c3 = p0 + d * L + b2 * cu * 0.5
        us = np.array([0.0, 0.22, 0.47, 0.74, 1.0])
        pts = [((1 - u) ** 3) * p0 + 3 * ((1 - u) ** 2) * u * c1 + 3 * (1 - u) * u * u * c2 + (u ** 3) * c3 for u in us]
        pts = [p + warp(p) for p in pts]                    # el curl noise dobla el brazo en 3D
        rB = Rc * (par['Base'] + par['BaseHi'] * a) * (0.55 + 0.45 * g)
        rN = Rc * (par['Neck'] + par['NeckHi'] * a) * (0.75 + 0.3 * g)
        rad = [rN + (rB - rN) * (1 - u) ** par['Taper'] for u in us]
        kB = par['KBase'] + par['KBaseHi'] * a
        ga = gid; gid += 1
        for s in range(4):
            prims.append([1, *pts[s], *pts[s + 1], rad[s], rad[s + 1], kB if s == 0 else 0.12 * Rc]); groups.append(ga)   # juntas internas suaves: sin quiebres
        pieces.append(dict(kind='tube', group=ga, spine=pts, radius=rB, M=tube_mk[0], K=tube_mk[1]))
        Rb = Rc * (par['Bulb'] + par['BulbHi'] * a * g ** 1.3) * (1 + 0.05 * math.sin(T * 0.9 + ph[i, 1]))
        tdir = pts[4] - pts[3]; tdir /= np.linalg.norm(tdir)
        bc = pts[4] + tdir * Rb * 0.35                              # el bulbo un poco mas alla del cuello
        gb = gid; gid += 1
        prims.append([0, *bc, 0, 0, 0, Rb, 0, par['KBulb'] + par['KBulbHi'] * a]); groups.append(gb)
        pieces.append(dict(kind='ico', group=gb, center=bc, radius=Rb, level=bulb_levels[1] if gains[i] > 1.0 else bulb_levels[0]))
        arm_tips.append((pts, rad, g, ga))

    # ramitas: salen de los 2 brazos mas largos, desde la mitad, cuando la actividad sube
    order = np.argsort(-gains)
    for t in range(par['Twigs']):
        pts, rad, g, ga = arm_tips[order[t]]
        on = min(max((a - 0.25) / 0.5, 0.0), 1.0)
        base = pts[2]
        dd = _perp(pts[3] - pts[1], np.array([math.sin(ph[na + t, 0]), math.cos(ph[na + t, 1]), math.sin(ph[na + t, 2])]))
        dd = dd + 0.25 * (pts[3] - pts[1]) / np.linalg.norm(pts[3] - pts[1])
        dd /= np.linalg.norm(dd)
        Lt = max(Rc * (0.15 + 0.85 * on * g), 1e-3)
        tip = base + dd * Lt + _perp(dd, np.array([0, 1.0, 0])) * Lt * 0.2 * math.sin(T * cs + ph[na + t, 3])
        rt = Rc * 0.032 * (0.3 + 0.7 * on)
        Rb = Rc * (0.05 + 0.08 * on)
        gn = gid; gid += 1
        mid = 0.5 * (base + tip) + _perp(dd, np.array([0, 0, 1.0])) * Lt * 0.12
        prims.append([1, *base, *mid, rt * 1.6, rt * 1.1, 0.05]); groups.append(gn)
        prims.append([1, *mid, *tip, rt * 1.1, rt, 0.03]); groups.append(gn)
        pieces.append(dict(kind='tube', group=gn, spine=[base, mid, tip], radius=rt * 1.6 + Rb, M=twig_mk[0], K=twig_mk[1]))
        gb = gid; gid += 1
        prims.append([0, *(tip + dd * Rb * 0.3), 0, 0, 0, Rb, 0, 0.05]); groups.append(gb)
        pieces.append(dict(kind='ico', group=gb, center=tip + dd * Rb * 0.3, radius=Rb, level=2))

    # bultitos en el cuerpo (en la referencia, sobre todo a baja actividad)
    for t in range(par['Nubs']):
        v = rng.normal(size=3); v[0] *= 0.6; v /= np.linalg.norm(v)
        r = Rc * (0.10 + 0.04 * math.sin(T * 0.5 + t)) * (1.0 - 0.4 * a)
        c = v * Rc * (0.80 + 0.35 * a)
        c = c + warp(c) * 0.5
        gb = gid; gid += 1
        prims.append([0, *c, 0, 0, 0, r, 0, 0.06]); groups.append(gb)
        pieces.append(dict(kind='ico', group=gb, center=c, radius=r, level=2))

    reach = Rc * (1 + par['LobeOff'] + par['LobeOffHi'] + par['LobeR'])
    pieces.insert(0, dict(kind='ico', group=0, center=np.zeros(3), radius=reach, level=soma_level))
    return np.array(prims, float), np.array(groups, np.int64), pieces, Rc
