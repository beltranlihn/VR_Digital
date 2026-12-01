"""arb_flow.py - bush v6: a SIMPLE mesh (a small stack of flat discs) carried by a smooth FLOW (flow-map deformation).

Research (2026-11-23): deforming a surface by integrating its points along a smooth velocity field ("advection",
"flow map", vector-field-based shape deformation, MeshODE) can never make it cross itself: the flow of a smooth field
is one-to-one. So a cheap mesh can fold, curl and overhang like cloth in water, and the sheets of a stack stay nested.
  - velocity = curl of a sum of a few sine potentials (divergence-free, analytic, cheap) + a gentle outward push
    that lifts the rims (the rim travels farther than the core -> ruffles appear);
  - GROWTH = how long the stack has flowed (0 = a small flat bud, 1 = fully unfurled). Not a scale: the shape
    unrolls, folds and swirls along the way;
  - LIFE = the field itself drifts very slowly, so the folds keep breathing.
In the engine the flow is either integrated in the vertex shader (a few RK steps of an analytic field) or baked as a
vertex animation texture. Units: metres, Z up.
"""
import math
import numpy as np


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def make_field(seed=0, n=9, kmin=3.5, kmax=6.0):
    rng = np.random.default_rng(seed)
    K = []; U = []; PH = []; A = []
    for j in range(n):
        k = rng.normal(size=3); k /= np.linalg.norm(k); k *= rng.uniform(kmin, kmax)
        u = rng.normal(size=3); u -= u.dot(k) / k.dot(k) * k; u /= np.linalg.norm(u)
        K.append(k); U.append(u); PH.append(rng.uniform(0, 6.283)); A.append(rng.uniform(0.6, 1.0) / np.linalg.norm(k))
    K = np.array(K); U = np.array(U); KxU = np.cross(K, U)
    return dict(K=K, KxU=KxU, PH=np.array(PH), A=np.array(A), drift=rng.uniform(0.010, 0.025, n) * rng.choice([-1, 1], n))


def velocity(p, F, T, lift=0.30, swirl=0.6, amp=0.32, Rc=0.55):
    """divergence-free curl field + a rim lift that grows with the distance from the axis."""
    ph = p @ F['K'].T + F['PH'] + F['drift'] * T                     # (n, j)
    v = (np.cos(ph) * F['A']) @ F['KxU']                              # curl of sum a sin(k.p) u = sum a cos() (k x u)
    r = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2) + 1e-6
    w = smooth(0.03, 0.30, r)                                         # the core stays, the rim travels
    out = np.stack([p[:, 0] / r, p[:, 1] / r, np.zeros(len(p))], 1)
    tang = np.stack([-p[:, 1] / r, p[:, 0] / r, np.zeros(len(p))], 1)
    rad = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2 + (0.8 * (p[:, 2] - 0.25)) ** 2)
    env = np.exp(-(rad / Rc) ** 2)                                   # the flow lives inside the bush
    v = v * (amp * w * env)[:, None]
    v = v + (lift * out * 0.6 + np.array([0, 0, lift]) * 0.5) * w[:, None] * np.exp(-r / 0.9)[:, None]
    v = v + swirl * 0.35 * tang * (w * env)[:, None]
    return v


def build_stack(K=14, NR=20, NT=112, R0=0.30, d=0.016):
    rho = np.linspace(0, 1, NR); th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    TH, RH = np.meshgrid(th, rho); TH = TH.ravel(); RH = RH.ravel(); nv = TH.size
    q = []
    for i in range(NR - 1):
        for j in range(NT):
            a = i * NT + j; b = i * NT + (j + 1) % NT; c = a + NT; e = b + NT
            q += [(a, b, e), (a, e, c)]
    q = np.array(q, np.int64)
    P = []; tris = []; lf = []; rr = []
    for k in range(K):
        Rk = R0 * (1.0 - 0.25 * k / (K - 1))
        x = RH * Rk * np.cos(TH); y = RH * Rk * np.sin(TH); z = np.full(nv, k * d)
        P.append(np.stack([x, y, z], 1)); tris.append(q + k * nv); lf.append(np.full(nv, k / (K - 1))); rr.append(RH)
    return np.concatenate(P), np.concatenate(tris), np.concatenate(lf), np.concatenate(rr)


