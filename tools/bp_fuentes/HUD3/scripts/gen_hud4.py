# gen_hud4.py — the HUD (and the loose container) rebuilt WITH CARE (2026-11-23), with the charge in three options. Same design as the approved v9 (pill, two cradles, the EEG window,
# layered stone: face / joint / canto / pale back set in), but built ANALYTICALLY instead of SDF + surface nets + decimation:
#   · every piece is its own island with clean topology: lathes (membranes), rows along the outline (face edge, canto,
#     back walls), rows along the window outline (frame), and uniform constrained-Delaunay patches only where it is flat
#   · exact normals from the defining functions (no noisy normals, nothing to see through the translucent sheet)
#   · NO LIGHTS in the Obra: the volume comes from the pieces (tones, fine joints) and an occlusion BAKED per vertex
#     (cradles, window, the step of the back): AO in the color attribute, read by an unlit material
# Units: RC (container radius in the HUD) = 25.6 / 7.5 cm. Frame: x along, y up, z toward the person (face = +z).
#   blender -b --factory-startup -P gen_hud4.py -- <out dir (web/hud-lab)> <jobs: hud:A,hud:B,hud:C,cont:A,cont:B,cont:C> [params.json]
import bpy, sys, os, math, json, time, traceback
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0]) if argv else os.getcwd()
JOBS = (argv[1] if len(argv) > 1 else 'hud:A,hud:B,hud:C,cont:A,cont:B,cont:C').split(',')
PFILE = os.path.abspath(argv[2]) if len(argv) > 2 else None
RC = 25.6 / 7.5
G = dict(A=2.75, R=1.0,
         FACE_Z=0.10, DOME=0.025, RE_TOP=0.075, RE_BOT=0.03, SLAB_B=-0.22, SLAB_TILT=0.02,
         JOINT=(-0.10, -0.015, 0.010),
         INSET=0.06, PLATE_B=-0.27, POD_B=-0.80, E_PLATE=0.05, POD_R=0.82, POD_F=0.04, POD_E=0.15,
         MEM_J=0.80, RS=0.745, ZC=0.10, RHO=0.05, RING_OUT=0.90, RING_R=0.85, NRING=360, NCC=192,
         A_HW0=0.007, A_HW1=0.020, A_DEP=0.022, C_HW0=0.0035, C_HW1=0.009,
         LENS_RIM=-0.30, B_RIN=0.812, B_ROUT=0.888, B_H=0.028, B_RE=0.012, B_CR=0.016, B_SINK=0.012, B_LIFT=0.09,
         WIN_HY=0.80, WIN_RE=1.14, WIN_K=0.10, WIN_RF=0.12, NW_ARC=12, NW_FIL=10, NW_LIN=26, FRAME_W=0.05, LIP=0.03, GLASS_Z=-0.05, WIN_RB=0.03,
         ARC_R=0.83, ARC_H=0.045, ARC_W0=0.040, ARC_W1=0.095, ARC_TAPER=1.25, ARC_DRIFT=0.045, ARC_SPAN=63.0,
         NC=48, NS=64, NTC=96, NW=192, SEG_NE=64, SEG_NS=3, SEG_NC=6, SEG_NR=5, MEM_SPH=14, MEM_FIL=7, ESP_WR=3, ESP_RR=6, WW_R=2, WW_RR=5, H_CDT=0.07, AO_RAYS=96, AO_DIST=0.45, AO_SMOOTH=2, NTC_POD=64, H_BACK=0.13)
if PFILE and os.path.exists(PFILE):
    G.update(json.load(open(PFILE, encoding='utf-8')).get('G', {}))
A, RR = G['A'], G['R']; LH = A + RR
STAGES = [('Entering', 90.0), ('Recognizing', 18.0), ('Loving', -54.0), ('Attracting', -126.0), ('Surrounding', -198.0)]
PIECES = ['cara', 'marco', 'membrana', 'canto', 'espalda', 'lamina', 'gotas', 'aro', 'segmento', 'piso']
MODE = {'m': 'hud'}
REP = {}


# ------------------------------------------------------------------ defining functions (RC)
def sd_stadium(x, y):
    if MODE['m'] == 'cont':                                  # the loose container: a circle
        return np.sqrt(np.asarray(x) ** 2 + np.asarray(y) ** 2) - RR
    qx = np.maximum(np.abs(x) - A, 0.0); return np.sqrt(qx * qx + y * y) - RR


def z_face(x, y):
    return G['FACE_Z'] + G['DOME'] * np.sqrt(np.clip(-sd_stadium(x, y) / 0.8, 0, 1))


def grad(f, x, y, e=1e-5):
    return (f(x + e, y) - f(x - e, y)) / (2 * e), (f(x, y + e) - f(x, y - e)) / (2 * e)


def unit(v):
    v = np.asarray(v, dtype=float); return v / np.linalg.norm(v, axis=-1, keepdims=True)


def n_face(x, y):
    gx, gy = grad(z_face, x, y); return unit(np.stack([-np.asarray(gx), -np.asarray(gy), np.ones_like(np.asarray(gx))], -1))


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def win2d(x, y):
    d = np.abs(y) - G['WIN_HY']
    for cx in (-A, A):
        d = smax(d, G['WIN_RE'] - np.sqrt((x - cx) ** 2 + y * y), G['WIN_K'])
    return d


def w_pod(x, y):
    return np.zeros_like(np.asarray(x, dtype=float))


def z_under(x, y):                       # the back plate's underside: FLAT (the pods are lathes of their own)
    return np.full(np.shape(x), G['PLATE_B'], dtype=float)


def n_under(x, y):
    return np.tile([0.0, 0.0, -1.0], (np.size(x), 1)).reshape(np.shape(x) + (3,)) if np.ndim(x) else np.array([0.0, 0.0, -1.0])


def joint_z(x, y):
    j = G['JOINT']; L_ = LH if MODE['m'] == 'hud' else RR; return j[0] + j[1] * x / L_ + j[2] * y


def zb(x):
    L_ = LH if MODE['m'] == 'hud' else RR; return G['SLAB_B'] + G['SLAB_TILT'] * x / L_


# ------------------------------------------------------------------ islands
ISL = []      # dict(name, piece, side, P (n,3), N (n,3), jd (n), gu (n), gv (n), F (m,3))


def add_island(name, piece, side, P, N, jd, F, gu=None, gv=None, lm=None):
    P = np.asarray(P, float); n = len(P); N = unit(np.asarray(N, float))
    F = np.asarray(F, dtype=np.int64).copy()
    # every triangle faces the way its vertex normals say (outward): one rule for all the islands
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    fn = np.cross(b - a, c - a)
    flip = (fn * (N[F[:, 0]] + N[F[:, 1]] + N[F[:, 2]])).sum(1) < 0
    F[flip] = F[flip][:, [0, 2, 1]]
    ISL.append(dict(name=name, piece=piece, side=side, P=P, N=N, jd=np.asarray(jd, float),
                    gu=np.zeros(n) if gu is None else np.asarray(gu, float), gv=np.zeros(n) if gv is None else np.asarray(gv, float),
                    lm=np.zeros(n) if lm is None else np.asarray(lm, float), F=F))


