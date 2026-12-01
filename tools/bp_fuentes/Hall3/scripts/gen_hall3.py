# gen_hall3.py — the Hall "Bowl" (approved by Beltrán 2026-11-23 in web/hall-lab, version B) and the new portal,
# READY TO IMPORT (Quest 3) in ParaImportar/Hall3 and ParaImportar/Portal2.
#   blender -b --factory-startup -P gen_hall3.py -- <hall3_export.json> <web/hall-lab dir> <dst Hall3> <dst Portal2>
# The geometry is the lab's (exported by __hall.exportPackage()): the room's profile, its rings and plates, the
# entrance, the portal (already split into its moving groups). Everything is UNLIT: the lab's shading is baked per
# vertex into UV channels (exact floats, like the HUD3), the joints are thin strips of geometry.
# 🔴 CENTIMETERS: the scene is in cm (unit scale 0.01) and every coordinate is written in cm (FBX unit = 1 cm).
import bpy, sys, os, math, json, time, traceback
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(CS, 'QuestExport'))
import quest_export as Q

argv = sys.argv[sys.argv.index('--') + 1:]
EXF, LAB, DH, DP = [os.path.abspath(a) for a in argv[:4]]
os.makedirs(DH, exist_ok=True); os.makedirs(DP, exist_ok=True)
EX = json.load(open(EXF, encoding='utf-8'))
P, PP = EX['P'], EX['PP']
RM = EX['room']; OC = RM['oc']
TAU = 2 * math.pi
CM = 100.0
REP = {}


def lin(c):
    return np.array(c[:3], float)


def L2B(p):
    """lab (x, y up, z toward the entrance), m  ->  Blender (x, -z, y), cm"""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1) * CM


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hash12(x, y):
    p3 = np.stack([x, y, x], -1).astype(np.float64) * 0.1031
    p3 = p3 - np.floor(p3)
    p3 = p3 + np.sum(p3 * (p3[..., [1, 2, 0]] + 33.33), -1, keepdims=True)
    v = (p3[..., 0] + p3[..., 1]) * p3[..., 2]
    return v - np.floor(v)


TINT = lin(P['shadeTint'])


def shade(base, k, kmax=1.0):
    k = np.clip(np.asarray(k, float), 0, kmax)
    base = np.asarray(base, float)
    return base * (TINT + (1 - TINT) * k[..., None])


def room_light(p, n, ao):
    """the oculus light (shaders.js roomLight), p and n in lab meters"""
    c = np.array([0.0, OC['top'], 0.0])
    d = c - p
    L = np.linalg.norm(d, axis=-1)
    cosn = np.maximum(np.sum(n * d, -1) / np.maximum(L, 1e-6), 0)
    rI = OC['rIn']
    f = rI * rI / (L * L + rI * rI)
    e = P['amb'] + P['skyGain'] * cosn * f * 3
    return e * (1 + (np.asarray(ao, float) - 1) * P['aoStr']) * ((1 - P['hemiStr']) + P['hemiStr'] * (0.5 + 0.5 * n[..., 1]))


PIECE_COL = {0: lin(P['cFloor']), 1: lin(P['cWall']), 2: lin(P['cVault']), 3: lin(P['cRim']), 4: lin(P['cReveal']), 8: lin(P['cSetIn'])}
RINGS = np.array(RM['rings'], float)
RINGN = np.array(RM['ringN'], float)
RSKIP = RM['ringSkip']


def band_of(s):
    return int(np.sum(RINGS <= s + 1e-9))


def room_color(p, n, piece, ao, s, theta=None):
    """the room's color at points (arrays): p, n (N,3), piece (N), ao (N), s (N); plate variation per (band, plate)"""
    p = np.asarray(p, float); n = np.asarray(n, float)
    piece = np.asarray(piece, int); ao = np.asarray(ao, float); s = np.asarray(s, float)
    base = np.stack([PIECE_COL.get(int(k), PIECE_COL[1]) for k in piece])
    th = np.arctan2(p[:, 0], p[:, 2]) if theta is None else theta
    ri = np.array([np.sum(RINGS <= x + 1e-9) for x in s], float)
    Nb = np.array([RINGN[int(i)] if int(i) < len(RINGN) else 0 for i in ri])
    cell = np.floor(th / TAU * np.maximum(Nb, 1) + 0.5)
    var = 1 + P['plateVar'] * (hash12(cell, ri) - 0.5) * 2
    base = base * np.where(piece <= 2, var, 1.0)[:, None]
    k = room_light(p, n, ao)
    c = shade(base, k, 1.15)
    r = np.hypot(p[:, 0], p[:, 2])
    fl = piece == 0
    pool = P['pool'] * np.exp(-(r / (OC['rIn'] * 1.15)) ** 2)
    c = np.where(fl[:, None], c + (lin(P['cFloor']) * 1.08 - c) * pool[:, None], c)
    c = np.where(fl[:, None], c * (1 - P['baseShadow'] * (1 - smoothstep(1.05, 2.1, r)))[:, None], c)
    return c, k