def build_bud(seed=0, n=12, R=0.30, NR=18, NT=80, zc=0.30, spread=0.40):
    """a CLOSED BUD: nested smooth spherical caps around a centre (distinct radii -> disjoint).
    Inner caps are big (they wrap the core), outer caps smaller and spread around -> once the flow opens the bud,
    their rims become the stepped edges. Returns points, tris, lf (0 inner..1 outer), rr (0 cap centre..1 rim)."""
    rng = np.random.default_rng(seed)
    rho = np.linspace(0, 1, NR); th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    TH, RH = np.meshgrid(th, rho); TH = TH.ravel(); RH = RH.ravel(); nv = TH.size
    q = []
    for i in range(NR - 1):
        for j in range(NT):
            a = i * NT + j; b = i * NT + (j + 1) % NT; c = a + NT; e = b + NT
            q += [(a, b, e), (a, e, c)]
    q = np.array(q, np.int64)
    P = []; tris = []; lf = []; rr = []
    az0 = rng.uniform(0, 6.283)
    for i in range(n):
        t = i / (n - 1)
        el = math.radians(85 - 80 * t ** 0.75 + rng.uniform(-10, 10))
        az = az0 + i * 2.39996
        c = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        a = np.array([1.0, 0, 0]) if abs(c[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(c, a); u /= np.linalg.norm(u); v = np.cross(c, u)
        cap = math.radians(105 - 60 * t ** 0.8 + rng.uniform(-8, 8))
        capr = cap * (1.0 + 0.10 * np.sin(rng.integers(3, 6) * TH + rng.uniform(0, 6.283)))
        al = RH * capr
        d = np.cos(al)[:, None] * c + np.sin(al)[:, None] * (np.cos(TH)[:, None] * u + np.sin(TH)[:, None] * v)
        r = R * (1.0 - spread + spread * t)
        p = d * r + np.array([0, 0, zc])
        P.append(p); tris.append(q + i * nv); lf.append(np.full(nv, t)); rr.append(RH)
    return np.concatenate(P), np.concatenate(tris), np.concatenate(lf), np.concatenate(rr)


def velocity_bud(p, F, T, amp=0.34, bloom=0.30, Rc=0.70, zc=0.30):
    """curl field + a smooth radial 'bloom' from the bud centre (a source: the bud opens), both confined."""
    c = np.array([0, 0, zc])
    q = p - c
    rad = np.linalg.norm(q, axis=1) + 1e-6
    env = np.exp(-(np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2 + (0.8 * (p[:, 2] - 0.3)) ** 2) / Rc) ** 2)
    ph = p @ F['K'].T + F['PH'] + F['drift'] * T
    v = (np.cos(ph) * F['A']) @ F['KxU']
    v = v * (amp * env)[:, None]
    # opening: outward from the centre, stronger near the bud, fading with distance; a little upward
    open_ = bloom * np.exp(-rad / 0.35) * smooth(0.02, 0.10, rad)
    v = v + (q / rad[:, None]) * open_[:, None] + np.array([0, 0, 0.12]) * open_[:, None]
    # keep things off the ground: a soft floor push
    v[:, 2] += 0.6 * np.exp(-np.maximum(p[:, 2], 0) / 0.04) * smooth(-0.05, 0.02, -p[:, 2] + 0.02)
    return v


def flow_bud(P0, F, G, T, lf=None, lag=0.22, Ttot=1.5, steps=16):
    g = np.clip(G, 0, 1)
    if lf is not None:
        g = np.clip(g * (1 + lag) - lf * lag, 0, 1)
    t_end = Ttot * (1.0 - (1.0 - g) ** 2.2)
    h = t_end / steps
    if np.ndim(h):
        h = h[:, None]
    p = P0.copy()
    for _ in range(steps):
        k1 = velocity_bud(p, F, T)
        k2 = velocity_bud(p + 0.5 * h * k1, F, T)
        p = p + h * k2
    return p


def cluster_layout(seed=0, n=5):
    """bud centres and radii of a cluster: a big one in the middle, smaller ones around, never overlapping."""
    rng = np.random.default_rng(seed + 1000)
    C = [(np.array([0.0, 0.0, 0.26]), 0.24)]
    tries = 0
    while len(C) < n and tries < 500:
        tries += 1
        r = rng.uniform(0.12, 0.19)
        az = rng.uniform(0, 6.283); dist = rng.uniform(0.30, 0.50)
        c = np.array([math.cos(az) * dist, math.sin(az) * dist, r * rng.uniform(0.7, 1.1)])
        if all(np.linalg.norm(c - c2) > (r + r2) * 1.12 for c2, r2 in C):
            C.append((c, r))
    return C


def build_cluster(seed=0, n=5, caps=8, NR=16, NT=64):
    """several closed buds (nested caps each), disjoint -> the shared flow keeps them disjoint while they bloom."""
    P = []; T_ = []; LF = []; RR = []; BID = []; base = 0
    for bi, (c, R) in enumerate(cluster_layout(seed, n)):
        p, t, lf, rr = build_bud(seed * 31 + bi, n=caps, R=R, NR=NR, NT=NT, zc=0.0, spread=0.48)
        P.append(p + c); T_.append(t + base); LF.append(lf); RR.append(rr); BID.append(np.full(len(p), bi)); base += len(p)
    return np.concatenate(P), np.concatenate(T_), np.concatenate(LF), np.concatenate(RR), np.concatenate(BID)


def velocity_cluster(p, F, T, C, amp=0.26, bloom=0.30, Rc=0.85):
    env = np.exp(-(np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2 + (0.8 * (p[:, 2] - 0.3)) ** 2) / Rc) ** 2)
    ph = p @ F['K'].T + F['PH'] + F['drift'] * T
    v = (np.cos(ph) * F['A']) @ F['KxU']
    # anchor: near each bud centre the curl fades (the bud is rooted); its sheets flow around it
    anchor = np.ones(len(p))
    for c, R in C:
        rad = np.linalg.norm(p - c, axis=1)
        anchor = anchor * smooth(0.35 * R, 1.6 * R, rad) ** 0.5
    v = v * (amp * env * anchor)[:, None]
    for c, R in C:                                    # each bud opens from its own centre
        q = p - c
        rad = np.linalg.norm(q, axis=1) + 1e-6
        o = bloom * (R / 0.24) * np.exp(-rad / (1.4 * R)) * smooth(0.1 * R, 0.4 * R, rad)
        v = v + (q / rad[:, None]) * o[:, None] + np.array([0, 0, 0.10]) * o[:, None]
    v[:, 2] += 0.6 * np.exp(-np.maximum(p[:, 2], 0) / 0.04) * smooth(-0.05, 0.02, -p[:, 2] + 0.02)
    return v