def grid_faces(nrow, ncol, closed=False, degen_first=False, degen_last=False):
    """rows × columns grid → triangles (outward = column × row). Degenerate rows collapse to one vertex (index of its col 0)."""
    F = []
    nseg = ncol if closed else ncol - 1
    idx = lambda i, j: i * ncol + (j % ncol)
    for i in range(nrow - 1):
        for c in range(nseg):
            a, b, cc, d = idx(i, c), idx(i, c + 1), idx(i + 1, c + 1), idx(i + 1, c)
            if degen_first and i == 0:
                F.append((idx(0, 0), cc, d))
            elif degen_last and i + 1 == nrow - 1:
                F.append((a, b, idx(i + 1, 0)))
            else:
                F.append((a, b, cc)); F.append((a, cc, d))
    return F


def stadium_half(side):
    """outline columns for one half, from x = 0 at the bottom, around the cap, to x = 0 at the top (counterclockwise seen
    from +z): (ox, oy, nx, ny). Left half = mirror, reversed (keeps the winding)."""
    NC, NS = G['NC'], G['NS']; hs = NS // 2
    cols = []
    for k in range(hs):
        cols.append((A * k / hs, -RR, 0.0, -1.0))
    for k in range(NC):
        th = -math.pi / 2 + math.pi * k / NC
        cols.append((A + RR * math.cos(th), RR * math.sin(th), math.cos(th), math.sin(th)))
    for k in range(hs + 1):
        cols.append((A - A * k / hs, RR, 0.0, 1.0))
    cols = np.array(cols)
    if side < 0:
        cols = cols[::-1].copy(); cols[:, 0] *= -1; cols[:, 2] *= -1
    return cols


def window_outline():
    """the EEG window, EXACT: top/bottom straight edges (|y| = WIN_HY), the ends are arcs concentric to each container
    (r = WIN_RE: the window lies outside them) and every corner is a true fillet of radius WIN_RF. Sampled per quadrant
    (end arc, fillet, straight) and mirrored, counterclockwise from (+x, 0). Normal = out of the window (into the face)."""
    HY, RE, RF = G['WIN_HY'], G['WIN_RE'], G['WIN_RF']
    yc = HY - RF; xc = A - math.sqrt((RE + RF) ** 2 - yc ** 2)          # fillet center (top-right corner)
    ta = math.atan2(yc, xc - A)                                        # direction C → F (between 90° and 180°)
    tc = (A + RE * math.cos(ta), RE * math.sin(ta))                    # tangent point on the end arc
    q = []
    n_arc, n_fil, n_lin = G['NW_ARC'], G['NW_FIL'], G['NW_LIN']
    for k in range(n_arc):                                             # end arc: from (A − RE, 0) up to the fillet
        th = math.pi + (ta - math.pi) * k / n_arc
        p = (A + RE * math.cos(th), RE * math.sin(th)); q.append((*p, -math.cos(th), -math.sin(th)))
    a0 = math.atan2(tc[1] - yc, tc[0] - xc)                            # the fillet, from the arc to the straight edge
    for k in range(n_fil):
        a = a0 + (math.pi / 2 - a0) * k / n_fil
        q.append((xc + RF * math.cos(a), yc + RF * math.sin(a), math.cos(a), math.sin(a)))
    for k in range(n_lin + 1):                                         # the straight edge, to x = 0
        q.append((xc * (1 - k / n_lin), HY, 0.0, 1.0))
    Q = np.array(q)                                                    # (+x,0) → (0,+y)
    Q2 = Q[::-1][1:] * [-1, 1, -1, 1]                                  # (0,+y) → (−x,0)
    top = np.concatenate([Q, Q2], 0)
    bot = top[::-1][1:-1] * [1, -1, 1, -1]
    Wq = np.concatenate([top, bot], 0)
    return Wq[:, :2].copy(), Wq[:, 2:].copy()


_WD = {}


def win_dist(x, y):
    """unsigned distance to the window outline (dense polyline of the exact curve)."""
    if 'P' not in _WD:
        sv = dict(G); G.update(NW_ARC=200, NW_FIL=120, NW_LIN=400)
        _WD['P'] = window_outline()[0]; G.update(sv)
    P = _WD['P']; x = np.atleast_1d(x); y = np.atleast_1d(y)
    out = np.empty(len(x))
    for s0 in range(0, len(x), 2000):
        dx = x[s0:s0 + 2000, None] - P[None, :, 0]; dy = y[s0:s0 + 2000, None] - P[None, :, 1]
        out[s0:s0 + 2000] = np.sqrt((dx * dx + dy * dy).min(1))
    return out


def pip(px, py, loop):
    """even-odd point in polygon (vectorized over points)."""
    x0, y0 = loop[:, 0], loop[:, 1]; x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    inside = np.zeros(len(px), bool)
    for a, b, c, d in zip(x0, y0, x1, y1):
        cond = ((b > py) != (d > py)) & (px < (c - a) * (py - b) / (d - b + 1e-30) + a)
        inside ^= cond
    return inside


def cdt_region(loops, holes, extra_xy, zfun, nfun, keep):
    """uniform constrained Delaunay patch. loops/holes: lists of (k,2) arrays (closed). extra_xy: Steiner points.
    Returns (P, N, F, n_boundary_vertices_in_order) — the boundary vertices come first, in the order given."""
    bpts = [l for l in loops] + [h for h in holes]
    B = np.concatenate(bpts, 0)
    edges, off = [], 0
    for l in bpts:
        k = len(l)
        edges += [(off + i, off + (i + 1) % k) for i in range(k)]
        off += k
    allp = np.concatenate([B, extra_xy], 0) if len(extra_xy) else B
    vin = [Vector((float(x), float(y))) for x, y in allp]
    vo, eo, fo, ov, oe, of_ = delaunay_2d_cdt(vin, edges, [], 0, 1e-7)
    mapo = np.zeros(len(vo), dtype=np.int64)
    for i, orig in enumerate(ov):
        mapo[i] = orig[0] if orig else -1
    if (mapo < 0).any():
        raise RuntimeError('CDT added vertices (crossing constraints)')
    F = []
    for f in fo:
        tri = [mapo[i] for i in f]
        c = allp[tri].mean(0)
        if keep(c[0], c[1]):
            F.append(tri)
    F = np.array(F)
    # orient up (+z) in the plane: counterclockwise
    a, b, c = allp[F[:, 0]], allp[F[:, 1]], allp[F[:, 2]]
    cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    F[cr < 0] = F[cr < 0][:, [0, 2, 1]]
    P = np.stack([allp[:, 0], allp[:, 1], zfun(allp[:, 0], allp[:, 1])], 1)
    N = nfun(allp[:, 0], allp[:, 1])
    return P, N, F, len(B)


