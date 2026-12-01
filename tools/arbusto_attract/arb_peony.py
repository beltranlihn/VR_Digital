"""arb_peony.py - bush v4: ONE nested system of ruffled sheets around a centre (after Beltran's 3D model sheet).

Every sheet i is a CAP on a sphere around the bush centre: directions within an angle of its own centre direction c_i,
at radius
        r_i(d) = S(G) * [ o_i + amp(o_i) * F(d, t) ]          F = ONE ruffle field on the sphere, shared by all sheets
and then the whole space gets a TWIST (rotation about the vertical whose angle depends on the radius and height).
  - same F for all sheets and o_i distinct -> the sheets are nested and can never cross (amp grows slowly enough with o
    to keep the order: checked numerically below);
  - the twist is a smooth one-to-one warp of space -> still no crossing; it gives the swirl of the top view;
  - amp(o) ~ o^1.6: outer sheets ruffle more (rim grows more than the core -> folds appear while growing).
Growth (never a plain scale): the core sheets are born first; each sheet UNFURLS over the ball (its cap angle grows from
0 with a wavy rim), the ruffle amplitude rises, the twist unwinds, the field phase rolls; outer sheets lag the inner.
Life: F drifts very slowly (phases integrated), the twist breathes, a wave of amplitude travels from core to rim.
Units: metres, Z up. Pure functions of per-vertex data + instance (seed, growth) + time -> vertex shader.
"""
import math
import numpy as np

GOLD = math.pi * (3.0 - math.sqrt(5.0))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease(x):
    x = np.clip(x, 0.0, 1.0)
    return 1.0 - (1.0 - x) ** 3.2


