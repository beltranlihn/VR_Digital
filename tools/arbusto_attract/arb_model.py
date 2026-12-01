"""arb_model.py - the surreal bush for the new Attracting (offline prototype, 2026-11-23).

A bush = a clump of ROSETTES; a rosette = layers of thin PETAL SHEETS (the Windows-bloom language: stacked thin ribbons).
Every vertex is a pure function of
    static per-vertex data  (s across the petal, v along the petal, the petal's params, its rosette's frame)
  + per-instance data       (seed, growth G 0..1 = clock since birth / duration)
  + time                    (idle life, integrated phases)
so the same formulas run in the vertex shader (no VAT needed). Units: metres, Z up.

Growth is NOT a scale: the rosette rises from under the ground as a closed bud; the petals lengthen from their base,
widen, peel open from the inside out with their bend increasing, the spiral unwinds, and the frills of the edges appear
last. After that, it stays alive: petals breathe open/closed one by one, frills travel along the edges, the rosettes sway.
"""
import math
import numpy as np

GOLD = math.pi * (3.0 - math.sqrt(5.0))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------------------------------------ static layout
def rosette_petals(n_layers=9, per_layer=None, seed=0.0):
    """SHELLS of one rosette (unit size): wide sheets nested close together, all sharing one wave, so their edges
    stack in parallel lines (the bloom / ref-1 look) instead of reading as a rose. Inner = small, closed; outer = wide,
    open, rolled over. One or two shells per layer (a gap between them lets the layer behind show)."""
    rng = np.random.default_rng(int(seed * 1e6) % 2**31)
    if per_layer is None:
        per_layer = [1] * 3 + [2] * (n_layers - 3)
    P = []
    k = 0
    m = int(rng.integers(2, 4))                   # waves around the axis, shared by every shell of the rosette
    for L in range(n_layers):
        lf = L / max(n_layers - 1, 1)
        for j in range(per_layer[L]):
            span = (7.2 if L == 0 else 5.4 if L == 1 else 4.2) if per_layer[L] == 1 else (2.9 - 0.35 * lf)
            P.append(dict(
                phi=seed * 6.283 + 0.55 * L + j * (6.283 / per_layer[L]) + rng.uniform(-0.2, 0.2),
                lf=lf, span=span,
                rb=0.005 + 0.10 * lf,
                ln=0.16 + 0.42 * lf,
                aop=0.05 + 1.05 * lf,
                curl=0.35 + 1.55 * lf ** 1.3,
                rufN=float(m),                    # angular waves (shared)
                rufA=0.018 + 0.05 * lf,
                tau=0.50 * lf + 0.03 * j,
                ph=seed * 4.0 + 0.32 * L,         # small shift per layer: edges follow each other
            ))
            k += 1
    return P


def bush_layout(seed=0, n=7):
    """rosettes of one bush: centre, axis, size, start delay (fraction of the bush growth)."""
    rng = np.random.default_rng(seed)
    R = [dict(c=np.array([0.0, 0.0, -0.02]), ax=np.array([0.15, 0.0, 1.0]), sc=1.45, start=0.0, seed=rng.random(),
              el=rng.uniform(0.25, 0.4))]
    for k in range(1, n):
        az = k * GOLD * 1.0 + rng.uniform(-0.3, 0.3)
        d = rng.uniform(0.42, 0.62)
        h = rng.uniform(-0.04, 0.10)
        tilt = rng.uniform(0.35, 0.70)
        ax = np.array([math.cos(az) * math.sin(tilt), math.sin(az) * math.sin(tilt), math.cos(tilt)])
        R.append(dict(c=np.array([math.cos(az) * d, math.sin(az) * d, h]), ax=ax, sc=rng.uniform(0.72, 1.0),
                      start=0.10 + 0.32 * (k - 1) / (n - 1) + rng.uniform(-0.04, 0.04), seed=rng.random(),
                      el=rng.uniform(0.12, 0.32)))
    return R