def steiner(keep, xmin, xmax, ymin, ymax, h, bnd, margin):
    xs = np.arange(xmin + h / 2, xmax, h); ys = np.arange(ymin + h / 2, ymax, h)
    X, Y = np.meshgrid(xs, ys); X = X.ravel(); Y = Y.ravel()
    Y = Y + (np.round(X / h) % 2) * h / 2          # staggered (even triangles)
    k = keep(X, Y)
    X, Y = X[k], Y[k]
    if len(X) and len(bnd):
        d = np.min(np.hypot(X[:, None] - bnd[None, :, 0], Y[:, None] - bnd[None, :, 1]), 1)
        X, Y = X[d > margin], Y[d > margin]
    return np.stack([X, Y], 1)


def segment(p0, p1, h):
    n = max(1, int(math.ceil(np.linalg.norm(np.subtract(p1, p0)) / h)))
    return np.array([np.add(p0, np.subtract(p1, p0) * k / n) for k in range(1, n)]).reshape(-1, 2)



# ======================================================================================================================
# v4 (2026-11-23): the charge, three ways. Around each cradle the zone is now three pieces: the cup (membrana, to
# MEM_J), a RING (r MEM_J..RING_OUT) where the charge lives, and the face. The ring of the right container is one of:
#   A  a fine channel with a ribbon of light at its bottom, in 5 arcs (thin tail → thick head), dark line at rest
#   B  5 stone SEGMENTS (pieces with crisp edges) on a pale floor; a ribbon of light at the foot of each one; the
#      segment rises a little as its stage charges
#   C  5 fine engraved arcs that are DRAWN with light as the stage charges (like the hand lines of the scan)
# The left container (the stage data) gets the same ring, plain. The loose container is the HUD's end made round.
# ======================================================================================================================
def stage_at(th):
    """the charge arc of a direction around the cradle: (k, s 0..1 clockwise from the thin tail) or None."""
    span = G['ARC_SPAN']
    for k, (nm, thc) in enumerate(STAGES):
        d = (math.degrees(th) - thc + 180.0) % 360.0 - 180.0
        if abs(d) <= span / 2:
            return k, 0.5 - d / span
    return None


def taper(s, h0, h1):
    """half width along a charge arc: thin tail → thick head, rounded ends."""
    hw = h0 + (h1 - h0) * s ** 1.25
    e = min(s, 1 - s) / 0.035
    return hw * math.sqrt(max(0.0, min(1.0, e)))


def numeric_normals(Pg, closed_cols=True):
    """normals of a rows × cols grid from central differences (consistent orientation: column × row)."""
    if closed_cols:
        tc = np.roll(Pg, -1, 1) - np.roll(Pg, 1, 1)
    else:
        tc = np.gradient(Pg, axis=1)
    tr = np.gradient(Pg, axis=0)
    n = np.cross(tc, tr)
    l = np.linalg.norm(n, axis=-1, keepdims=True)
    return np.where(l > 1e-12, n / np.maximum(l, 1e-12), np.array([0.0, 0.0, 1.0]))


def build_membrane(name, side, cx):
    """the cup (cradle) as a lathe around the container center: flat rim → fillet → sphere down to the bottom."""
    NTC = G['NTC']; RS, ZC, RHO, MJ = G['RS'], G['ZC'], G['RHO'], G['MEM_J']
    rows = []
    for k in range(NTC):
        th = 2 * math.pi * k / NTC; ct, sn = math.cos(th), math.sin(th)
        z0 = float(z_face(np.array(cx + MJ * ct), np.array(MJ * sn)))
        zf_ = z0 - RHO; rf = math.sqrt((RS + RHO) ** 2 - (zf_ - ZC) ** 2)
        col = []
        for r in (MJ, 0.5 * (MJ + rf)):
            px, py = cx + r * ct, r * sn
            col.append((px, py, float(z_face(np.array(px), np.array(py))), *n_face(np.array(px), np.array(py)), MJ - r))
        phs = math.atan2(ZC - zf_, -rf)
        if phs < 0:
            phs += 2 * math.pi
        for m in range(0, G['MEM_FIL'] + 1):
            ph = math.pi / 2 + (phs - math.pi / 2) * m / G['MEM_FIL']
            rr = rf + RHO * math.cos(ph); zz = zf_ + RHO * math.sin(ph)
            col.append((cx + rr * ct, rr * sn, zz, math.cos(ph) * ct, math.cos(ph) * sn, math.sin(ph), MJ - rr))
        psT = math.asin(min(1.0, (rf + RHO * math.cos(phs)) / RS))
        for m in range(1, G['MEM_SPH'] + 1):
            ps = psT * (1 - m / G['MEM_SPH'])
            rr = RS * math.sin(ps); zz = ZC - RS * math.cos(ps)
            col.append((cx + rr * ct, rr * sn, zz, -math.sin(ps) * ct, -math.sin(ps) * sn, math.cos(ps), MJ - rr))
        rows.append(col)
    M = np.array(rows).transpose(1, 0, 2)
    add_island(name, 'membrana', side, M[..., :3].reshape(-1, 3), M[..., 3:6].reshape(-1, 3), M[..., 6].ravel(),
               grid_faces(M.shape[0], NTC, closed=True, degen_last=True))


def build_ring(name, side, cx, var):
    """the ring around a cradle (r MEM_J..RING_OUT). var: 'plain' | 'A' | 'B' | 'C'."""
    NT_ = G['NRING']; MJ, RO, RG = G['MEM_J'], G['RING_OUT'], G['RING_R']
    ths = 2 * math.pi * np.arange(NT_) / NT_
    cols = []
    for th in ths:
        st = stage_at(th) if var in ('A', 'B', 'C') else None
        k, s = st if st else (-1, 0.0)
        gu = (k + min(0.999, max(0.0, s))) if st else -1.0
        if var == 'A':
            hw = taper(s, G['A_HW0'], G['A_HW1']) if st else 0.0
            dep = G['A_DEP'] * min(1.0, hw / 0.007)
            prof = [(MJ, 0, 0), (MJ + 0.012, 0, 0), (RG - hw - 0.010, 0, 0), (RG - hw - 0.004, 0, 0), (RG - hw, -0.45 * dep, 0),
                    (RG - hw + 0.003, -dep, 1), (RG, -dep, 1), (RG + hw - 0.003, -dep, 1), (RG + hw, -0.45 * dep, 0),
                    (RG + hw + 0.004, 0, 0), (RG + hw + 0.010, 0, 0), (RO - 0.012, 0, 0), (RO, 0, 0)]
            lk = 1.0 if st else 0.0
        elif var == 'B':
            sk = G['B_SINK']
            prof = [(MJ, 0, 0), (MJ + 1e-4, -sk * 0.5, 0.5), (MJ + 2e-4, -sk, 1), (MJ + 0.02, -sk, 1), (0.5 * (MJ + RO), -sk, 1),
                    (RO - 0.02, -sk, 1), (RO - 2e-4, -sk, 1), (RO - 1e-4, -sk * 0.5, 0.5), (RO, 0, 0)]
            lk, gu = 0.0, -1.0
        else:                                               # 'C' and 'plain': flat, rows dense around the line
            hw = taper(s, G['C_HW0'], G['C_HW1']) if (st and var == 'C') else 0.0
            prof = [(r, 0, 0) for r in (MJ, MJ + 0.015, RG - 0.02, RG - 0.01, RG - 0.004, RG, RG + 0.004, RG + 0.01, RG + 0.02, RO - 0.015, RO)]
            lk = 2.0 if (st and var == 'C') else 0.0
        col = []
        for (r, dz, msk) in prof:
            px, py = cx + r * math.cos(th), r * math.sin(th)
            z = float(z_face(np.array(px), np.array(py))) + dz
            if var == 'C' and lk == 2.0:
                lm = (abs(r - RG) - hw)                        # signed distance to the line's edge (RC): < 0 inside
            else:
                lm = float(msk)
            jd = 9.0 if var == 'B' else min(r - MJ, RO - r)
            col.append((px, py, z, jd, gu, lk, lm))
        cols.append(col)
    Rg = np.array(cols).transpose(1, 0, 2)                  # rows × cols × 7
    P = Rg[..., :3]
    N = numeric_normals(P)
    if N[..., 2].mean() < 0:
        N = -N
    piece = 'piso' if var == 'B' else 'aro'
    add_island(name, piece, side, P.reshape(-1, 3), N.reshape(-1, 3), Rg[..., 3].ravel(),
               grid_faces(Rg.shape[0], NT_, closed=True), Rg[..., 4].ravel(), Rg[..., 5].ravel(), Rg[..., 6].ravel())
    if var == 'B':
        build_segments(name, side, cx)