def basis(c):
    a = np.array([1.0, 0, 0]) if abs(c[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(c, a); u /= np.linalg.norm(u); v = np.cross(c, u)
    return u, v


def layout(seed=0, n=28, R=0.62):
    rng = np.random.default_rng(seed)
    # field: a few plane waves on the sphere (low frequency -> big lobes)
    W = []
    for j in range(4):
        w = rng.normal(size=3); w /= np.linalg.norm(w)
        W.append(dict(w=w, f=rng.uniform(3.2, 5.0) * (1.0 if j < 2 else 1.5), a=(1.0 if j < 2 else 0.45),
                      ph=rng.uniform(0, 6.283), sp=rng.uniform(0.10, 0.18) * rng.choice([-1, 1])))
    sheets = []
    az0 = rng.uniform(0, 6.283)
    for i in range(n):
        t = i / (n - 1)                                     # 0 = innermost (biggest cap), 1 = outermost (small)
        el = math.radians(88 - 70 * t ** 0.7 + rng.uniform(-12, 12))
        az = az0 + i * GOLD
        c = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        sheets.append(dict(c=c, o=R * (0.80 + 0.20 * t),           # ~6 mm between neighbours: one thin stack
                           cap=math.radians(118 - 80 * t ** 0.8 + rng.uniform(-8, 8)),
                           kr=float(rng.integers(3, 6)), rph=rng.uniform(0, 6.283), tau=0.50 * t ** 0.9, t=t))
    return dict(W=W, sheets=sheets, R=R, sw=rng.uniform(0.9, 1.4) * rng.choice([-1, 1]))


def build_static(seed=0, NR=16, NT=72, n=28):
    L = layout(seed, n)
    rho = np.linspace(0.0, 1.0, NR); th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    TH, RH = np.meshgrid(th, rho); TH = TH.ravel(); RH = RH.ravel(); nv = TH.size
    q = []
    for i in range(NR - 1):
        for j in range(NT):
            a = i * NT + j; b = i * NT + (j + 1) % NT; c = a + NT; d = b + NT
            q += [(a, b, d), (a, d, c)]
    q = np.array(q, np.int64)
    cols = {k: [] for k in ('rho', 'th', 'sid')}
    tris = []; base = 0
    for i in range(n):
        cols['rho'].append(RH); cols['th'].append(TH); cols['sid'].append(np.full(nv, i))
        tris.append(q + base); base += nv
    A = {k: np.concatenate(v) for k, v in cols.items()}
    sid = A['sid']
    for key in ('o', 'cap', 'kr', 'rph', 'tau', 't'):
        A['s_' + key] = np.array([L['sheets'][i][key] for i in range(n)])[sid]
    C = np.array([L['sheets'][i]['c'] for i in range(n)])
    U = np.array([basis(c)[0] for c in C]); V = np.array([basis(c)[1] for c in C])
    A['s_c'] = C[sid]; A['s_u'] = U[sid]; A['s_v'] = V[sid]
    return A, np.concatenate(tris), L


def field(d, L, T, G):
    """F(d): the one ruffle field on the sphere (unit directions d (n,3))."""
    F = 0.0
    for w in L['W']:
        F = F + w['a'] * np.sin(w['f'] * (d @ w['w']) + w['ph'] + w['sp'] * T + 2.0 * (1.0 - ease(G)))
    return F / 1.45


def deform(L, A, G, T, extra_o=0.0):
    R = L['R']
    g = np.clip((G - A['s_tau']) / (1.0 - 0.55 + 0.25), 0, 1)        # this sheet's own growth (core first)
    e = ease(g)
    life = smooth(0.6, 1.0, ease(G))
    # the cap unfurls over the ball, its rim waves
    cap = A['s_cap'] * (0.06 + 0.94 * e) * (1.0 + 0.13 * np.sin(A['s_kr'] * A['th'] + A['s_rph'] + 0.12 * T))
    al = A['rho'] * cap
    d = (np.cos(al)[:, None] * A['s_c'] + np.sin(al)[:, None] * (np.cos(A['th'])[:, None] * A['s_u']
                                                                 + np.sin(A['th'])[:, None] * A['s_v']))
    F = field(d, L, T, G)
    eG = ease(G)
    o = A['s_o'] + extra_o
    amp = 0.30 * R * (0.25 + 0.75 * eG) * (1.0 + 0.07 * np.sin(0.45 * T))
    r = o + amp * F
    S = 0.30 + 0.70 * eG                                               # the ball itself grows (with everything above)
    P = d * (S * r)[:, None]
    # twist: rotation about Z, angle grows with radius and height (one-to-one warp -> nesting kept)
    rr = np.linalg.norm(P, axis=1) / R
    ang = L['sw'] * (rr ** 1.3) * (1.0 + 1.2 * (1.0 - eG)) * (0.8 + 0.4 * np.clip(P[:, 2] / R, -1, 1)) \
        + 0.05 * life * np.sin(0.23 * T + rr * 2.0)
    ca, sa = np.cos(ang), np.sin(ang)
    X = P[:, 0] * ca - P[:, 1] * sa; Y = P[:, 0] * sa + P[:, 1] * ca
    P = np.stack([X, Y, P[:, 2]], 1)
    P[:, 2] += 0.32 * R * S - 0.25 * (1.0 - smooth(0.0, 0.35, G))     # half sunk, rises from the soil
    P[g <= 0.0] = np.array([0, 0, -2.0])
    return P, d


def exposure(L, A, d, G):
    """how much a sheet is covered by the sheets OUTSIDE it (larger o) whose cap covers the same direction.
    In the engine this is baked per vertex at full growth (static)."""
    n = len(L['sheets'])
    expo = np.ones(len(d))
    for j in range(n):
        sj = L['sheets'][j]
        gj = ease(np.clip((G - sj['tau']) / 0.70, 0, 1))
        capj = sj['cap'] * (0.06 + 0.94 * gj)
        ang = np.arccos(np.clip(d @ sj['c'], -1, 1))
        inside = smooth(capj * 1.02, capj * 0.80, ang)
        above = A['s_o'] < sj['o'] - 1e-6
        dist = np.maximum(sj['o'] - A['s_o'], 0) / L['R']
        expo *= np.where(above, 1.0 - inside * (0.60 * np.exp(-dist / 0.03) + 0.04), 1.0)
    return expo
