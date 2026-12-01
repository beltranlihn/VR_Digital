"""arb_curl.py - bush v2: STACKS of parallel sheets bent by ONE shared warp (after the curls reference video).

Why this is organic (and the rosette version was not):
  - a CURL = K thin sheets stacked like the pages of a book (rest: parallel planes, spacing d). Every sheet is bent by
    the SAME smooth warp: a fold (displacement independent of the stack coordinate) and a roll around an axis whose
    radius is larger than the stack. A smooth warp of parallel planes gives nested surfaces that never cross, so the
    whole stack moves as one fabric; each sheet is a bit shorter/narrower than the one below -> stepped edge lines.
  - growth = the stack rises from the soil as a small arch of sheets and UNROLLS while it grows: length, roll radius,
    sheet spacing and fold amplitude grow together, the fold phase rolls through it, outer sheets lag the inner ones
    (follow-through). Fast start, long settle.
  - life = the same warp keeps breathing very slowly; the phase travels through the stack with a small lag per sheet.
A BUSH = a few curls around a centre, leaning out and interleaved. Everything is a pure function of per-vertex data
+ per-instance (seed, growth) + time -> vertex shader. Units: metres, Z up.
"""
import math
import numpy as np


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease(x):
    """fast start, long settle (like the reference)."""
    x = np.clip(x, 0.0, 1.0)
    return 1.0 - (1.0 - x) ** 3.2


def curls_layout(seed=0, n=5):
    rng = np.random.default_rng(seed)
    C = []
    az0 = rng.uniform(0, 6.283)
    for m in range(n):
        az = az0 + m * 6.283 / n + rng.uniform(-0.35, 0.35)
        main = (m == 0)
        C.append(dict(
            az=az,                                   # direction the curl rolls toward
            r0=rng.uniform(0.02, 0.14),              # base offset from the bush centre (toward -az: they interleave)
            L=(1.45 if main else rng.uniform(0.85, 1.2)),   # sheet length (m)
            W=(0.42 if main else rng.uniform(0.26, 0.36)),  # half width
            Rb=(0.36 if main else rng.uniform(0.24, 0.32)), # roll radius
            twist=rng.uniform(-0.45, 0.45),          # one side rolls tighter -> S shape
            fx=rng.uniform(0.8, 1.4), fy=rng.uniform(0.5, 1.0),  # fold frequencies (low)
            Af=rng.uniform(0.05, 0.08),              # fold amplitude
            As=rng.uniform(0.06, 0.12),              # in-plane S bend amplitude
            ph=rng.uniform(0, 6.283),
            lean=(0.10 if main else rng.uniform(0.25, 0.55)),  # lean of the whole curl away from the centre (rad)
            start=(0.0 if main else 0.08 + 0.30 * m / n + rng.uniform(-0.05, 0.05)),
        ))
    return C


def build_static(seed=0, K=14, NU=46, NW=13, n_curls=5):
    C = curls_layout(seed, n_curls)
    keys = ('u', 'w', 'k', 'lf', 'cid')
    cols = {k: [] for k in keys}
    u_lin = np.linspace(0, 1, NU); w_lin = np.linspace(-1, 1, NW)
    W_, U_ = np.meshgrid(w_lin, u_lin)
    U_ = U_.ravel(); W_ = W_.ravel(); nv = U_.size
    q = []
    for i in range(NU - 1):
        for j in range(NW - 1):
            a = i * NW + j; b = a + 1; c = a + NW; d = c + 1
            q += [(a, b, d), (a, d, c)]
    q = np.array(q, np.int64)
    tris = []; base = 0
    for ci in range(len(C)):
        for k in range(K):
            cols['u'].append(U_); cols['w'].append(W_)
            cols['k'].append(np.full(nv, float(k))); cols['lf'].append(np.full(nv, k / (K - 1)))
            cols['cid'].append(np.full(nv, ci))
            tris.append(q + base); base += nv
    A = {k: np.concatenate(v) for k, v in cols.items()}
    A['K'] = K
    # per-curl params broadcast per vertex (in the engine: a small table indexed by curl id, or baked in UVs)
    for key in C[0]:
        A['c_' + key] = np.array([C[int(c)][key] for c in A['cid']], float)
    return A, np.concatenate(tris), C