def flow_cluster(P0, F, G, T, C, lf=None, lag=0.22, Ttot=1.5, steps=16):
    g = np.clip(G, 0, 1)
    if lf is not None:
        g = np.clip(g * (1 + lag) - lf * lag, 0, 1)
    t_end = Ttot * (1.0 - (1.0 - g) ** 2.2)
    h = t_end / steps
    if np.ndim(h):
        h = h[:, None]
    p = P0.copy()
    for _ in range(steps):
        k1 = velocity_cluster(p, F, T, C)
        k2 = velocity_cluster(p + 0.5 * h * k1, F, T, C)
        p = p + h * k2
    return p


def flow(P0, F, G, T, Ttot=1.6, steps=14, lf=None, lag=0.18):
    """integrate the flow for a time = growth (RK2). Outer sheets flow a little less (lag) -> the rims fan apart and
    the stack shows follow-through. Returns the deformed points."""
    g = np.clip(G, 0, 1)
    if lf is not None:
        g = np.clip(g * (1 + lag) - lf * lag, 0, 1)
    t_end = Ttot * (1.0 - (1.0 - g) ** 2.2)                          # fast start, long settle
    h = t_end / steps
    if np.ndim(h):
        h = h[:, None]
    p = P0.copy()
    for _ in range(steps):
        k1 = velocity(p, F, T)
        k2 = velocity(p + 0.5 * h * k1, F, T)
        p = p + h * k2
    return p