# ------------------------------------------------------------------------------------------------ mesh helpers
class MB:
    """a mesh being built: lab positions (m), colors (linear), an extra float (glow mask), bone, faces"""

    def __init__(self):
        self.P, self.C, self.X, self.G, self.F, self.N = [], [], [], [], [], []
        self.n = 0

    def add(self, P_, C_, F_, X_=None, G_=None, N_=None):
        P_ = np.asarray(P_, float); m = len(P_)
        F0 = np.asarray(F_, int).reshape(-1, 3)
        if N_ is not None and len(F0):                     # every triangle faces its intended normal (one-sided in Unreal)
            N_ = np.asarray(N_, float).reshape(-1, 3)
            g = np.cross(P_[F0[:, 1]] - P_[F0[:, 0]], P_[F0[:, 2]] - P_[F0[:, 0]])
            w = N_[F0[:, 0]] + N_[F0[:, 1]] + N_[F0[:, 2]]
            flip = np.sum(g * w, 1) < 0
            F0 = F0.copy(); F0[flip] = F0[flip][:, [0, 2, 1]]
        F_ = F0
        self.P.append(P_); self.C.append(np.asarray(C_, float))
        self.X.append(np.zeros(m) if X_ is None else np.broadcast_to(np.asarray(X_, float), (m,)).copy())
        self.G.append(np.zeros(m, int) if G_ is None else np.broadcast_to(np.asarray(G_, int), (m,)).copy())
        F_ = np.asarray(F_, int).reshape(-1, 3) + self.n
        self.F.append(F_); self.n += m

    def grid(self, Pg, Cg, Xg=None, Gg=None, Ng=None):
        """Pg: (rows, cols, 3) -> quads as two triangles (degenerate ones dropped)"""
        R_, C_ = Pg.shape[:2]
        idx = np.arange(R_ * C_).reshape(R_, C_)
        a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]
        F = np.concatenate([np.stack([a, c, b], -1).reshape(-1, 3), np.stack([b, c, d], -1).reshape(-1, 3)])
        flat = Pg.reshape(-1, 3)
        A = np.linalg.norm(np.cross(flat[F[:, 1]] - flat[F[:, 0]], flat[F[:, 2]] - flat[F[:, 0]]), axis=1)
        F = F[A > 1e-10]
        self.add(flat, Cg.reshape(-1, 3), F, None if Xg is None else np.asarray(Xg).reshape(-1), None if Gg is None else np.asarray(Gg).reshape(-1),
                 None if Ng is None else np.broadcast_to(np.asarray(Ng, float), Pg.shape).reshape(-1, 3))

    def arrays(self):
        return (np.concatenate(self.P), np.concatenate(self.C), np.concatenate(self.X), np.concatenate(self.G), np.concatenate(self.F))


def make_object(name, mb, extra_name='Extra'):
    """Blender mesh: positions in cm (Blender axes), UV0 planar, UV1 = (R, G), UV2 = (B, extra) — V stored as 1 - v
    (Unreal flips V on import, so the material reads the values themselves) — plus a float color attribute for the
    previews (not exported)."""
    Pl, C, X, G, F = mb.arrays()
    Pb = L2B(Pl)
    me = bpy.data.meshes.new(name)
    me.from_pydata(Pb.tolist(), [], F.tolist()); me.update()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    lo = Pb.min(0)
    chans = [('UV0', (Pb[:, 0] - lo[0]) / 1000.0, (Pb[:, 1] - lo[1]) / 1000.0),
             ('Color_RG', C[:, 0], 1 - C[:, 1]),
             ('Color_B_' + extra_name, C[:, 2], 1 - X)]
    for nm, u, v in chans:
        L = me.uv_layers.new(name=nm)
        L.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32)[lv].ravel())
    ca = me.color_attributes.new('Preview', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.concatenate([np.clip(C, 0, 4), np.ones((len(C), 1))], 1).astype(np.float32).ravel())
    ob = Q.link(bpy.data.objects.new(name, me))
    return ob, G


# ------------------------------------------------------------------------------------------------ the room profile
STRIPS = []
for st in RM['strips']:
    a = np.array(st, float)                       # r, y, piece, ao, s
    if len(a) < 2:
        continue
    t = np.zeros((len(a), 2))
    for i in range(len(a)):
        p0, p1 = a[max(0, i - 1)], a[min(len(a) - 1, i + 1)]
        d = np.array([p1[0] - p0[0], p1[1] - p0[1]]); d /= max(np.linalg.norm(d), 1e-9)
        t[i] = d
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)        # the room is on the left of the traversal
    STRIPS.append(dict(a=a, t=t, n=nrm))


def strip_split(S):
    """split a strip at the ring positions inside it -> list of (rows) where rows = array [r, y, piece, ao, s, tr, ty, nr, ny]"""
    a, t, n = S['a'], S['t'], S['n']
    rows = np.concatenate([a, t, n], 1)
    out, cur = [], [rows[0]]
    for i in range(1, len(rows)):
        s0, s1 = rows[i - 1][4], rows[i][4]
        for rk in RINGS:
            if s0 + 1e-6 < rk < s1 - 1e-6:
                f = (rk - s0) / (s1 - s0)
                m = rows[i - 1] + (rows[i] - rows[i - 1]) * f
                m[2] = rows[i - 1][2]
                nn = m[7:9] / max(np.linalg.norm(m[7:9]), 1e-9); m[7:9] = nn
                cur.append(m); out.append(np.array(cur)); cur = [m.copy()]
        cur.append(rows[i])
        if i < len(rows) - 1 and np.any(np.abs(RINGS - rows[i][4]) < 1e-6):      # a ring right on a point
            out.append(np.array(cur)); cur = [rows[i].copy()]
    out.append(np.array(cur))
    return [o for o in out if len(o) >= 2 and o[-1][4] - o[0][4] > 1e-6]


def profile_at(s, prefer_end=True):
    """a point of the profile at arc length s (the first strip that contains it)"""
    for S in STRIPS:
        a = S['a']
        if a[0, 4] - 1e-6 <= s <= a[-1, 4] + 1e-6:
            i = int(np.clip(np.searchsorted(a[:, 4], s) , 1, len(a) - 1))
            f = (s - a[i - 1, 4]) / max(a[i, 4] - a[i - 1, 4], 1e-9)
            r = a[i - 1, 0] + (a[i, 0] - a[i - 1, 0]) * f; y = a[i - 1, 1] + (a[i, 1] - a[i - 1, 1]) * f
            tt = S['t'][i - 1] + (S['t'][i] - S['t'][i - 1]) * f; tt /= np.linalg.norm(tt)
            return dict(r=r, y=y, t=tt, n=np.array([-tt[1], tt[0]]), piece=int(a[i - 1, 2]), ao=a[i - 1, 3] + (a[i, 3] - a[i - 1, 3]) * f)
    return None


def radius_at(y):
    """the outermost wall radius at height y (the door's reveal and ring follow the surface), with its normal"""
    best = None
    for S in STRIPS:
        a = S['a']
        for i in range(len(a) - 1):
            p, q = a[i], a[i + 1]
            if p[2] in (0, 3, 9) or q[2] in (3, 9):
                continue
            lo, hi = min(p[1], q[1]), max(p[1], q[1])
            if hi - lo < 1e-4 or y < lo - 1e-6 or y > hi + 1e-6:
                continue
            f = (y - p[1]) / (q[1] - p[1])
            r = p[0] + (q[0] - p[0]) * f
            nn = S['n'][i] + (S['n'][i + 1] - S['n'][i]) * f; nn /= np.linalg.norm(nn)
            if r > P['roomR'] * 0.6 and (best is None or r > best[0]):
                best = (r, nn)
    return best if best else (P['roomR'], np.array([-1.0, 0.0]))