def rrect(L, w, cr, n_edge, n_side, n_corner):
    """a rounded rectangle [0, L] × [−w/2, w/2] (s, n), counterclockwise: points + outward normals."""
    P, N = [], []
    def arc(cs, cn, a0, a1, m):
        for i in range(m):
            a = a0 + (a1 - a0) * i / m
            P.append((cs + cr * math.cos(a), cn + cr * math.sin(a))); N.append((math.cos(a), math.sin(a)))
    def edge(p0, p1, nrm, m):
        for i in range(m):
            t = i / m; P.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)); N.append(nrm)
    h = w / 2
    edge((cr, -h), (L - cr, -h), (0, -1), n_edge); arc(L - cr, -h + cr, -math.pi / 2, 0, n_corner)
    edge((L, -h + cr), (L, h - cr), (1, 0), n_side); arc(L - cr, h - cr, 0, math.pi / 2, n_corner)
    edge((L - cr, h), (cr, h), (0, 1), n_edge); arc(cr, h - cr, math.pi / 2, math.pi, n_corner)
    edge((0, h - cr), (0, -h + cr), (-1, 0), n_side); arc(cr, -h + cr, math.pi, 1.5 * math.pi, n_corner)
    return np.array(P), np.array(N)


def build_segments(name, side, cx):
    """B: five stone segments on the ring, crisp rounded edges, the light ribbon at their foot."""
    rin, rout = G['B_RIN'], G['B_ROUT']; rm = 0.5 * (rin + rout); w = rout - rin
    span = math.radians(G['ARC_SPAN']); L = rm * span; cr = G['B_CR']; re = G['B_RE']
    for k, (nm, thc) in enumerate(STAGES):
        th0 = math.radians(thc) + span / 2
        mp = lambda s_, n_: (cx + (rm + n_) * math.cos(th0 - s_ / rm), (rm + n_) * math.sin(th0 - s_ / rm))
        O2, N2 = rrect(L, w, cr, G['SEG_NE'], G['SEG_NS'], G['SEG_NC'])
        nO = len(O2)
        rows = []
        for j in range(nO):
            s_, n_ = O2[j]; ns, nn = N2[j]
            px, py = mp(s_, n_)
            zf = float(z_face(np.array(px), np.array(py)))
            zt, zfl = zf + G['B_H'], zf - G['B_SINK']
            col = []
            for i in range(G['SEG_NR'] + 1):                      # top edge (rounded)
                a = math.pi / 2 * i / G['SEG_NR']
                u = re - re * math.sin(a); z = zt - re + re * math.cos(a)
                col.append((s_ - ns * u, n_ - nn * u, z, 0.0))
            for z, m in ((zfl + 0.016, 0.0), (zfl + 0.012, 1.0), (zfl - 0.5 * G['B_LIFT'], 1.0), (zfl - G['B_LIFT'], 1.0)):
                col.append((s_, n_, z, m))
            rows.append(col)
        Rg = np.array(rows).transpose(1, 0, 2)                    # rows × cols × 4 (s, n, z, mask)
        XY = np.array([[mp(a_, b_) for a_, b_ in zip(Rg[i, :, 0], Rg[i, :, 1])] for i in range(Rg.shape[0])])
        P = np.concatenate([XY, Rg[..., 2:3]], -1)
        N = numeric_normals(P)
        if N[0, :, 2].mean() < 0:
            N = -N
        gu = k + np.clip(Rg[..., 0] / L, 0, 0.999)
        Pw = P.reshape(-1, 3); Nw_ = N.reshape(-1, 3)
        Fw = grid_faces(Rg.shape[0], nO, closed=True)
        # the top: a flat patch inside row 0
        loop = XY[0]
        keepT = lambda x, y, lp=loop: pip(np.atleast_1d(x), np.atleast_1d(y), lp)
        ss, nn_ = np.meshgrid(np.arange(re + 0.02, L - re - 0.01, 0.035), np.arange(-w / 2 + re + 0.012, w / 2 - re - 0.01, 0.025))
        st = np.array([mp(a_, b_) for a_, b_ in zip(ss.ravel(), nn_.ravel())]).reshape(-1, 2)
        zt_f = lambda x, y: z_face(x, y) + G['B_H']
        Pt, Nt, Ft, nbt = cdt_region([loop], [], st, zt_f, n_face, keepT)
        remap = np.zeros(len(Pt), dtype=np.int64); extraP, extraN = [], []
        nxt = len(Pw)
        for i in range(len(Pt)):
            if i < nO:
                remap[i] = i
            else:
                remap[i] = nxt; nxt += 1; extraP.append(Pt[i]); extraN.append(Nt[i])
        Pall = np.concatenate([Pw, np.array(extraP).reshape(-1, 3)], 0); Nall = np.concatenate([Nw_, np.array(extraN).reshape(-1, 3)], 0)
        su = np.zeros(len(Pall)); su[:len(Pw)] = gu.ravel()
        # the top's inner vertices: progress from their angle
        if len(extraP):
            ex = np.array(extraP); thv = np.arctan2(ex[:, 1], ex[:, 0] - cx)
            sv = ((th0 - thv + math.pi) % (2 * math.pi) - math.pi) * rm / L
            su[len(Pw):] = k + np.clip(sv, 0, 0.999)
        msk = np.zeros(len(Pall)); msk[:len(Pw)] = Rg[..., 3].ravel()
        add_island(f'{name}_seg{k}', 'segmento', side, Pall, Nall, np.full(len(Pall), 9.0), Fw + remap[Ft].tolist(),
                   su, np.ones(len(Pall)), msk)