def deform(A, G, T, dk=0.0, d0=0.012, lag=0.35):
    """positions for bush growth G (0..1) and time T (s). dk shifts the stack coordinate (for the stack direction)."""
    u, w, lf = A['u'], A['w'], A['lf']
    k = A['k'] + dk
    g_c = np.clip((G - A['c_start']) / 0.62, 0, 1)                  # this curl's growth
    g = np.clip(g_c * (1.0 + lag) - lf * lag, 0, 1)                  # outer sheets lag (follow-through)
    e = ease(g)
    life = smooth(0.6, 1.0, g)

    # life: slow, integrated phases; a wave travels through the stack (lag per sheet)
    breath = np.sin(0.45 * T + A['c_ph'] - 0.9 * lf)
    phase = A['c_ph'] + 0.18 * T - 0.5 * lf + 2.2 * (1.0 - e)       # during growth the fold rolls through

    L = A['c_L'] * (0.14 + 0.86 * e) * (1.0 - 0.20 * lf)            # each sheet shorter than the one below
    Wd = A['c_W'] * (0.30 + 0.70 * e) * (1.0 - 0.28 * lf)
    # outline: rounded ends, slow waviness of the edge (different per sheet -> lines that breathe apart)
    outline = (0.35 + 0.65 * np.sin(np.pi * np.clip(u * 0.92 + 0.08, 0, 1)) ** 0.7) \
        * (1.0 + 0.10 * np.sin(2 * np.pi * 1.3 * u + A['c_ph'] + 0.25 * k))
    x = u * L
    y = w * Wd * outline
    d = d0 * (0.30 + 0.70 * e)
    z = k * d

    # FOLD: displacement along the stack normal, the same for every sheet -> nested
    Lr = A['c_L']; Wr = A['c_W']
    Af = A['c_Af'] * (0.25 + 0.75 * e) * (1.0 + 0.10 * breath)
    fold = Af * np.sin(2 * np.pi * (A['c_fx'] * x / Lr) + 1.7 * A['c_fy'] * y / Wr + phase) \
        + 0.45 * Af * np.sin(2 * np.pi * (0.6 * A['c_fx'] * x / Lr) - 2.3 * y / Wr + 1.3 * phase + 1.0)
    fold = fold * smooth(0.0, 0.25, u)                               # the base stays clean
    z = z + fold
    # in-plane S bend (same for all sheets)
    y = y + A['c_As'] * (0.3 + 0.7 * e) * np.sin(np.pi * 1.1 * x / Lr + 0.6 * phase) * smooth(0.0, 0.4, u)

    # ROLL: the sheet rises from the soil and curls over, radius larger than the stack; one side tighter (twist)
    Rb = A['c_Rb'] * (0.30 + 0.70 * e) * (1.0 + A['c_twist'] * y / Wr) * (1.0 + 0.04 * breath)
    th = x / Rb
    up = (Rb - z) * np.sin(th)
    out = Rb - (Rb - z) * np.cos(th)
    # local frame of the curl: 'out' toward az (leaning), 'y' sideways, 'up'
    lean = A['c_lean'] * (0.3 + 0.7 * e) + 0.03 * np.sin(0.27 * T + A['c_ph']) * life
    ca, sa = np.cos(A['c_az']), np.sin(A['c_az'])
    cl, sl = np.cos(lean), np.sin(lean)
    # rotate (out, up) by lean in its plane, then by azimuth
    out2 = out * cl + up * sl
    up2 = -out * sl + up * cl
    X = out2 * ca - y * sa
    Y = out2 * sa + y * ca
    Z = up2
    # base: offset toward -az so the curls interleave; rises out of the soil
    X = X - A['c_r0'] * ca
    Y = Y - A['c_r0'] * sa
    Z = Z - 0.22 * (1.0 - smooth(0.0, 0.5, g_c))
    P = np.stack([X, Y, Z], 1)
    # low-frequency global drift (same field for every sheet: keeps the nesting)
    P[:, 0] += 0.025 * life * np.sin(1.3 * P[:, 2] + 0.21 * T)
    P[:, 1] += 0.025 * life * np.sin(1.1 * P[:, 2] + 0.17 * T + 1.0)
    hidden = g_c <= 0.0
    P[hidden] = np.array([0, 0, -1.0])
    return P