def d_door(p):
    r = np.hypot(p[..., 0], p[..., 2]); th = np.arctan2(p[..., 0], p[..., 2])
    ds = r * th; dv = p[..., 1] - P['doorY']
    return np.sqrt(ds * ds + dv * dv) - P['doorR']


# ------------------------------------------------------------------------------------------------ the room
def build_room():
    mb = MB()
    plates = 0
    for S in STRIPS:
        for rows in strip_split(S):
            smid = 0.5 * (rows[0][4] + rows[-1][4])
            bi = band_of(smid)
            Nb = int(RINGN[bi]) if bi < len(RINGN) else 0
            if Nb > 1:
                ranges = [((j - 0.5) * TAU / Nb, (j + 0.5) * TAU / Nb) for j in range(Nb)]
            else:
                ranges = [(0.0, TAU)]
            rmax = max(rows[:, 0].max(), 0.05)
            for (t0, t1) in ranges:
                nc = max(3, int(math.ceil(rmax * (t1 - t0) / 0.22)))
                th = np.linspace(t0, t1, nc + 1)
                r, y = rows[:, 0][:, None], rows[:, 1][:, None]
                sn, cs = np.sin(th)[None, :], np.cos(th)[None, :]
                Pg = np.stack([r * sn + 0 * cs, y + 0 * sn, r * cs + 0 * sn], -1)
                Ng = np.stack([rows[:, 7][:, None] * sn, rows[:, 8][:, None] + 0 * sn, rows[:, 7][:, None] * cs], -1)
                pc = np.broadcast_to(rows[:, 2][:, None], Pg.shape[:2]).reshape(-1)
                ao = np.broadcast_to(rows[:, 3][:, None], Pg.shape[:2]).reshape(-1)
                s = np.broadcast_to(rows[:, 4][:, None], Pg.shape[:2]).reshape(-1)
                tc = 0.5 * (t0 + t1); tc = tc - TAU if tc > math.pi else tc
                thv = np.full(len(s), tc if Nb > 1 else 0.0)
                C, _ = room_color(Pg.reshape(-1, 3), Ng.reshape(-1, 3), pc, ao, np.full(len(s), smid), thv)
                mb.grid(Pg, C.reshape(Pg.shape), None, None, Ng)
                plates += 1
    REP['room_patches'] = plates
    return mb


def joint_color(p, n, piece, ao, s):
    c, k = room_color(p, n, piece, ao, s)
    gapC = shade(np.broadcast_to(lin(P['cSetIn']), c.shape), k * 0.92)
    c = c + (gapC - c) * (P['gapFill'] * 0.5)
    return c + (lin(P['cJoint']) - c) * P['jointStr']


W_J = 0.005      # joint strip half width (m): the lab's two lines and the gap between plates read as one 1 cm line
OFF = 0.003      # lifted off the surface (m)


def strip_mesh(mb, Pc, Nc, Wc, piece, ao, s, keep):
    """a thin strip along the polyline Pc (n,3) with normals Nc and side directions Wc; drops pieces where keep is False"""
    A = Pc + Nc * OFF - Wc * W_J
    B = Pc + Nc * OFF + Wc * W_J
    C = joint_color(Pc, Nc, piece, ao, s)
    runs, cur = [], []
    for i in range(len(Pc)):
        if keep[i]:
            cur.append(i)
        else:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
    if len(cur) > 1:
        runs.append(cur)
    for run in runs:
        idx = np.array(run)
        Pg = np.stack([A[idx], B[idx]], 1)
        Cg = np.stack([C[idx], C[idx]], 1)
        mb.grid(Pg, Cg, None, None, np.stack([Nc[idx], Nc[idx]], 1))