def band_rows(C):
    """the band along the outline columns C: U = the face's edge (rows from the face down to the joint), Lr = the
    canto (joint → bottom edge → the step's underside)."""
    up_rows, lo_rows = [], []
    for (ox, oy, nx, ny) in C:
        px, py = ox - nx * G['RE_TOP'], oy - ny * G['RE_TOP']
        zf = float(z_face(np.array(px), np.array(py)))
        nf = n_face(np.array(px), np.array(py))
        col_u, col_l = [], []
        for k in range(9):
            ang = math.pi / 2 * k / 8
            u = G['RE_TOP'] - G['RE_TOP'] * math.sin(ang); z = zf - G['RE_TOP'] + G['RE_TOP'] * math.cos(ang)
            n3 = nf if k == 0 else np.array([nx * math.sin(ang), ny * math.sin(ang), math.cos(ang)])
            col_u.append((ox - nx * u, oy - ny * u, z, *n3))
        zj = float(joint_z(ox, oy)); z0 = zf - G['RE_TOP']
        for k in (1, 2):
            col_u.append((ox, oy, z0 + (zj - z0) * k / 2, nx, ny, 0.0))
        zbot = float(zb(ox)); z1 = zbot + G['RE_BOT']
        col_l.append((ox, oy, zj, nx, ny, 0.0))
        for k in (1, 2):
            col_l.append((ox, oy, zj + (z1 - zj) * k / 2, nx, ny, 0.0))
        for k in range(1, 7):
            ang = math.pi / 2 * k / 6
            u = G['RE_BOT'] - G['RE_BOT'] * math.cos(ang); z = zbot + G['RE_BOT'] - G['RE_BOT'] * math.sin(ang)
            col_l.append((ox - nx * u, oy - ny * u, z, nx * math.cos(ang), ny * math.cos(ang), -math.sin(ang)))
        col_l.append((ox - nx * G['INSET'], oy - ny * G['INSET'], zbot, 0.0, 0.0, -1.0))
        up_rows.append(col_u); lo_rows.append(col_l)
    return np.array(up_rows).transpose(1, 0, 2), np.array(lo_rows).transpose(1, 0, 2)


def build_container(VAR):
    """the loose container: the HUD's end made round, every piece a lathe around its center."""
    NCC = G['NCC']
    ts = 2 * math.pi * np.arange(NCC) / NCC
    C = [(math.cos(t), math.sin(t), math.cos(t), math.sin(t)) for t in ts]
    U, Lr = band_rows(C)
    # the face: a thin flat ring from the charge ring to the edge, then the edge and the side down to the joint
    RO = G['RING_OUT']; r0 = 1 - G['RE_TOP']
    pre = []
    for r in (RO, 0.5 * (RO + r0)):
        row = []
        for t in ts:
            px, py = r * math.cos(t), r * math.sin(t)
            row.append((px, py, float(z_face(np.array(px), np.array(py))), *n_face(np.array(px), np.array(py))))
        pre.append(row)
    Uc = np.concatenate([np.array(pre), U], 0)
    Pc = Uc[..., :3].reshape(-1, 3)
    jd = np.minimum(np.abs(Pc[:, 2] - joint_z(Pc[:, 0], Pc[:, 1])), np.abs(np.hypot(Pc[:, 0], Pc[:, 1]) - RO))
    add_island('cara', 'cara', 0, Pc, Uc[..., 3:].reshape(-1, 3), jd, grid_faces(Uc.shape[0], NCC, closed=True))
    Pl = Lr[..., :3].reshape(-1, 3)
    add_island('canto', 'canto', 0, Pl, Lr[..., 3:].reshape(-1, 3), np.abs(Pl[:, 2] - joint_z(Pl[:, 0], Pl[:, 1])),
               grid_faces(Lr.shape[0], NCC, closed=True))
    # the back: set in, deep (it holds the cup), a rounded bottom edge and a flat bottom
    # (v4b: the deep drum read as odd shadows from behind) → a short set-in wall, then a half ellipsoid: vertical at the
    # rim, flat at the center, deep enough to hold the cup (bottom at POD_B)
    rw = 1 - G['INSET']; zr = G['LENS_RIM']; bb = zr - G['POD_B']
    prof = [(rw, None, 0.0, 1.0, 0.0), (rw, None, 0.5, 1.0, 0.0), (rw, None, 1.0, 1.0, 0.0)]
    NL = 16
    for k in range(1, NL + 1):
        b = math.pi / 2 * k / NL
        n_ = np.array([bb * math.cos(b), -rw * math.sin(b)]); n_ /= np.linalg.norm(n_)
        prof.append((rw * math.cos(b), zr - bb * math.sin(b), None, n_[0], n_[1]))
    rows = []
    for (r, z, f, nr, nz) in prof:
        row = []
        for t in ts:
            zbot = float(zb(math.cos(t)))
            zz = z if z is not None else zbot + (zr - zbot) * f
            row.append((r * math.cos(t), r * math.sin(t), zz, nr * math.cos(t), nr * math.sin(t), nz))
        rows.append(row)
    E_ = np.array(rows)
    add_island('espalda', 'espalda', 0, E_[..., :3].reshape(-1, 3), E_[..., 3:].reshape(-1, 3), np.full(E_.shape[0] * NCC, 9.0),
               grid_faces(E_.shape[0], NCC, closed=True, degen_last=True))
    build_membrane('membrana', 0, 0.0)
    build_ring('aro', 0, 0.0, VAR)



