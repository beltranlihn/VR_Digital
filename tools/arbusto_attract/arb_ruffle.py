"""arb_ruffle.py - bush v3: a BALL of stacks of ruffled discs (after Beltran's 3D model sheet + the curls video).

A STACK = K thin discs nested like bowls, all sampling ONE height field over the plane of the stack:
    z(r, a) = bowl * r^2 + A(r) * [ sin(m (a - sw(r)) + ph) + 0.35 sin((m+2)(a - sw(r)) - 1.3 ph + 1) ] + k * d
  - A(r) grows like r^1.6: the rim grows more than the centre and must ruffle (lettuce / real tissue growth), so the
    big U folds APPEAR while the disc grows; a radius growth is never a plain scale.
  - sw(r) = a spiral twist of the folds (top view swirl); it unwinds while the stack opens.
  - every disc samples the same field at its own (r, a) and is only offset by k*d along the axis -> the discs never
    cross; each disc is a bit smaller than the one below -> stepped lines of edges with dark gaps.
A BUSH = 5-6 stacks around a core, each facing out, interleaved into a ball half sunk in the soil.
Growth: stacks emerge from the core one after another, each disc lags the one below (follow-through), radius,
ruffle, spacing open together, the fold phase rolls; fast start, long settle. Life: the phase travels slowly through
the stack, amplitude and twist breathe. Pure functions of per-vertex data + instance (seed, growth) + time -> VS.
"""
import math
import numpy as np


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease(x):
    x = np.clip(x, 0.0, 1.0)
    return 1.0 - (1.0 - x) ** 3.2