def build_joints():
    mb = MB()
    margin = P['doorMargin']
    nlines = 0
    # rings: every ring that borders a band with plates
    for k, rk in enumerate(RINGS):
        nb_lo = RINGN[k] if k < len(RINGN) else 0
        nb_hi = RINGN[k + 1] if k + 1 < len(RINGN) else 0
        if nb_lo <= 0 and nb_hi <= 0:
            continue
        pa = profile_at(rk)
        if pa is None:
            continue
        n_ = max(64, int(math.ceil(TAU * pa['r'] / 0.08)))
        th = np.linspace(0, TAU, n_ + 1)
        Pc = np.stack([pa['r'] * np.sin(th), np.full_like(th, pa['y']), pa['r'] * np.cos(th)], 1)
        Nc = np.stack([pa['n'][0] * np.sin(th), np.full_like(th, pa['n'][1]), pa['n'][0] * np.cos(th)], 1)
        Wc = np.stack([pa['t'][0] * np.sin(th), np.full_like(th, pa['t'][1]), pa['t'][0] * np.cos(th)], 1)
        keep = ~((d_door(Pc) < margin) & (Pc[:, 2] > 0) & (pa['piece'] != 0))
        strip_mesh(mb, Pc, Nc, Wc, np.full(len(th), pa['piece']), np.full(len(th), pa['ao']), np.full(len(th), rk + 1e-4), keep)
        nlines += 1
    # meridians: between the plates of each band
    for S in STRIPS:
        for rows in strip_split(S):
            smid = 0.5 * (rows[0][4] + rows[-1][4])
            bi = band_of(smid)
            Nb = int(RINGN[bi]) if bi < len(RINGN) else 0
            if Nb <= 1:
                continue
            # resample the profile part densely (every 8 cm) so the strip follows the curve
            ss = np.linspace(rows[0][4], rows[-1][4], max(2, int(math.ceil((rows[-1][4] - rows[0][4]) / 0.08)) + 1))
            pts = [profile_at(x) for x in ss]
            for j in range(Nb):
                tj = (j + 0.5) * TAU / Nb
                sn, cs = math.sin(tj), math.cos(tj)
                Pc = np.array([[q['r'] * sn, q['y'], q['r'] * cs] for q in pts])
                Nc = np.array([[q['n'][0] * sn, q['n'][1], q['n'][0] * cs] for q in pts])
                Wc = np.tile([cs, 0.0, -sn], (len(pts), 1))
                pcs = np.array([q['piece'] for q in pts]); aos = np.array([q['ao'] for q in pts])
                keep = ~((d_door(Pc) < margin) & (Pc[:, 2] > 0) & (pcs != 0))
                strip_mesh(mb, Pc, Nc, Wc, pcs, aos, np.full(len(ss), smid), keep)
                nlines += 1
    # the ring around the door (it closes the free band)
    rho = P['doorR'] + margin
    phi = np.linspace(0, TAU, 361)
    Pc, Nc, ok = [], [], []
    for f in phi:
        ds, y = rho * math.cos(f), P['doorY'] + rho * math.sin(f)
        if y < P['benchH'] + 0.03:
            Pc.append([0, 0, 0]); Nc.append([0, 1, 0]); ok.append(False); continue
        r, nn = radius_at(y)
        th = ds / r
        Pc.append([r * math.sin(th), y, r * math.cos(th)]); Nc.append([nn[0] * math.sin(th), nn[1], nn[0] * math.cos(th)]); ok.append(True)
    Pc, Nc, ok = np.array(Pc), np.array(Nc), np.array(ok)
    T = np.gradient(Pc, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    Wc = np.cross(Nc, T); Wc /= np.maximum(np.linalg.norm(Wc, axis=1, keepdims=True), 1e-9)
    pr = profile_at(10.0)
    strip_mesh(mb, Pc, Nc, Wc, np.full(len(phi), 1), np.ones(len(phi)), np.full(len(phi), 8.0), ok)
    REP['joint_lines'] = nlines + 1
    return mb


def build_reveal_and_sky():
    mb = MB()
    DR, DY = P['doorR'], P['doorY']
    nphi = 160
    phi = np.linspace(0, TAU, nphi + 1)
    zin = []
    for f in phi:
        x, y = DR * math.cos(f), DY + DR * math.sin(f)
        r, _ = radius_at(y)
        zin.append(math.sqrt(max(r * r - x * x, 0)) - 0.004)
    zin = np.array(zin); zout = P['roomR'] + 0.35
    rowsN = 6
    Pg = np.zeros((rowsN, nphi + 1, 3)); Ng = np.zeros_like(Pg)
    for i in range(rowsN):
        z = zin + (zout - zin) * i / (rowsN - 1)
        Pg[i] = np.stack([DR * np.cos(phi), DY + DR * np.sin(phi), z], 1)
        Ng[i] = np.stack([-np.cos(phi), -np.sin(phi), np.zeros_like(phi)], 1)
    k = room_light(Pg.reshape(-1, 3), Ng.reshape(-1, 3), np.full(Pg.shape[0] * Pg.shape[1], 0.8))
    C = shade(np.broadcast_to(lin(P['cReveal']), (len(k), 3)), k, 1.15)
    mb.grid(Pg, C.reshape(Pg.shape), None, None, Ng)
    # the sky inside the rim
    ns = 96
    a = np.linspace(0, TAU, ns + 1)
    Pg = np.stack([np.stack([np.zeros_like(a), np.full_like(a, OC['top']), np.zeros_like(a)], 1),
                   np.stack([OC['rIn'] * np.cos(a), np.full_like(a, OC['top']), OC['rIn'] * np.sin(a)], 1)], 0)
    mb.grid(Pg, np.broadcast_to(lin(P['cSky']), Pg.shape).copy(), None, None, np.array([0, -1.0, 0]))
    return mb


def build_beam():
    """the beam's holder: an open cylinder (normals out); UV2.x (extra) = f, 0 at the top → 1 on the floor"""
    mb = MB()
    Rc, top = OC['Rc'], OC['top']
    a = np.linspace(0, TAU, 97)
    rows = 9
    Pg = np.zeros((rows, len(a), 3)); X = np.zeros((rows, len(a)))
    for i in range(rows):
        f = i / (rows - 1)
        Pg[i] = np.stack([Rc * np.cos(a), np.full_like(a, top * (1 - f)), Rc * np.sin(a)], 1); X[i] = f
    Nb_ = Pg.copy(); Nb_[..., 1] = 0; Nb_ /= np.maximum(np.linalg.norm(Nb_, axis=-1, keepdims=True), 1e-9)
    mb.grid(Pg, np.broadcast_to(lin(P['cBeam']), Pg.shape).copy(), X, None, Nb_)
    return mb


# ------------------------------------------------------------------------------------------------ the base
def build_base():
    info = json.load(open(os.path.join(LAB, 'base.json'), encoding='utf-8'))
    raw = open(os.path.join(LAB, 'base.bin'), 'rb').read()
    V = np.frombuffer(raw, dtype=np.float32, count=info['nv'] * 6).reshape(-1, 6).astype(float)
    I = np.frombuffer(raw, dtype=np.uint32, offset=info['nv'] * 24, count=info['ni']).reshape(-1, 3)
    p, n = V[:, :3], V[:, 3:]
    key = np.array([-0.4, 0.8, 0.45]); key /= np.linalg.norm(key)
    kb = room_light(p, n, np.ones(len(p))) * (0.92 + 0.08 * (n @ key))
    C = shade(np.broadcast_to(lin(P['cBase']), (len(p), 3)), kb, 1.0)
    mb = MB(); mb.add(p, C, I, None, None, n)
    return mb


# ------------------------------------------------------------------------------------------------ the entrance
EF = EX['entFrame']
KEYX = np.array([-0.45, 0.65, 0.6]); KEYX /= np.linalg.norm(KEYX)


def ext_color(p, n, pe, jd):
    ext = 0.6 + P['extKey'] * np.maximum(n @ KEYX, 0) + 0.12 * n[:, 1]
    cols = [lin(PP['cCara']), lin(PP['cCanto']), lin(PP['cEspalda'])]
    b = np.stack([cols[min(int(e), 2)] for e in pe])
    th = (pe == 3)
    if th.any():
        g = smoothstep(0.1, 0.9, jd[th])[:, None]
        b[th] = lin(PP['cGarganta']) + (lin(P['cGlass']) * 1.05 - lin(PP['cGarganta'])) * g
    c = shade(b, ext)
    ex, ey = p[:, 0], p[:, 1] - EF['cy']
    eR = np.hypot(ex, ey)
    face = (pe == 0) & (p[:, 2] > EF['zF'] - 0.002)
    fac = (0.97 + 0.05 * np.clip(ey / EF['Rp'], -1, 1)) * (1 - 0.08 * (1 - smoothstep(EF['DR'] + 0.05, EF['DR'] + 0.4, eR)))
    c = np.where(face[:, None], c * fac[:, None], c)
    return c


def build_entrance():
    E = EX['entrance']
    d = np.array(E['data'], float).reshape(-1, 12); I = np.array(E['idx'], int).reshape(-1, 3)
    pe = d[:, 7] - 30
    keepV = pe < 3.5                                       # the ground is rebuilt denser (below)
    keepF = keepV[I].all(1)
    remap = -np.ones(len(d), int); remap[keepV] = np.arange(keepV.sum())
    d2, I2 = d[keepV], remap[I[keepF]]
    p, n = d2[:, :3], d2[:, 3:6]
    C = ext_color(p, n, d2[:, 7] - 30, d2[:, 8])
    mb = MB(); mb.add(p, C, I2, None, None, n)
    # joints on the face: the ring (right half), the pieces' cuts, the side joint
    jc = lin(PP['cJunta'])
    zF, DR, Rp, cy = EF['zF'], EF['DR'], EF['Rp'], EF['cy']

    def face_strip(Pc, Wc, mix):
        Nc = np.tile([0, 0, 1.0], (len(Pc), 1))
        c = ext_color(Pc, Nc, np.zeros(len(Pc)), np.zeros(len(Pc)))
        c = c + (jc - c) * mix
        A = Pc + Nc * 0.0015 - Wc * 0.003; B = Pc + Nc * 0.0015 + Wc * 0.003
        mb.grid(np.stack([A, B], 1), np.stack([c, c], 1), None, None, np.stack([Nc, Nc], 1))
    a = np.linspace(-math.pi / 2, math.pi / 2, 181)          # the ring joint (inside the pill, on its right)
    Pc = np.stack([Rp * np.cos(a), cy + Rp * np.sin(a), np.full_like(a, zF)], 1)
    Wc = np.stack([np.cos(a), np.sin(a), np.zeros_like(a)], 1)
    face_strip(Pc, Wc, 0.55)
    N = max(1, int(round(P['entPieces'])))
    for k in range(N):                                        # the cuts between the ring's pieces
        t = (k - 0.25) * TAU / N
        rr = np.linspace(DR + 0.05, Rp, 12)
        Pc = np.stack([rr * math.cos(t), cy + rr * math.sin(t), np.full_like(rr, zF)], 1)
        Wc = np.tile([-math.sin(t), math.cos(t), 0.0], (len(rr), 1))
        if math.cos(t) > 0 and (Rp * math.cos(t)) > 0:
            pass
        face_strip(Pc, Wc, 0.55)
    # the side joint all around the rim (z = zF - 0.12), on the outer side
    L_ = EF['L']; pts, nrm = [], []
    for (cx, a0, a1) in ((L_, -math.pi / 2, math.pi / 2), (0.0, math.pi / 2, 1.5 * math.pi)):
        aa = np.linspace(a0, a1, 121)
        pts.append(np.stack([cx + Rp * np.cos(aa), cy + Rp * np.sin(aa), np.full_like(aa, zF - 0.12)], 1))
        nrm.append(np.stack([np.cos(aa), np.sin(aa), np.zeros_like(aa)], 1))
    for (y_, sgn) in ((cy + Rp, 1), (cy - Rp, -1)):
        xx = np.linspace(0, L_, 60)
        pts.append(np.stack([xx, np.full_like(xx, y_), np.full_like(xx, zF - 0.12)], 1))
        nrm.append(np.tile([0, sgn, 0.0], (len(xx), 1)))
    for Pc, Nc in zip(pts, nrm):
        c = ext_color(Pc, Nc, np.zeros(len(Pc)), np.zeros(len(Pc)))
        c = c + (jc - c) * 0.6
        W = np.tile([0, 0, 1.0], (len(Pc), 1))
        A = Pc + Nc * 0.0015 - W * 0.0025; B = Pc + Nc * 0.0015 + W * 0.0025
        mb.grid(np.stack([A, B], 1), np.stack([c, c], 1), None, None, np.stack([Nc, Nc], 1))
    return mb


def build_ground():
    """the ground outside: the color of the void, with the door's pool of light (fades before the building)"""
    zF, L_ = EF['zF'], EF['L']
    cx, cz = L_ * 0.25, zF + 4.0
    n_ = 60
    xs = np.linspace(cx - 13, cx + 13, n_); zs = np.linspace(zF - 1.5, zF + 18, n_)
    X_, Z_ = np.meshgrid(xs, zs, indexing='ij')
    Pg = np.stack([X_, np.full_like(X_, -0.003), Z_], -1)
    dz = Z_ - (zF + 1.7)
    pool = np.exp(-(X_ * X_ * 0.7 + dz * dz * 0.45) / (P['poolSpread'] ** 2))
    front = smoothstep(zF - 0.2, zF + 1.4, Z_)
    C = lin(P['cGround']) + lin(P['cGlass']) * (P['poolI'] * pool * front)[..., None]
    mb = MB(); mb.grid(Pg, C, None, None, np.array([0, 1.0, 0]))
    return mb


def build_leaf():
    """the door's frosted leaf, centered on its own origin (it slides along +X)"""
    R_ = P['doorR'] + 0.06
    a = np.linspace(0, TAU, 129)
    rows = 6
    Pg = np.zeros((rows, len(a), 3)); C = np.zeros_like(Pg)
    for i in range(rows):
        f = i / (rows - 1)
        Pg[i] = np.stack([R_ * f * np.cos(a), R_ * f * np.sin(a), np.zeros_like(a)], 1)
        C[i] = lin(P['cGlass']) * (0.93 + 0.07 * (1 - f * f))
    mb = MB(); mb.grid(Pg, C, None, None, np.array([0, 0, 1.0]))
    return mb


def build_title(face_ob_name='SM_Hall3_Entrada_SC'):
    """the title with Microgramma, as flat geometry on the face; its color = the face's color mixed with the ink"""
    fdir = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts', 'microgrammanormal.ttf')
    font = bpy.data.fonts.load(fdir, check_existing=True)
    capH = P['titleSize']
    titleH = capH / 0.21
    x0 = EF['Rp'] + P['titleGap']; ytop = EF['cy'] + 0.53 * titleH
    lines = [('SOUL CHARGER', ytop - 0.40 * titleH), ('CENTER', ytop - 0.86 * titleH)]
    mb = MB()
    for txt, base in lines:
        cu = bpy.data.curves.new('T_' + txt, 'FONT'); cu.body = txt; cu.font = font
        cu.size = 1.0; cu.space_character = 1.0 + P['titleTrack'] * 0.9
        ob = Q.link(bpy.data.objects.new('T_' + txt, cu))
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        V = np.array([v.co[:] for v in me.vertices], float)
        Fs = []
        for poly in me.polygons:
            vs = list(poly.vertices)
            for i in range(1, len(vs) - 1):
                Fs.append([vs[0], vs[i], vs[i + 1]])
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.context.view_layer.update()
        # cap height of the font (an H) -> scale
        capF = float(V[:, 1].max() - V[:, 1].min())          # caps only: the line's height is the cap height
        REP.setdefault('title_cap_em', round(capF, 4))
        s = capH / capF
        pl = np.stack([x0 + V[:, 0] * s, base + V[:, 1] * s, np.full(len(V), EF['zF'] + 0.0012)], 1)
        Nc = np.tile([0, 0, 1.0], (len(pl), 1))
        c = ext_color(pl, Nc, np.zeros(len(pl)), np.zeros(len(pl)))
        c = c + (lin(P['cTitle']) - c) * P['titleStr']
        mb.add(pl, c, np.array(Fs, int), None, None, Nc)
    return mb


# ------------------------------------------------------------------------------------------------ the portal
PO = EX['portal']; PPOS = np.array(EX['portalPos'], float)
N_P = max(1, int(round(PP['pieces'])))
T_P = P['portalTime']


def back(p, k):
    if p <= 0:
        return 0.0
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q * q


def build_portal():
    d = np.array(PO['data'], float).reshape(-1, 12); I = np.array(PO['idx'], int).reshape(-1, 3)
    p, n = d[:, :3], d[:, 3:6]
    piece = d[:, 7].astype(int); seg = d[:, 11].astype(int); rr = d[:, 9]; ao = d[:, 6]
    pw = p + PPOS
    k = room_light(pw, n, 1 + (ao - 1) * 0.8)
    base = np.zeros((len(p), 3)); X = np.full(len(p), -1.0)
    cm = {20: 'cCara', 21: 'cCanto', 22: 'cEspalda', 23: 'cGarganta', 25: 'cEspalda'}
    for pc, key in cm.items():
        base[piece == pc] = lin(PP[key])
    C = shade(base, k)
    bw = piece == 24
    center = (1 - np.clip(rr, 0, 1)) ** PP['bowlPow']
    cb = lin(PP['cCuencoRim'])[None] + (lin(PP['cCuenco']) - lin(PP['cCuencoRim']))[None] * center[:, None]
    cbw = cb * (TINT + (1 - TINT) * 0.9)
    C[bw] = cbw[bw]
    X[bw] = center[bw]
    G = np.where(piece <= 22, 1 + seg, 1 + N_P)           # bones: 1..N frame pieces, N+1 the bowl group
    mb = MB(); mb.add(p, C, I, X, G, n)
    # strips: the cuts between the pieces (on the frame's front and sides) and the side joint ring
    jc = lin(PP['cJunta'])
    col0 = (piece <= 22) & (np.abs(p[:, 1]) < 1e-6) & (p[:, 0] > PO['ra'] - 0.002)
    prof = np.unique(np.round(np.stack([p[col0, 0], p[col0, 2], n[col0, 0], n[col0, 2]], 1), 6), axis=0)
    # order the profile along the frame (by its position in the lathe rows: sort by angle around the section center)
    cxz = np.array([prof[:, 0].mean(), prof[:, 1].mean()])
    ang = np.arctan2(prof[:, 1] - cxz[1], prof[:, 0] - cxz[0])
    prof = prof[np.argsort(ang)]
    front = prof[prof[:, 3] > 0.3]                         # the face (it faces the viewer)
    front = front[np.argsort(front[:, 0])]
    for kk in range(N_P):
        t = kk * TAU / N_P
        c_, s_ = math.cos(t), math.sin(t)
        Pc = np.stack([front[:, 0] * c_, front[:, 0] * s_, front[:, 1]], 1)
        Nc = np.stack([front[:, 2] * c_, front[:, 2] * s_, front[:, 3]], 1)
        Wc = np.tile([-s_, c_, 0.0], (len(Pc), 1))
        kk_ = room_light(Pc + PPOS, Nc, np.ones(len(Pc)))
        cc = shade(np.broadcast_to(lin(PP['cCara']), (len(Pc), 3)), kk_)
        cc = cc + (jc - cc) * 0.6
        A = Pc + Nc * 0.0015 - Wc * 0.0025; B = Pc + Nc * 0.0015 + Wc * 0.0025
        mb.grid(np.stack([A, B], 1), np.stack([cc, cc], 1), None, np.full((len(Pc), 2), 1 + kk), np.stack([Nc, Nc], 1))
    # the side joint: a ring at z = -jointZ on the outer side, one piece per frame piece
    Rr = PP['diam'] / 2 + 0.0015; zj = -PP['jointZ']
    for kk in range(N_P):
        aa = np.linspace(kk * TAU / N_P, (kk + 1) * TAU / N_P, 40)
        Pc = np.stack([Rr * np.cos(aa), Rr * np.sin(aa), np.full_like(aa, zj)], 1)
        Nc = np.stack([np.cos(aa), np.sin(aa), np.zeros_like(aa)], 1)
        kk_ = room_light(Pc + PPOS, Nc, np.ones(len(Pc)))
        cc = shade(np.broadcast_to(lin(PP['cCanto']), (len(Pc), 3)), kk_)
        cc = cc + (jc - cc) * 0.6
        W = np.tile([0, 0, 1.0], (len(Pc), 1))
        mb.grid(np.stack([Pc - W * 0.0025, Pc + W * 0.0025], 1), np.stack([cc, cc], 1), None, np.full((len(Pc), 2), 1 + kk), np.stack([Nc, Nc], 1))
    return mb


def portal_pose_lab(t):
    """the lab's assembly (shaders.js vs_main): per group a 4x4 matrix in portal-local lab meters"""
    mats = {}
    R_, Wd = PP['diam'] / 2, PP['width']
    for k in range(N_P):
        t0 = (k % N_P) / N_P * 0.45 * T_P; t1 = t0 + 0.42 * T_P
        pr = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        th = (k + 0.5) / N_P * TAU
        dr = np.array([math.cos(th), math.sin(th), 0.0])
        piv = dr * (R_ - 0.5 * Wd) + np.array([0, 0, -0.08])
        s = max(back(pr, 1.25), 1e-4); ang = 0.45 * (1 - back(pr, 0.9))
        off = (dr * 0.9 + np.array([0, 0, 1.1])) * (1 - back(pr, 0.55))
        M = Matrix.Translation(Vector(piv + off)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation(Vector(-piv))
        mats[k] = M
    yb = min(1.0, max(0.0, (t - 0.55 * T_P) / (0.4 * T_P)))
    sb = max(back(yb, 1.2), 1e-4); pc = Vector((0, 0, -0.3))
    mats[N_P] = Matrix.Translation(pc) @ Matrix.Scale(sb, 4) @ Matrix.Translation(-pc)
    return mats


CB = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))       # lab -> Blender axes