def build_hud(VAR):
    T0 = time.time()
    W, Nw = window_outline(); NWc = len(W)
    iTop = int(np.argmin(np.abs(W[:, 0]) + (W[:, 1] < 0) * 9))       # (0, +y)
    iBot = int(np.argmin(np.abs(W[:, 0]) + (W[:, 1] > 0) * 9))       # (0, −y)

    def wcols(side):
        """window columns for one half, from the top x = 0 going around that end to the bottom x = 0, in the order that
        keeps the face counterclockwise (right half: top → +x → bottom is clockwise around the window = ccw for the face
        region outside it)."""
        if side > 0:
            idx = [(iTop - k) % NWc for k in range((iTop - iBot) % NWc + 1)]   # top → (+x,0) → bottom (decreasing)
        else:
            idx = [(iTop + k) % NWc for k in range((iBot - iTop) % NWc + 1)]   # top → (−x,0) → bottom (increasing)
        return np.array(idx)

    for side, sname in ((1, 'R'), (-1, 'L')):
        C = stadium_half(side); nc = len(C)
        # ---------------- the band: face edge (upper, piece "cara") + canto (lower), rows along the outline
        U, Lr = band_rows(C)
        # canto (lower band) — its own island
        Pc = Lr[..., :3].reshape(-1, 3); Nc = Lr[..., 3:].reshape(-1, 3)
        add_island(f'canto_{sname}', 'canto', side, Pc, Nc, np.abs(Pc[:, 2] - joint_z(Pc[:, 0], Pc[:, 1])),
                   grid_faces(Lr.shape[0], nc))
        # ---------------- the back: walls along the outline (set in) + the underside (CDT) + the lower window wall
        er = []
        for (ox, oy, nx, ny) in C:
            zbot = float(zb(ox))
            pwx, pwy = ox - nx * G['INSET'], oy - ny * G['INSET']
            w = float(w_pod(np.array(pwx), np.array(pwy))); e = G['E_PLATE']
            pbx, pby = ox - nx * (G['INSET'] + e), oy - ny * (G['INSET'] + e)
            zu = float(z_under(np.array(pbx), np.array(pby)))
            col = [(pwx, pwy, zbot, nx, ny, 0.0)]
            for k in range(1, G['ESP_WR'] + 1):
                col.append((pwx, pwy, zbot + (zu + e - zbot) * k / G['ESP_WR'], nx, ny, 0.0))
            for k in range(1, G['ESP_RR'] + 1):
                b = math.pi / 2 * k / G['ESP_RR']
                u = G['INSET'] + e - e * math.cos(b); z = zu + e - e * math.sin(b)
                col.append((ox - nx * u, oy - ny * u, z, nx * math.cos(b), ny * math.cos(b), -math.sin(b)))
            nu = n_under(np.array(pbx), np.array(pby))
            col[-1] = (pbx, pby, zu, *nu)
            er.append(col)
        Er = np.array(er).transpose(1, 0, 2)
        wc = wcols(side)
        ww = []
        for i in wc:
            wx, wy = W[i]; nx, ny = Nw[i]
            zu = float(z_under(np.array(wx), np.array(wy)))
            col = [(wx, wy, G['GLASS_Z'], -nx, -ny, 0.0)]
            zt = zu + G['WIN_RB']
            for k in range(1, G['WW_R'] + 1):
                col.append((wx, wy, G['GLASS_Z'] + (zt - G['GLASS_Z']) * k / G['WW_R'], -nx, -ny, 0.0))
            for k in range(1, G['WW_RR'] + 1):
                b = math.pi / 2 * k / G['WW_RR']
                u = G['WIN_RB'] - G['WIN_RB'] * math.cos(b); z = zu + G['WIN_RB'] - G['WIN_RB'] * math.sin(b)
                col.append((wx + nx * u, wy + ny * u, z, -nx * math.cos(b), -ny * math.cos(b), -math.sin(b)))
            pbx, pby = wx + nx * G['WIN_RB'], wy + ny * G['WIN_RB']
            col[-1] = (pbx, pby, float(z_under(np.array(pbx), np.array(pby))), *n_under(np.array(pbx), np.array(pby)))
            ww.append(col)
        Wr = np.array(ww).transpose(1, 0, 2)        # (rows, cols, 6): cols top x=0 → end → bottom x=0
        # underside region of this half: outer loop = back wall last row; at x = 0 down to the window ring; window ring
        outer = Er[-1, :, :2]                                  # bottom x=0 → cap → top x=0 (ccw)
        wring = Wr[-1, :, :2]                                  # top x=0 → end → bottom x=0
        if side > 0:
            sTop = segment(outer[-1], wring[0], G['H_CDT'] * 0.7); sBot = segment(wring[-1], outer[0], G['H_CDT'] * 0.7)
            loop = np.concatenate([outer, sTop, wring, sBot], 0)
        else:
            # left half: outer goes top x=0 → left cap → bottom x=0; window cols go top → (−x) → bottom
            sBot = segment(outer[-1], wring[-1], G['H_CDT'] * 0.7); sTop = segment(wring[0], outer[0], G['H_CDT'] * 0.7)
            loop = np.concatenate([outer, sBot, wring[::-1], sTop], 0)
        cxp = side * A; Rp, fp, ep = G['POD_R'], G['POD_F'], G['POD_E']
        ths = 2 * math.pi * np.arange(G['NTC_POD']) / G['NTC_POD']
        pod_ring = np.stack([cxp + (Rp + fp) * np.cos(ths), (Rp + fp) * np.sin(ths)], 1)
        keepU = lambda x, y, lp=loop, c_=cxp: pip(np.atleast_1d(x), np.atleast_1d(y), lp) & (np.hypot(np.atleast_1d(x) - c_, np.atleast_1d(y)) > G['POD_R'] + G['POD_F'])
        st = steiner(keepU, -LH if side < 0 else 0, LH if side > 0 else 0, -RR, RR, G['H_BACK'], np.concatenate([loop, pod_ring], 0), G['H_BACK'] * 0.55)
        Pu, Nu, Fu, nb = cdt_region([loop], [pod_ring], st, z_under, n_under, keepU)
        # assemble the back island: walls grid + window wall grid + underside (shares the boundary rows)
        Pw_ = Er[..., :3].reshape(-1, 3); Nw_ = Er[..., 3:].reshape(-1, 3)
        F_e = grid_faces(Er.shape[0], nc)
        off = len(Pw_)
        Pww = Wr[..., :3].reshape(-1, 3); Nww = Wr[..., 3:].reshape(-1, 3)
        # the window wall runs top → end → bottom; for the right half that is clockwise seen from +z: flip its faces
        Fw = np.array(grid_faces(Wr.shape[0], Wr.shape[1]))
        if side > 0:
            Fw = Fw[:, [0, 2, 1]]
        F_w = (Fw + off).tolist()
        off2 = off + len(Pww)
        # map the underside's boundary vertices onto the wall rows (same positions) and append the Steiner vertices
        ncol_e, nrow_e = nc, Er.shape[0]; ncol_w, nrow_w = Wr.shape[1], Wr.shape[0]
        bmap = []
        bmap += [(nrow_e - 1) * ncol_e + j for j in range(ncol_e)]
        bmap += [-1] * len(sTop if side > 0 else sBot)
        wl = [off + (nrow_w - 1) * ncol_w + j for j in range(ncol_w)]
        bmap += wl if side > 0 else wl[::-1]
        bmap += [-1] * len(sBot if side > 0 else sTop)
        bmap += [-1] * len(pod_ring)
        extraP, extraN, remap = [], [], np.zeros(len(Pu), dtype=np.int64)
        nxt = off2
        for i in range(len(Pu)):
            if i < nb and bmap[i] >= 0:
                remap[i] = bmap[i]
            else:
                remap[i] = nxt; nxt += 1; extraP.append(Pu[i]); extraN.append(Nu[i])
        Pe = np.concatenate([Pw_, Pww, np.array(extraP)], 0); Ne = np.concatenate([Nw_, Nww, np.array(extraN)], 0)
        Fe = F_e + F_w + remap[Fu].tolist()
        add_island(f'espalda_{sname}', 'espalda', side, Pe, Ne, np.full(len(Pe), 9.0), Fe)
        # the pod behind the container: a disc with a straight wall, a flat bottom, a rounded bottom edge and a concave
        # fillet into the plate (a lathe: clean normals all around)
        prof = [(Rp + fp, G['PLATE_B'], 0.0, -1.0)]
        for k in range(1, 7):
            ph = math.pi / 2 * k / 6
            prof.append((Rp + fp - fp * math.sin(ph), G['PLATE_B'] - fp + fp * math.cos(ph), math.sin(ph), -math.cos(ph)))
        z0, z1 = G['PLATE_B'] - fp, G['POD_B'] + ep
        for k in (1, 2, 3):
            prof.append((Rp, z0 + (z1 - z0) * k / 3, 1.0, 0.0))
        for k in range(1, 9):
            b = math.pi / 2 * k / 8
            prof.append((Rp - ep + ep * math.cos(b), G['POD_B'] + ep - ep * math.sin(b), math.cos(b), -math.sin(b)))
        for k in range(1, 4):
            prof.append(((Rp - ep) * (1 - k / 3), G['POD_B'], 0.0, -1.0))
        PP = np.array([[(cxp + r * math.cos(t), r * math.sin(t), z, nr * math.cos(t), nr * math.sin(t), nz) for t in ths]
                       for (r, z, nr, nz) in prof])
        add_island(f'pod_{sname}', 'espalda', side, PP[..., :3].reshape(-1, 3), PP[..., 3:].reshape(-1, 3),
                   np.full(PP.shape[0] * PP.shape[1], 9.0), grid_faces(PP.shape[0], G['NTC_POD'], closed=True, degen_last=True))

        # ---------------- the window frame (marco): rows along the window outline, from its joint with the face down to the sheet
        fr = []
        for i in wc:
            wx, wy = W[i]; nx, ny = Nw[i]
            col = []
            for u in (G['FRAME_W'], 0.5 * (G['FRAME_W'] + G['LIP']), G['LIP']):
                px, py = wx + nx * u, wy + ny * u
                col.append((px, py, float(z_face(np.array(px), np.array(py))), *n_face(np.array(px), np.array(py)), G['FRAME_W'] - u))
            zf = col[-1][2]
            for k in range(1, 7):
                b = math.pi / 2 * k / 6
                u = G['LIP'] - G['LIP'] * math.sin(b); z = zf - G['LIP'] + G['LIP'] * math.cos(b)
                col.append((wx + nx * u, wy + ny * u, z, -nx * math.sin(b), -ny * math.sin(b), math.cos(b), G['FRAME_W'] - u))
            z0 = zf - G['LIP']
            for k in (1, 2):
                col.append((wx, wy, z0 + (G['GLASS_Z'] - z0) * k / 2, -nx, -ny, 0.0, G['FRAME_W']))
            fr.append(col)
        Fr = np.array(fr).transpose(1, 0, 2)
        Ff = np.array(grid_faces(Fr.shape[0], Fr.shape[1]))
        if side > 0:
            Ff = Ff[:, [0, 2, 1]]
        add_island(f'marco_{sname}', 'marco', side, Fr[..., :3].reshape(-1, 3), Fr[..., 3:6].reshape(-1, 3), Fr[..., 6].ravel(), Ff)

        # ---------------- the cup (membrane) and the ring around it (the charge lives on the right one)
        cx = side * A; MJ = G['MEM_J']; RO = G['RING_OUT']
        build_membrane(f'membrana_{sname}', side, cx)
        tho = 2 * math.pi * np.arange(G['NRING']) / G['NRING']
        mem_ring = np.stack([cx + RO * np.cos(tho), RO * np.sin(tho)], 1)      # the face's hole = the ring's outer edge
        build_ring(f'aro_{sname}', side, cx, VAR if side > 0 else 'plain')

        # ---------------- the face (cara): the upper band + a flat CDT patch (holes: the membrane; inner: the window frame)
        band_in = U[0, :, :2]                                  # u = RE_TOP, bottom x=0 → cap → top x=0 (ccw)
        frame_out = Fr[0, :, :2]                               # top x=0 → end → bottom x=0
        if side > 0:
            sTop = segment(band_in[-1], frame_out[0], G['H_CDT'] * 0.7); sBot = segment(frame_out[-1], band_in[0], G['H_CDT'] * 0.7)
            loopF = np.concatenate([band_in, sTop, frame_out, sBot], 0)
        else:
            sBot = segment(band_in[-1], frame_out[-1], G['H_CDT'] * 0.7); sTop = segment(frame_out[0], band_in[0], G['H_CDT'] * 0.7)
            loopF = np.concatenate([band_in, sBot, frame_out[::-1], sTop], 0)
        keepF = lambda x, y, lp=loopF, cx_=cx: pip(np.atleast_1d(x), np.atleast_1d(y), lp) & (np.hypot(np.atleast_1d(x) - cx_, np.atleast_1d(y)) > RO)
        allb = np.concatenate([loopF, mem_ring], 0)
        stF = steiner(keepF, -LH if side < 0 else 0, LH if side > 0 else 0, -RR, RR, G['H_CDT'], allb, G['H_CDT'] * 0.55)
        extra = []
        for dr in (0.018, 0.04, 0.07, 0.11):                       # rings just outside the charge ring
            nn = int(2 * math.pi * (RO + dr) / 0.028)
            for t_ in np.linspace(0, 2 * math.pi, nn, endpoint=False):
                extra.append((cx + (RO + dr) * math.cos(t_), (RO + dr) * math.sin(t_)))
        for dw in (0.02, 0.045, 0.08):                              # rows just outside the window frame
            for (wx_, wy_), (nx_, ny_) in zip(frame_out, Nw[wcols(side)]):
                extra.append((wx_ + nx_ * dw, wy_ + ny_ * dw))
        extra = np.array(extra)
        extra = extra[keepF(extra[:, 0], extra[:, 1])]
        if len(extra):
            dB = np.min(np.hypot(extra[:, 0:1] - allb[None, :, 0], extra[:, 1:2] - allb[None, :, 1]), 1)
            extra = extra[dB > 0.009]
            if len(stF):
                dS = np.min(np.hypot(stF[:, 0:1] - extra[None, :, 0], stF[:, 1:2] - extra[None, :, 1]), 1)
                stF = stF[dS > 0.02]
            stF = np.concatenate([stF, extra], 0)
        Pf, Nf, Ff2, nbF = cdt_region([loopF], [mem_ring], stF, z_face, n_face, keepF)
        Pu_ = U[..., :3].reshape(-1, 3); Nu_ = U[..., 3:].reshape(-1, 3)
        Fu_ = grid_faces(U.shape[0], nc)
        # the CDT's boundary: band row 0 (shared), segments (new), the frame's outer row (new, same positions as the
        # frame's row 0: separate island), the membrane ring (new: the membrane is its own island)
        remap = np.zeros(len(Pf), dtype=np.int64); extraP, extraN = [], []
        nxt = len(Pu_)
        for i in range(len(Pf)):
            if i < nc:
                remap[i] = i                                       # band row 0
            else:
                remap[i] = nxt; nxt += 1; extraP.append(Pf[i]); extraN.append(Nf[i])
        Pcara = np.concatenate([Pu_, np.array(extraP)], 0); Ncara = np.concatenate([Nu_, np.array(extraN)], 0)
        # distance to the nearest joint (unsigned): the inclined joint on the side, the membrane's ring, the frame's edge
        jd = np.minimum(np.abs(Pcara[:, 2] - joint_z(Pcara[:, 0], Pcara[:, 1])),
                        np.minimum(np.abs(np.hypot(Pcara[:, 0] - cx, Pcara[:, 1]) - RO),
                                   np.abs(win_dist(Pcara[:, 0], Pcara[:, 1]) - G['FRAME_W'])))
        Fcara = Fu_ + remap[Ff2].tolist()
        add_island(f'cara_{sname}', 'cara', side, Pcara, Ncara, jd, Fcara)

    # ---------------- the sheet (lámina): the whole window at GLASS_Z
    keepL = lambda x, y: pip(np.atleast_1d(x), np.atleast_1d(y), W)
    stL = steiner(keepL, -LH, LH, -RR, RR, G['H_CDT'] * 1.6, W, G['H_CDT'] * 0.8)
    PL, NL, FL, _ = cdt_region([W], [], stL, lambda x, y: np.full(np.shape(x), G['GLASS_Z']),
                               lambda x, y: np.tile([0.0, 0.0, 1.0], (len(np.atleast_1d(x)), 1)), keepL)
    add_island('lamina', 'lamina', 0, PL, NL, np.full(len(PL), 9.0), FL)