def frame_of(ax, roll):
    e3 = ax / np.linalg.norm(ax)
    a = np.array([1.0, 0, 0]) if abs(e3[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(a, e3); e1 /= np.linalg.norm(e1); e2 = np.cross(e3, e1)
    c, s = math.cos(roll), math.sin(roll)
    return c * e1 + s * e2, -s * e1 + c * e2, e3


def build_static(seed=0, NS=26, NV=10, n_ros=7, layers=9, per_layer=None):
    """the mesh as it would be imported: a grid per petal + per-vertex attributes (what goes into UVs / vertex color)."""
    ros = bush_layout(seed, n_ros)
    cols = {k: [] for k in ('u1', 'u2', 'el', 's', 'v', 'phi', 'lf', 'span', 'rb', 'ln', 'aop', 'curl', 'rufN', 'rufA', 'tau', 'ph',
                            'cx', 'cy', 'cz', 'e1', 'e2', 'e3', 'sc', 'start', 'rid', 'rseed')}
    tris = []
    base = 0
    s_lin = np.linspace(-1, 1, NS); v_lin = np.linspace(0, 1, NV)
    S, Vv = np.meshgrid(s_lin, v_lin)          # (NV, NS)
    S = S.ravel(); Vv = Vv.ravel(); nv = S.size
    q = []
    for i in range(NV - 1):
        for j in range(NS - 1):
            a = i * NS + j; b = a + 1; c = a + NS; d = c + 1
            q += [(a, b, d), (a, d, c)]
    q = np.array(q, np.int64)
    for r_i, r in enumerate(ros):
        e1, e2, e3 = frame_of(r['ax'], r['seed'] * 6.283)
        u1, u2, _ = frame_of(np.array([1e-4, 0, 1.0]), r['seed'] * 6.283)
        for p in rosette_petals(layers, per_layer, r['seed']):
            cols['s'].append(S); cols['v'].append(Vv)
            for k in ('phi', 'lf', 'span', 'rb', 'ln', 'aop', 'curl', 'rufN', 'rufA', 'tau', 'ph'):
                cols[k].append(np.full(nv, p[k]))
            cols['cx'].append(np.full(nv, r['c'][0])); cols['cy'].append(np.full(nv, r['c'][1]))
            cols['cz'].append(np.full(nv, r['c'][2]))
            cols['e1'].append(np.tile(e1, (nv, 1))); cols['e2'].append(np.tile(e2, (nv, 1)))
            cols['e3'].append(np.tile(e3, (nv, 1)))
            cols['sc'].append(np.full(nv, r['sc'])); cols['start'].append(np.full(nv, r['start']))
            cols['rid'].append(np.full(nv, r_i)); cols['rseed'].append(np.full(nv, r['seed']))
            cols['el'].append(np.full(nv, r['el']))
            cols['u1'].append(np.tile(u1, (nv, 1))); cols['u2'].append(np.tile(u2, (nv, 1)))
            tris.append(q + base); base += nv
    A = {k: np.concatenate(v) for k, v in cols.items()}
    return A, np.concatenate(tris), (NS, NV)


# ------------------------------------------------------------------------------------------------ the "vertex shader"
def ease_out(x):
    x = np.clip(x, 0.0, 1.0)
    return 1.0 - (1.0 - x) ** 3


def deform(A, G, T, bush_seed=0.0, pulse=0.0):
    """positions for growth G (0..1, the bush) and time T (s, idle life). pulse 0..1 = a comet passing (extra life)."""
    s, v = A['s'], A['v']
    # rosette growth: each rosette starts later; ~60 % of the bush time
    Gr = np.clip((G - A['start']) / 0.58, 0.0, 1.0)
    # petal growth inside the rosette (inner first)
    g = np.clip((Gr - A['tau']) / 0.55, 0.0, 1.0)
    ge = ease_out(g)
    open_ = smooth(0.38, 1.0, g)                       # peeling open (after the cup has lengthened)
    frill = smooth(0.50, 1.0, g)                       # frills come last
    life = smooth(0.70, 1.0, g)                        # idle motion fades in only once grown

    # idle life (phases are linear in T: in the engine they are integrated by the BP, never time*speed)
    breathe = 0.07 * np.sin(0.55 * T + A['ph'] * 1.3 + A['rseed'] * 5.0) * life * (0.5 + A['lf'])
    breathe += 0.10 * pulse * life * (0.4 + A['lf'])
    phase = A['ph'] + 0.42 * T + 0.8 * pulse

    L = A['ln'] * (0.10 + 0.90 * smooth(0.0, 0.70, g)) * np.sqrt(1.0 - 0.70 * s * s)
    a0 = -0.10 + (A['aop'] + 0.10) * open_ + breathe
    bend = (0.25 + (A['curl'] - 0.25) * smooth(0.42, 1.0, g)) * (1.0 + 0.25 * breathe)
    kap = np.maximum(bend / np.maximum(A['ln'], 1e-3), 0.05)
    l = v * L
    ang = a0 + kap * l
    rb = A['rb'] * (0.35 + 0.65 * ge)
    r = rb + (np.cos(a0) - np.cos(ang)) / kap
    z = (np.sin(ang) - np.sin(a0)) / kap

    span = A['span'] * (0.50 + 0.50 * ge) * (0.40 + 0.60 * smooth(0.0, 0.55, v))
    twist = (0.9 * (1.0 - ge) + 0.25) * v
    th = A['phi'] + 0.5 * s * span + twist + 0.03 * np.sin(0.21 * T + A['rseed'] * 6.0) * life

    # frills: along the profile normal, growing toward the edge; a slow wave travels across the petal
    ruf = A['rufA'] * (frill + 0.6 * pulse) * v * v * np.sin(A['rufN'] * th + 1.6 * v + phase)
    ruf += 0.30 * A['rufA'] * frill * v ** 3 * np.sin((2 * A['rufN'] + 1) * th - 0.6 * phase + 1.0)
    r = r + ruf * np.cos(ang)
    z = z - ruf * np.sin(ang)
    # cupped petal: sides a little closer to the axis
    r = r - 0.06 * A['ln'] * s * s * v * ge

    # rosette rises out of the ground as a bud
    rise = -0.12 * (1.0 - smooth(0.0, 0.35, Gr))
    sway = 0.025 * life * np.sin(0.33 * T + A['rseed'] * 9.0)

    x = r * np.cos(th) * (1.0 + A['el']); y = r * np.sin(th) * (1.0 - 0.45 * A['el']); zz = z + rise
    sc = A['sc'][:, None] * (0.55 + 0.45 * smooth(0.0, 0.6, Gr))[:, None]
    lean = smooth(0.15, 0.9, Gr)[:, None]
    tilted = x[:, None] * A['e1'] + y[:, None] * A['e2'] + zz[:, None] * A['e3']
    upright = x[:, None] * A['u1'] + y[:, None] * A['u2'] + zz[:, None] * np.array([0, 0, 1.0])
    local = (upright + (tilted - upright) * lean) * sc
    c = np.stack([A['cx'], A['cy'], A['cz']], 1)
    up = smooth(0.0, 0.7, Gr)[:, None]
    c = c * np.array([1.0, 1.0, 0.0]) * (0.6 + 0.4 * up) + c * np.array([0, 0, 1.0]) * up   # emerges from the soil
    P = c + local
    P[:, 0] += sway * P[:, 2]
    # petals not yet born: collapsed under the ground (no pixels)
    hidden = (Gr <= 0.0)
    P[hidden] = c[hidden] - np.array([0, 0, 0.5])
    return P


def normals(P, tris):
    N = np.zeros_like(P)
    a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    fn = np.cross(b - a, c - a)
    for k in range(3):
        np.add.at(N, tris[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return N
