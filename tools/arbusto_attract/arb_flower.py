"""arb_flower.py - bush v7: a FLOWER opened by a flow (after Beltran: "think of it as a flower" + the 3D model sheet).

Structure (flower): N wide thin petals born around a core in phyllotaxis (golden angle) over the WHOLE sphere, so the
ball reads full from every side (top and bottom views of the reference). Each petal is a cap of a sphere around the
core, at its own radius (inner petals small and tight, outer petals large) -> the bud is a set of disjoint nested
sheets.
Motion (flow): the bud is carried by one smooth velocity field, so nothing can ever cross:
  - bloom: a gentle radial expansion from the core (the flower opens);
  - twist: rotation about the vertical that grows with the radius (the swirl of the top view);
  - ruffle: curl of a sum of sines at the PETAL scale (2-3 waves per rim), whose strength grows with the distance to
    the core -> the rim grows more than the base and must ruffle (U folds appear while it opens).
GROWTH = flow time (fast start, long settle); outer petals lag a little (follow-through). LIFE = slow drift of the
ruffle field. Units: metres, Z up.
"""
import math
import numpy as np

GOLD = math.pi * (3.0 - math.sqrt(5.0))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _grid(NR, NT):
    rho = np.linspace(0, 1, NR); th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    TH, RH = np.meshgrid(th, rho)
    q = []
    for i in range(NR - 1):
        for j in range(NT):
            a = i * NT + j; b = i * NT + (j + 1) % NT; c = a + NT; e = b + NT
            q += [(a, b, e), (a, e, c)]
    return TH.ravel(), RH.ravel(), np.array(q, np.int64)


def build_flower(seed=0, n=36, r0=0.07, r1=0.24, NR=12, NT=40, centre=(0, 0, 0.38)):
    """closed bud: petal i at radius r0..r1 (inner -> outer), cap angle small inside, wide outside, centred on a
    phyllotaxis direction over the whole sphere (slightly biased upward: the flower sits on the soil)."""
    rng = np.random.default_rng(seed)
    TH, RH, q = _grid(NR, NT); nv = TH.size
    P = []; T_ = []; LF = []; RR = []
    centre = np.array(centre, float)
    for i in range(n):
        t = i / (n - 1)
        zz = 1.0 - 2.0 * ((i + 0.5) / n) ** 0.85              # spiral over the sphere, denser on top
        rr_ = math.sqrt(max(0.0, 1 - zz * zz)); ph = i * GOLD + rng.uniform(-0.15, 0.15)
        c = np.array([rr_ * math.cos(ph), rr_ * math.sin(ph), zz])
        a = np.array([1.0, 0, 0]) if abs(c[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(c, a); u /= np.linalg.norm(u); v = np.cross(c, u)
        cap = math.radians(38 + 42 * t + rng.uniform(-6, 6))     # petal width grows outward
        # petal outline: an oval (longer along a random direction), slightly wavy
        ang0 = rng.uniform(0, 6.283); el = rng.uniform(0.15, 0.35)
        capr = cap * (1.0 + el * np.cos(2 * (TH - ang0))) * (1.0 + 0.06 * np.sin(3 * TH + rng.uniform(0, 6.283)))
        al = RH * capr
        d = np.cos(al)[:, None] * c + np.sin(al)[:, None] * (np.cos(TH)[:, None] * u + np.sin(TH)[:, None] * v)
        r = r0 + (r1 - r0) * t
        P.append(centre + d * r); T_.append(q + i * nv); LF.append(np.full(nv, t)); RR.append(RH)
    return np.concatenate(P), np.concatenate(T_), np.concatenate(LF), np.concatenate(RR)


def make_ruffle(seed=0, n=10, kmin=9.0, kmax=15.0):
    rng = np.random.default_rng(seed + 77)
    K = []; U = []; PH = []; A = []
    for j in range(n):
        k = rng.normal(size=3); k /= np.linalg.norm(k); k *= rng.uniform(kmin, kmax)
        u = rng.normal(size=3); u -= u.dot(k) / k.dot(k) * k; u /= np.linalg.norm(u)
        K.append(k); U.append(u); PH.append(rng.uniform(0, 6.283)); A.append(rng.uniform(0.6, 1.0) / np.linalg.norm(k))
    K = np.array(K); U = np.array(U)
    return dict(K=K, KxU=np.cross(K, U), PH=np.array(PH), A=np.array(A),
                drift=rng.uniform(0.04, 0.08, n) * rng.choice([-1, 1], n), twist=rng.uniform(0.8, 1.3) * rng.choice([-1, 1]))


def velocity(p, F, T, centre, bloom=0.45, ruffle=0.55, twist=1.0, r_core=0.07, Rc=0.75):
    q = p - centre
    rad = np.linalg.norm(q, axis=1) + 1e-6
    env = np.exp(-(rad / Rc) ** 2)
    grow = smooth(r_core, 0.45, rad)                               # rim grows more than the base
    # bloom: radial opening, a little upward
    v = (q / rad[:, None]) * (bloom * env * smooth(0.5 * r_core, 1.5 * r_core, rad))[:, None]
    v[:, 2] += 0.08 * env
    # swirl about the vertical axis through the centre, growing with radius
    v += np.stack([-q[:, 1], q[:, 0], np.zeros(len(p))], 1) * (F['twist'] * twist * 0.9 * grow * env)[:, None]
    # ruffle: petal-scale curl, strength grows with radius
    ph = p @ F['K'].T + F['PH'] + F['drift'] * T
    vr = (np.cos(ph) * F['A']) @ F['KxU']
    v += vr * (ruffle * grow * env)[:, None]
    # soft soil
    v[:, 2] += 0.8 * smooth(0.06, -0.02, p[:, 2])
    return v


def flow(P0, F, G, T, lf, centre=(0, 0, 0.38), lag=0.25, Ttot=1.0, steps=18, **kw):
    centre = np.asarray(centre, float)
    g = np.clip(np.clip(G, 0, 1) * (1 + lag) - lf * lag, 0, 1)
    t_end = Ttot * (1.0 - (1.0 - g) ** 2.4)
    h = (t_end / steps)[:, None]
    p = P0.copy()
    for _ in range(steps):
        k1 = velocity(p, F, T, centre, **kw)
        k2 = velocity(p + 0.5 * h * k1, F, T, centre, **kw)
        p = p + h * k2
    return p