def bake_ao():
    # ---------------------------------------------------------------- baked occlusion (no lights in the Obra)
    allP, allF, base = [], [], 0
    for isl in ISL:
        if isl['piece'] in ('lamina', 'segmento'):
            continue
        allP.append(isl['P']); allF.append(isl['F'] + base); base += len(isl['P'])
    AP = np.concatenate(allP, 0); AF = np.concatenate(allF, 0)
    bvh = BVHTree.FromPolygons([Vector(p) for p in AP], [tuple(map(int, f)) for f in AF], epsilon=0.0)
    NR = G['AO_RAYS']; gold = math.pi * (3 - math.sqrt(5))
    dirs = []
    for i in range(NR):                                  # cosine-weighted hemisphere (Fibonacci)
        r = math.sqrt((i + 0.5) / NR); th = gold * i
        dirs.append((r * math.cos(th), r * math.sin(th), math.sqrt(max(0.0, 1 - r * r))))
    dirs = np.array(dirs)
    md = G['AO_DIST']
    for isl in ISL:
        P, N = isl['P'], isl['N']
        ao = np.ones(len(P))
        if isl['piece'] != 'lamina':
            for vi in range(len(P)):
                n = N[vi]
                t1 = np.cross(n, [0.0, 0.0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0.0, 0.0]); t1 /= np.linalg.norm(t1)
                t2 = np.cross(n, t1)
                o = Vector(P[vi] + n * 2e-4)
                occ = 0.0
                DV = dirs[:, 0:1] * t1 + dirs[:, 1:2] * t2 + dirs[:, 2:3] * n
                for dv in DV.tolist():
                    hit = bvh.ray_cast(o, Vector(dv), md)
                    if hit[0] is not None:
                        occ += (1 - hit[3] / md) ** 2
                ao[vi] = 1 - occ / NR
        # a light smoothing over the mesh (removes the ray noise; keeps the shapes)
        F = isl['F']
        for _ in range(G['AO_SMOOTH']):
            acc = np.zeros(len(P)); cnt = np.zeros(len(P))
            for a_, b_ in ((0, 1), (1, 2), (2, 0)):
                np.add.at(acc, F[:, a_], ao[F[:, b_]]); np.add.at(cnt, F[:, a_], 1)
                np.add.at(acc, F[:, b_], ao[F[:, a_]]); np.add.at(cnt, F[:, b_], 1)
            m = cnt > 0
            ao[m] = 0.5 * ao[m] + 0.5 * acc[m] / cnt[m]
        isl['ao'] = ao
    # vertices shared by two islands (seams) take the same value
    keyd = {}
    for ii, isl in enumerate(ISL):
        for vi, p in enumerate(np.round(isl['P'], 5)):
            keyd.setdefault((p[0], p[1], p[2]), []).append((ii, vi))
    for lst in keyd.values():
        if len(lst) > 1:
            m = np.mean([ISL[a]['ao'][b] for a, b in lst])
            for a, b in lst:
                ISL[a]['ao'][b] = m