def frame_of(ax, roll):
    e3 = np.asarray(ax, float); e3 = e3 / np.linalg.norm(e3)
    a = np.array([1.0, 0, 0]) if abs(e3[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(a, e3); e1 /= np.linalg.norm(e1); e2 = np.cross(e3, e1)
    c, s = math.cos(roll), math.sin(roll)
    return c * e1 + s * e2, -s * e1 + c * e2, e3


def stacks_layout(seed=0, n=5, R=0.66, single=False):
    rng = np.random.default_rng(seed)
    S = []
    az0 = rng.uniform(0, 6.283)
    for m in range(n):
        if single:
            el, az = math.radians(90.0 - 1e-3), az0
        elif m == 0:
            el, az = math.radians(rng.uniform(70, 85)), az0
        else:
            el = math.radians(rng.uniform(5, 30)); az = az0 + m * 6.283 / (n - 1) + rng.uniform(-0.25, 0.25)
        ax = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        e1, e2, e3 = frame_of(ax, rng.uniform(0, 6.283))
        S.append(dict(e1=e1, e2=e2, e3=e3,
                      R=R * rng.uniform(0.82, 1.05) * (1.1 if m == 0 else 1.0),
                      off=R * rng.uniform(0.10, 0.25),
                      m=float(rng.integers(3, 6)),
                      a0=rng.uniform(0.20, 0.27),         # ruffle amplitude / R at the rim
                      bowl=rng.uniform(0.35, 0.65),       # bowl curvature (edges go outward)
                      sw=rng.uniform(0.6, 1.2) * rng.choice([-1, 1]),
                      ph=rng.uniform(0, 6.283),
                      start=(0.0 if m == 0 else 0.06 + 0.34 * (m - 1) / max(n - 2, 1) + rng.uniform(-0.04, 0.04))))
    return S


def build_static(seed=0, K=12, NR=16, NT=84, n_stacks=5, single=False, **over):
    S = stacks_layout(seed, 1 if single else n_stacks, single=single)
    for st in S:
        st.update(over)
    rho = np.linspace(0.0, 1.0, NR); th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    TH, RH = np.meshgrid(th, rho); TH = TH.ravel(); RH = RH.ravel(); nv = TH.size
    q = []
    for i in range(NR - 1):
        for j in range(NT):
            a = i * NT + j; b = i * NT + (j + 1) % NT; c = a + NT; d = b + NT
            q += [(a, b, d), (a, d, c)]
    q = np.array(q, np.int64)
    cols = {k: [] for k in ('rho', 'th', 'k', 'lf', 'sid')}
    tris = []; base = 0
    for si in range(len(S)):
        for k in range(K):
            cols['rho'].append(RH); cols['th'].append(TH)
            cols['k'].append(np.full(nv, float(k))); cols['lf'].append(np.full(nv, k / (K - 1)))
            cols['sid'].append(np.full(nv, si)); tris.append(q + base); base += nv
    A = {k: np.concatenate(v) for k, v in cols.items()}
    A['K'] = K
    sid = A['sid'].astype(int)
    for key in S[0]:
        A['s_' + key] = np.array([S[i][key] for i in sid], float)
    return A, np.concatenate(tris), S


SHRINK = 0.20      # each disc is SHRINK/(K-1) smaller than the one below


def field(x, y, A, e, ph, sw_amt, breath):
    """the ONE height field of a stack over its plane (every disc samples it). Organic: lobes of different sizes
    (amplitude modulated around the rim), an irregular 2nd harmonic, a mound in the centre, rims that droop and roll."""
    Rf = np.maximum(A['s_R'], 1e-3)
    rn = np.sqrt(x * x + y * y) / Rf
    th = np.arctan2(y, x)
    a = th - sw_amt * rn ** 1.2
    m = A['s_m']
    mod = 0.62 + 0.38 * np.sin(th + 0.5 * ph + 2.0) * np.sin(2 * th - 0.3 * ph + 0.7)   # big and small lobes
    Aamp = A['s_a0'] * Rf * rn ** 1.6 * (0.45 + 0.55 * e) * (1.0 + 0.08 * breath) * (0.55 + 0.75 * mod)
    wave = np.sin(m * a + ph + 0.6 * np.sin(2 * a - 0.4 * ph))         + 0.30 * np.sin((m + 3) * a - 1.3 * ph + 1.0 + 0.8 * np.sin(a + ph))
    mound = A['s_bowl'] * Rf * (1.0 - rn ** 2) * (0.6 + 0.4 * e)
    droop = -0.30 * Rf * rn ** 4 * (0.3 + 0.7 * e)
    return mound + droop + Aamp * wave + 0.02 * Rf * np.sin(6.0 * rn - 0.5 * ph) * rn


def deform(A, G, T, dk=0.0, d0=0.010, lag=0.40, ball_z=0.30):
    rho, th, lf = A['rho'], A['th'], A['lf']
    k = A['k'] + dk
    g_s = np.clip((G - A['s_start']) / 0.60, 0, 1)
    g = np.clip(g_s * (1.0 + lag) - lf * lag, 0, 1)
    e = ease(g)
    life = smooth(0.6, 1.0, g)
    R = A['s_R'] * (0.10 + 0.90 * e)
    m = A['s_m']
    breath = np.sin(0.40 * T + A['s_ph'] - 0.8 * lf)
    ph = A['s_ph'] + 0.16 * T - A.get('lagph', 0.55) * lf + 2.4 * (1.0 - e)        # the fold rolls while it opens
    sw_amt = A['s_sw'] * (1.0 + 1.4 * (1.0 - e)) * (1.0 + 0.06 * breath)

    Rk = R * (1.0 - SHRINK * lf) * (1.0 + 0.06 * np.sin(m * th + 0.7 * ph + 1.3))
    r = rho * Rk
    x = r * np.cos(th); y = r * np.sin(th)
    z = field(x, y, A, e, ph, sw_amt, breath)
    # offset along the field NORMAL (parallel sheets; along the axis they nearly touch on steep walls)
    h = 0.004
    zx = (field(x + h, y, A, e, ph, sw_amt, breath) - z) / h
    zy = (field(x, y + h, A, e, ph, sw_amt, breath) - z) / h
    nn = np.sqrt(1.0 + zx * zx + zy * zy)
    fan = A.get('fan', 0.0)
    d = d0 * (0.30 + 0.70 * e) * k * (1.0 + fan * rho ** 2)       # pages fan apart toward the rim
    x = x - d * zx / nn; y = y - d * zy / nn; z = z + d / nn
    fl = A.get('floor', None)
    if fl is not None:                       # soft floor: rims rest and pool on the ground (monotonic in z)
        kf = 14.0
        z = fl + np.logaddexp(0.0, kf * (z - fl)) / kf
    off = A['s_off'] * (0.3 + 0.7 * smooth(0.0, 0.6, g_s))
    P = (x[:, None] * A['s_e1'] + y[:, None] * A['s_e2'] + (z + off)[:, None] * A['s_e3'])
    P[:, 2] += ball_z - 0.35 * (1.0 - smooth(0.0, 0.5, G))
    P[:, 0] += 0.02 * life * np.sin(1.4 * P[:, 2] + 0.19 * T)
    P[:, 1] += 0.02 * life * np.sin(1.2 * P[:, 2] + 0.15 * T + 1.0)
    P[g_s <= 0.0] = np.array([0, 0, -2.0])
    return P