def to_blender(M):
    """a lab transform (m) -> the same in Blender axes (cm)"""
    S = Matrix.Scale(CM, 4)
    return S @ CB @ M @ CB.inverted() @ S.inverted()


# ------------------------------------------------------------------------------------------------ preview materials
def preview_material(name, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Preview'
    nt.links.new(at.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m


def finish(ob, mat_name):
    ob.data.materials.append(preview_material(mat_name))
    return ob


def export_static(ob, path):
    Q.export_fbx(path, [ob], anim=False)


# ================================================================================================= run
try:
    T0 = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01; sc.unit_settings.length_unit = 'CENTIMETERS'
    sc.render.fps = Q.FPS

    # ---- the room (plates + bench + lip + rim), its joints, the reveal and the sky -> one mesh, door cut
    room_mb = build_room()
    ob_room, _ = make_object('SM_Hall3_Sala_tmp', room_mb)
    # the door: an exact boolean with the door's cylinder (only the dome is crossed)
    bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=P['doorR'] * CM, depth=600, location=(0, -(P['roomR']) * CM, P['doorY'] * CM), rotation=(math.pi / 2, 0, 0))
    cyl = bpy.context.active_object
    mod = ob_room.modifiers.new('door', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cyl
    try:
        mod.use_hole_tolerant = True
    except Exception:
        pass
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me_cut = bpy.data.meshes.new_from_object(ob_room.evaluated_get(dg))
    REP['room_before_cut_tris'] = Q.tri_count(ob_room.data); REP['room_after_cut_tris'] = Q.tri_count(me_cut)
    bpy.data.objects.remove(cyl, do_unlink=True)
    old = ob_room.data; ob_room.modifiers.clear(); ob_room.data = me_cut; bpy.data.meshes.remove(old)
    for L in list(me_cut.uv_layers):                         # the cylinder's own UV map must not shift the channels
        if L.name not in ('UV0', 'Color_RG', 'Color_B_Extra'):
            me_cut.uv_layers.remove(L)
    bpy.context.view_layer.update()
    ob_room.name = 'SM_Hall3_Sala_SC'; me_cut.name = 'SM_Hall3_Sala_SC'
    # the outside: ONE continuous shell from the profile (no plates: no cracks), 6 cm further out, facing out, black
    emb = MB()
    void = lin(P['bgCol'])
    th = np.linspace(0, TAU, 65)
    for S in STRIPS:
        a, nn = S['a'], S['n']
        r = a[:, 0][:, None] - nn[:, 0][:, None] * 0.06; y = a[:, 1][:, None] - nn[:, 1][:, None] * 0.06
        sn, cs = np.sin(th)[None, :], np.cos(th)[None, :]
        Pg = np.stack([r * sn, y + 0 * sn, r * cs], -1)
        Ng = np.stack([-nn[:, 0][:, None] * sn, -nn[:, 1][:, None] + 0 * sn, -nn[:, 0][:, None] * cs], -1)
        emb.grid(Pg, np.broadcast_to(void, Pg.shape).copy(), None, None, Ng)
    # a skirt all around at the foot (under the bench's cove there is no shell: the floor would show through)
    ys = np.linspace(-0.05, P['benchH'] + P['cove'] + 0.1, 6)
    Rs = P['roomR'] + 0.06
    Pg = np.stack([Rs * np.sin(th)[None, :] + 0 * ys[:, None], ys[:, None] + 0 * th[None, :], Rs * np.cos(th)[None, :] + 0 * ys[:, None]], -1)
    Ng = np.stack([np.sin(th)[None, :] + 0 * ys[:, None], 0 * ys[:, None] + 0 * th[None, :], np.cos(th)[None, :] + 0 * ys[:, None]], -1)
    emb.grid(Pg, np.broadcast_to(void, Pg.shape).copy(), None, None, Ng)
    ob_ext, _ = make_object('SM_Hall3_Exterior_SC', emb)
    bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=P['doorR'] * CM, depth=600, location=(0, -(P['roomR']) * CM, P['doorY'] * CM), rotation=(math.pi / 2, 0, 0))
    cyl2 = bpy.context.active_object
    m2 = ob_ext.modifiers.new('door', 'BOOLEAN'); m2.operation = 'DIFFERENCE'; m2.solver = 'EXACT'; m2.object = cyl2
    try:
        m2.use_hole_tolerant = True
    except Exception:
        pass
    bpy.context.view_layer.update()
    me_e = bpy.data.meshes.new_from_object(ob_ext.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(cyl2, do_unlink=True)
    old_e = ob_ext.data; ob_ext.modifiers.clear(); ob_ext.data = me_e; bpy.data.meshes.remove(old_e); me_e.name = 'SM_Hall3_Exterior_SC'
    for L in list(me_e.uv_layers):
        if L.name not in ('UV0', 'Color_RG', 'Color_B_Extra'):
            me_e.uv_layers.remove(L)
    bpy.context.view_layer.update()
    # joints, reveal and sky: separate objects, then joined into the room
    ob_j, _ = make_object('SM_Hall3_Juntas_tmp', build_joints())
    ob_r, _ = make_object('SM_Hall3_Vano_tmp', build_reveal_and_sky())
    sala = Q.join([ob_room, ob_j, ob_r], 'SM_Hall3_Sala_SC')
    finish(sala, 'M_Hall3_SC')
    ob_beam, _ = make_object('SM_Hall3_Haz_SC', build_beam(), 'F'); finish(ob_beam, 'M_Hall3Haz_SC')
    ob_base, _ = make_object('SM_Hall3_Base_SC', build_base()); finish(ob_base, 'M_Hall3_SC')
    # ---- the entrance
    ob_e, _ = make_object('SM_Hall3_Entrada_tmp', build_entrance())
    ob_t, _ = make_object('SM_Hall3_Titulo_tmp', build_title())
    entr = Q.join([ob_e, ob_t], 'SM_Hall3_Entrada_SC'); finish(entr, 'M_Hall3_SC')
    ob_g, _ = make_object('SM_Hall3_SueloLuz_SC', build_ground()); finish(ob_g, 'M_Hall3_SC')
    leaf_mb = build_leaf()
    ob_leaf, _ = make_object('SM_Hall3_Hoja_SC', leaf_mb); finish(ob_leaf, 'M_Hall3Hoja_SC')
    zLeaf = P['roomR'] + 0.6
    REP['leaf_center_lab_m'] = [0, P['doorY'], zLeaf]
    # ---- the portal (portal-local; its own origin = its center)
    pmb = build_portal()
    ob_p, G = make_object('SK_Portal2_SC', pmb, 'GlowMask'); finish(ob_p, 'M_Portal2_SC')
    st_p = Q.link(bpy.data.objects.new('SM_Portal2_SC', ob_p.data.copy())); st_p.data.name = 'SM_Portal2_SC'
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=5)]
    names = [f'pieza_{k}' for k in range(N_P)] + ['cuenco']
    R_, Wd = PP['diam'] / 2, PP['width']
    for k in range(N_P):
        th = (k + 0.5) / N_P * TAU
        piv = np.array([math.cos(th), math.sin(th), 0.0]) * (R_ - 0.5 * Wd) + np.array([0, 0, -0.08])
        bones.append(dict(name=names[k], matrix=Matrix.Translation(Vector(L2B(piv))), length=5, parent='root'))
    bones.append(dict(name='cuenco', matrix=Matrix.Translation(Vector(L2B(np.array([0, 0, -0.3])))), length=5, parent='root'))
    rig = Q.build_rig('SK_Portal2_SC_Rig', bones)
    Q.skin(ob_p, rig, {names[g - 1]: (G == g).astype(float) for g in range(1, N_P + 2)})
    rest = {b['name']: b['matrix'] for b in bones}

    def pose(t):
        L = portal_pose_lab(t)
        mats = {'root': Matrix.Identity(4)}
        for i, nm in enumerate(names):
            mats[nm] = to_blender(L[i]) @ rest[nm]
        return mats
    nA = int(round(T_P * Q.FPS)); nD = int(round(T_P / 1.25 * Q.FPS))
    order = [['root'], names]
    Q.key_action(rig, 'A_Portal2_Armado_SC', nA, lambda f: pose(T_P * f / nA), order)
    Q.key_action(rig, 'A_Portal2_Desarmado_SC', nD, lambda f: pose(T_P * (1 - f / nD)), order)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)

    # ---- export (each alone, at its own origin)
    def tris(ob):
        return Q.tri_count(ob.data)
    for o in list(sc.objects):
        o.hide_set(False)
    finish(ob_ext, 'M_Hall3_SC')
    hall = [(ob_ext, 'SM_Hall3_Exterior_SC'), (sala, 'SM_Hall3_Sala_SC'), (ob_beam, 'SM_Hall3_Haz_SC'), (ob_base, 'SM_Hall3_Base_SC'), (entr, 'SM_Hall3_Entrada_SC'),
            (ob_g, 'SM_Hall3_SueloLuz_SC'), (ob_leaf, 'SM_Hall3_Hoja_SC')]
    for ob, nm in hall:
        export_static(ob, os.path.join(DH, nm + '.fbx'))
        bb = np.array([v[:] for v in ob.bound_box]); REP[nm] = dict(tris=tris(ob), box_cm=[round(float(x), 1) for x in (bb.max(0) - bb.min(0))])
    Q.export_fbx(os.path.join(DP, 'SK_Portal2_SC.fbx'), [rig, ob_p], anim=True)
    export_static(st_p, os.path.join(DP, 'SM_Portal2_SC.fbx'))
    bb = np.array([v[:] for v in ob_p.bound_box]); REP['SK_Portal2_SC'] = dict(tris=tris(ob_p), bones=len(names) + 1, box_cm=[round(float(x), 1) for x in (bb.max(0) - bb.min(0))], frames=dict(armado=nA, desarmado=nD, fps=Q.FPS))
    # the leaf in the .blend at its place (the FBX has it at its own origin)
    ob_leaf.location = Vector(L2B(np.array([0, P['doorY'], zLeaf])))
    rig.location = Vector(L2B(PPOS)); st_p.location = Vector(L2B(PPOS)) + Vector((300, 0, 0))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DH, 'Hall3_Quest.blend'))
    REP['portal_bones'] = {nm: [round(float(c), 2) for c in rest[nm].translation] for nm in names}
    REP['s'] = round(time.time() - T0, 1); REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
print('REPORT', json.dumps(REP, ensure_ascii=False)[:4000])