def write_out(tag, VAR, T0):
    # ---------------------------------------------------------------- write (web lab): cm, 12 floats / vertex
    os.makedirs(OUT, exist_ok=True)
    vbuf, ibuf, meta, vb, ib = [], [], [], 0, 0
    for isl in ISL:
        P = isl['P'] * RC; n = len(P)
        arr = np.zeros((n, 12), np.float32)
        arr[:, 0:3] = P; arr[:, 3:6] = isl['N']; arr[:, 6] = isl['ao']; arr[:, 7] = PIECES.index(isl['piece'])
        arr[:, 8] = isl['jd'] * RC; arr[:, 9] = isl['gu']; arr[:, 10] = isl['gv']
        arr[:, 11] = np.where(isl['gv'] > 1.5, isl['lm'] * RC, isl['lm'])        # light: mask (A, B) or line distance cm (C)
        vbuf.append(arr); ibuf.append((isl['F'] + vb).astype(np.uint32))
        meta.append(dict(name=isl['name'], piece=isl['piece'], side=isl['side'], v0=vb, nv=n, i0=ib, ni=int(isl['F'].size)))
        vb += n; ib += int(isl['F'].size)
    V = np.concatenate(vbuf, 0); I = np.concatenate(ibuf, 0)
    with open(os.path.join(OUT, tag + '.bin'), 'wb') as f:
        f.write(V.tobytes()); f.write(I.tobytes())
    hud = MODE['m'] == 'hud'
    info = dict(version='hud4 2026-11-23', mode=MODE['m'], variant=VAR, stages=[s[0] for s in STAGES], rc_cm=RC, nv=int(vb), ni=int(ib), stride=12, pieces=PIECES, islands=meta,
                tris=int(ib // 3), G=G, box_cm=[round(float(x), 2) for x in (V[:, :3].max(0) - V[:, :3].min(0))],
                ameba=dict(center_cm=[(A if hud else 0.0) * RC, 0, G['ZC'] * RC], r_cm=0.72 * RC),
                sister=dict(center_cm=[-A * RC, 0, G['ZC'] * RC], r_cm=0.72 * RC) if hud else None)
    json.dump(info, open(os.path.join(OUT, tag + '.json'), 'w', encoding='utf-8'), indent=1)
    REP[tag] = (dict(ok=True, tris=info['tris'], verts=int(vb), box_cm=info['box_cm'], s=round(time.time() - T0, 1),
                    per_piece={p: sum(m['ni'] // 3 for m in meta if m['piece'] == p) for p in PIECES},
                    ao_min=round(float(min(isl['ao'].min() for isl in ISL)), 3)))


if __name__ == '__main__':
  try:
    for job in JOBS:
        m, VAR = job.split(':')
        ISL.clear(); MODE['m'] = m
        T0 = time.time()
        if m == 'hud':
            build_hud(VAR)
        else:
            build_container(VAR)
        bake_ao()
        write_out(f'{m}_{VAR}', VAR, T0)
  except BaseException:
    REP['error'] = traceback.format_exc()
  print('REPORT', json.dumps(REP, ensure_ascii=False)[:4000])
