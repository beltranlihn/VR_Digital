# gen_hall4.py — the Hall "Bowl" as Beltrán left it on 2026-11-24 (web/hall-lab: his values, the door frame, the
# bench's bevel and canto line), the new base (layers: ring, nest, floating plate; an SK with its baked loop) and the
# portal that grows from its center, READY TO IMPORT (Quest 3) in ParaImportar/Hall4 and ParaImportar/Portal3.
# Made from gen_hall3.py (same baking: unlit, color per vertex in the UV channels, joints as thin strips).
#   blender -b --factory-startup -P gen_hall4.py -- <hall4_export.json> <web/hall-lab dir> <dst Hall4> <dst Portal3>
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
            if p[2] in (3, 9) or q[2] in (3, 9):        # the cove's lower half is piece 0 too: it counts (as in the lab)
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
    yb = P['benchH'] + 0.0005
    if P['doorY'] - rho < yb:
        # 24-11: it stopped 3 cm above the seat, ~20 cm up the cove's flat foot (a line ending in the middle of the
        # wall). Now it runs down until it lands on the bench's seat, at both ends (dense there: the cove is flat).
        ph1 = math.asin((yb - P['doorY']) / rho)
        u = np.linspace(0.0, 1.0, 41)
        ph_end = np.arcsin(np.clip((yb + 0.3 * u * u - P['doorY']) / rho, -1, 1))
        phi = np.unique(np.round(np.concatenate([np.linspace(ph1, math.pi - ph1, 361), ph_end, math.pi - ph_end]), 10))
        REP['door_ring_lands'] = round(float(rho * math.cos(ph1)), 4)
    else:
        phi = np.linspace(0, TAU, 361)
    Pc, Nc, ok = [], [], []
    for f in phi:
        ds, y = rho * math.cos(f), P['doorY'] + rho * math.sin(f)
        if y < yb - 1e-6:
            Pc.append([0, 0, 0]); Nc.append([0, 1, 0]); ok.append(False); continue
        r, nn = radius_at(y)
        th = ds / r
        Pc.append([r * math.sin(th), y, r * math.cos(th)]); Nc.append([nn[0] * math.sin(th), nn[1], nn[0] * math.cos(th)]); ok.append(True)
    Pc, Nc, ok = np.array(Pc), np.array(Nc), np.array(ok)
    T = np.gradient(Pc, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    Wc = np.cross(Nc, T); Wc /= np.maximum(np.linalg.norm(Wc, axis=1, keepdims=True), 1e-9)
    pr = profile_at(10.0)
    strip_mesh(mb, Pc, Nc, Wc, np.full(len(phi), 1), np.ones(len(phi)), np.full(len(phi), 8.0), ok)
    # the bench's canto: a fine line where its bevel meets the seat (all around, also under the door)
    sL = EX.get('benchLineS', -1)
    if sL is not None and sL > 0:
        pa = profile_at(sL)
        if pa is not None:
            n_ = max(64, int(math.ceil(TAU * pa['r'] / 0.06)))
            th = np.linspace(0, TAU, n_ + 1)
            Pc = np.stack([pa['r'] * np.sin(th), np.full_like(th, pa['y']), pa['r'] * np.cos(th)], 1)
            Nc = np.stack([pa['n'][0] * np.sin(th), np.full_like(th, pa['n'][1]), pa['n'][0] * np.cos(th)], 1)
            Wc = np.stack([pa['t'][0] * np.sin(th), np.full_like(th, pa['t'][1]), pa['t'][0] * np.cos(th)], 1)
            strip_mesh(mb, Pc, Nc, Wc, np.full(len(th), pa['piece']), np.full(len(th), pa['ao']), np.full(len(th), sL), np.ones(len(th), bool))
            nlines += 1
            REP['canto_line'] = dict(s=round(sL, 4), r=round(pa['r'], 4), y=round(pa['y'], 4))
    REP['joint_lines'] = nlines + 1
    return mb


def build_frame():
    """the door's frame (the lab's own mesh): white like the wall, its pale shadow line, shaded by the oculus"""
    Fr = EX['frame']
    p = np.array(Fr['pos'], float).reshape(-1, 3); n = np.array(Fr['nrm'], float).reshape(-1, 3)
    pc = np.array(Fr['piece'], float).round().astype(int); I = np.array(Fr['idx'], int).reshape(-1, 3)
    k = room_light(p, n, np.where(pc == 8, 0.75, 1.0))
    base = np.stack([lin(P['cSetIn']) if q == 8 else lin(P['cWall']) for q in pc])
    C = shade(base, k, 1.15)
    mb = MB(); mb.add(p, C, I, None, None, n)
    REP['frame_tris'] = int(len(I))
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
BA = EX['base']; BD = BA['dims']


def base_nest_y(r):
    return BD['H'] - BD['D'] * (1 - np.minimum(1, (r / BD['Rn']) ** 2))


def build_base():
    """the new base (web/hall-lab/base.js): a disc with a set-in foot, its top a ring cut in pieces by turning joints
    around a pale nest, a lens-plate floating in it. Returns the mesh and each vertex's bone (0 body, 1 ring, 2 plate)."""
    d = np.array(BA['data'], float).reshape(-1, 12); I = np.array(BA['idx'], int).reshape(-1, 3)
    code = np.round(d[:, 8]).astype(int); layer, kind = code // 2, code % 2
    p = d[:, :3].copy(); n = d[:, 3:6]
    y0 = BA['plateY0']
    p[layer == 2, 1] += y0                                  # the plate at its rest (no tilt): its bottom at y0
    key = np.array([-0.4, 0.8, 0.45]); key /= np.linalg.norm(key)
    kb = room_light(p, n, np.ones(len(p))) * (0.92 + 0.08 * (n @ key))
    base = np.where(kind[:, None] == 1, lin(P['cSetIn'])[None], lin(P['cBase'])[None])
    C = shade(base, kb, 1.0)
    # the nest under the floating plate: a soft shade where the plate is close (the lab's, at rest)
    rho = np.hypot(p[:, 0], p[:, 2])
    nest = (layer == 0) & (kind == 1) & (rho < BD['Rn'])
    dy = np.maximum(y0 - base_nest_y(rho), 0)
    sh = 1 - 0.3 * np.exp(-dy / 0.035) * (1 - smoothstep(BD['Rp'] * 0.8, BD['Rp'] * 1.15, rho))
    C[nest] *= sh[nest][:, None]
    mb = MB(); mb.add(p, C, I, None, layer, n)
    # the joints, as fine strips: the ring's turning joints (they cut its top, its edge and its face) and the plate's ring
    jmix = min(1.0, 2.5 * P['jointStr'])
    hw = BA['joint'] * 0.0005
    N_, tw = BA['pieces'], BA['twist'] * math.pi / 180
    R_, H_, e_, gF = BD['R'], BD['H'], BD['e'], BD['gF']
    prof = [(BD['Rn'], H_), (0.5 * (BD['Rn'] + R_), H_), (R_ - e_, H_)]
    for k_ in range(1, 7):
        a_ = math.pi / 2 * (1 - k_ / 6)
        prof.append((R_ - e_ + e_ * math.cos(a_), H_ - e_ + e_ * math.sin(a_)))
    prof.append((R_, gF + 0.002))
    rr = np.array([q[0] for q in prof]); yy = np.array([q[1] for q in prof])
    # densify along the profile (the turning lines curve across the ring's top)
    ss = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rr), np.diff(yy)))])
    sd = np.linspace(0, ss[-1], 60)
    rr, yy = np.interp(sd, ss, rr), np.interp(sd, ss, yy)
    for kk in range(N_):
        ph = kk * TAU / N_ + tw * np.clip((rr - BD['Rn']) / max(R_ - BD['Rn'], 1e-3), 0, 1)
        Pc = np.stack([rr * np.sin(ph), yy, rr * np.cos(ph)], 1)
        T_ = np.gradient(Pc, axis=0); T_ /= np.maximum(np.linalg.norm(T_, axis=1, keepdims=True), 1e-9)
        Nc = np.stack([-np.gradient(yy) * np.sin(ph), np.gradient(rr), -np.gradient(yy) * np.cos(ph)], 1)
        Nc /= np.maximum(np.linalg.norm(Nc, axis=1, keepdims=True), 1e-9)
        Wc = np.cross(Nc, T_); Wc /= np.maximum(np.linalg.norm(Wc, axis=1, keepdims=True), 1e-9)
        kj = room_light(Pc, Nc, np.ones(len(Pc))) * (0.92 + 0.08 * (Nc @ key))
        cj = shade(np.broadcast_to(lin(P['cBase']), (len(Pc), 3)), kj, 1.0)
        cj = cj + (lin(P['cJoint']) - cj) * jmix
        A = Pc + Nc * 0.0012 - Wc * hw; B = Pc + Nc * 0.0012 + Wc * hw
        mb.grid(np.stack([A, B], 1), np.stack([cj, cj], 1), None, np.full((len(Pc), 2), 1), np.stack([Nc, Nc], 1))
    rJ = BD['rJ']; yJ = y0 + BD['T'] + BD['C'] * (1 - (rJ / BD['Rp']) ** 2)
    a = np.linspace(0, TAU, 161)
    Pc = np.stack([rJ * np.sin(a), np.full_like(a, yJ + 0.0012), rJ * np.cos(a)], 1)
    Nc = np.tile([0, 1.0, 0], (len(a), 1)); Wc = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    kj = room_light(Pc, Nc, np.ones(len(Pc))) * (0.92 + 0.08 * (Nc @ key))
    cj = shade(np.broadcast_to(lin(P['cBase']), (len(Pc), 3)), kj, 1.0); cj = cj + (lin(P['cJoint']) - cj) * jmix
    mb.grid(np.stack([Pc - Wc * hw, Pc + Wc * hw], 1), np.stack([cj, cj], 1), None, np.full((len(Pc), 2), 2), np.stack([Nc, Nc], 1))
    return mb


def base_pose_lab(ph, appear=1.0):
    """the base's bones (lab, base-local, meters): root (its appear: it rises and grows), ring (turns back one piece per
    loop), plate (its tilt goes around once, no spin; it breathes six times). ph = 0..1 of the loop."""
    tilt = BA['tilt'] * math.pi / 180
    pr = appear
    g = max(back(pr, 1.25), 1e-4) if pr < 1 else 1.0
    Mroot = Matrix.Translation(Vector((0, -(1 - (back(pr, 0.55) if pr < 1 else 1.0)) * 0.6, 0))) @ Matrix.Scale(g, 4)
    Mring = Matrix.Rotation(-(TAU / BA['pieces']) * ph, 4, 'Y')
    psi = TAU * ph
    br = BA['breath'] * 0.0005 * (1 - math.cos(TAU * 6 * ph))
    nestRp = BD['H'] - BD['D'] * (1 - min(1, (BD['Rp'] / BD['Rn']) ** 2))
    yc = nestRp + BD['Rp'] * math.sin(tilt) + BD['gap'] + br
    R = Matrix.Rotation(psi, 4, 'Y') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(-psi, 4, 'Y')
    Mplate = Matrix.Translation(Vector((0, yc, 0))) @ R @ Matrix.Translation(Vector((0, -BA['plateY0'], 0)))
    return Mroot, Mring, Mplate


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
    L_ = EF['L']
    e_ = 0.045                                                # the rim's rounding radius (entrance.js: e)
    jz = EF.get('jz', 0.12)                                   # the side joint's depth below the face (entrance.js: jz)
    rh = DR + 0.05                                            # where the face starts (the door's lip, entrance.js: DR + lipR)

    def on_stone(x, y):
        """the stone's front surface over (x, y): the flat face, then its rounded edge (radius e) down to the side.
        24-11: the joints were flat strips at z = zF out to the pill's radius, so where the edge rounds back they
        floated up to 4.5 cm in the air past the silhouette (Beltrán: 'las líneas quedan salidas, no cierran')"""
        x = np.asarray(x, float); y = np.asarray(y, float)
        dx = x - np.clip(x, 0.0, L_); dy = y - cy
        rr = np.hypot(dx, dy)
        s = rr - Rp                                           # signed distance to the pill's outline (inside < 0)
        n2 = np.stack([dx, dy], -1) / np.maximum(rr, 1e-9)[..., None]
        sa = np.clip((s + e_) / e_, 0.0, 1.0); ca = np.sqrt(1.0 - sa * sa)
        z = zF - e_ + e_ * ca
        Nn = np.stack([n2[..., 0] * sa, n2[..., 1] * sa, ca], -1)
        return np.stack([x, y, z], -1), Nn

    def surf_strip(Pc, Nc, mix, hw=0.003, off=0.0015):
        """a fine strip lying ON the surface: its width across the line, inside the surface's tangent plane"""
        T = np.gradient(Pc, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
        Wc = np.cross(Nc, T); Wc /= np.maximum(np.linalg.norm(Wc, axis=1, keepdims=True), 1e-12)
        c = ext_color(Pc, Nc, np.zeros(len(Pc)), np.zeros(len(Pc)))
        c = c + (jc - c) * mix
        A = Pc + Nc * off - Wc * hw; B = Pc + Nc * off + Wc * hw
        mb.grid(np.stack([A, B], 1), np.stack([c, c], 1), None, None, np.stack([Nc, Nc], 1))

    def down_side(p_top, n_side):
        """from the rounded edge's foot straight down the side to the side joint (where the line closes)"""
        q = np.array([p_top[0], p_top[1], zF - jz])
        return np.array([p_top, (p_top + q) * 0.5, q]), np.tile(n_side, (3, 1))

    # the ring joint (inside the pill, on its right): over the flat face, then over the rounded edge to the side, and
    # down the side to the side joint, at both ends
    xe = math.sqrt(max(Rp * Rp - (Rp - e_) ** 2, 0.0)) + 0.02
    a_main = np.linspace(-math.pi / 2, math.pi / 2, 241)
    a_end = np.arccos(np.clip(np.linspace(0.0, xe, 49) / Rp, -1, 1))          # dense where it crosses the edge
    a = np.unique(np.round(np.concatenate([a_main, a_end, -a_end]), 9))
    Pr, Nr = on_stone(Rp * np.cos(a), cy + Rp * np.sin(a))
    Pr[0] = [0.0, cy - Rp, zF - e_]; Pr[-1] = [0.0, cy + Rp, zF - e_]         # exactly on the corner (no 1e-9 drift)
    Nr[0] = [0, -1.0, 0]; Nr[-1] = [0, 1.0, 0]
    Pb, Nb_ = down_side(Pr[0], [0, -1.0, 0]); Pt, Nt = down_side(Pr[-1], [0, 1.0, 0])
    surf_strip(np.concatenate([Pb[::-1][:-1], Pr, Pt[1:]]), np.concatenate([Nb_[::-1][:-1], Nr, Nt[1:]]), 0.55)
    N = max(1, int(round(P['entPieces'])))
    ncut_wrapped = 0
    for k in range(N):                                        # the cuts between the ring's pieces
        t = (k - 0.25) * TAU / N
        ct, st = math.cos(t), math.sin(t)
        # how far the ray stays on the flat face, and where it meets the outline
        if ct > 0:                                            # into the body: it ends on the ring joint (r = Rp)
            rr = np.linspace(rh, Rp, 14)
            Pc, Nc = on_stone(rr * ct, cy + rr * st)
            surf_strip(Pc, Nc, 0.55)
        else:                                                 # the door's end: over the rounded edge, down to the side joint
            rr = np.concatenate([np.linspace(rh, Rp - e_, 6)[:-1], Rp - e_ + e_ * np.sin(np.linspace(0, math.pi / 2, 13))])
            Pc, Nc = on_stone(rr * ct, cy + rr * st)
            Pc[-1] = [Rp * ct, cy + Rp * st, zF - e_]; Nc[-1] = [ct, st, 0.0]
            Ps, Ns = down_side(Pc[-1], [ct, st, 0.0])
            surf_strip(np.concatenate([Pc, Ps[1:]]), np.concatenate([Nc, Ns[1:]]), 0.55)
            ncut_wrapped += 1
    REP['entrance_cuts_wrapped'] = ncut_wrapped
    # the seam between the face and the door's lip: two circles sampled differently (the face's rays, the lip's 160)
    # leave sub-millimetre slivers that showed the void as a dotted line. A ring just behind both closes them.
    aa = np.linspace(0, TAU, 321)
    ring_in = np.stack([(rh - 0.006) * np.cos(aa), cy + (rh - 0.006) * np.sin(aa), np.full_like(aa, zF - 0.0016)], 1)
    ring_out = np.stack([(rh + 0.006) * np.cos(aa), cy + (rh + 0.006) * np.sin(aa), np.full_like(aa, zF - 0.0016)], 1)
    Ns_ = np.tile([0, 0, 1.0], (len(aa), 1))
    cf = ext_color(ring_out, Ns_, np.zeros(len(aa)), np.zeros(len(aa)))
    cl = ext_color(ring_in, Ns_, np.full(len(aa), 3.0), np.zeros(len(aa)))
    cs_ = 0.5 * (cf + cl)
    mb.grid(np.stack([ring_in, ring_out], 1), np.stack([cs_, cs_], 1), None, None, np.stack([Ns_, Ns_], 1))
    # the side joint all around the rim (z = zF - 0.12), on the outer side
    pts, nrm = [], []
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


def build_title(face_ob_name='SM_Hall4_Entrada_SC'):
    """the title with Microgramma, as flat geometry on the face; its color = the face's color mixed with the ink"""
    fdir = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts', 'microgrammanormal.ttf')
    font = bpy.data.fonts.load(fdir, check_existing=True)
    capH = P['titleSize']
    titleH = capH / 0.21
    x0 = EF['Rp'] + P['titleGap']; ytop = EF['cy'] + 0.53 * titleH
    lines = [('SOUL CHARGER', ytop - 0.40 * titleH), ('CENTER', ytop - 0.86 * titleH)]
    mb = MB()
    uvT = []          # UV0 of the letters (2026-11-24, for the gradient of the Obra's title): each line its own 0..1
    #                   U left -> right as read from the front, V 0 at the top of the caps -> 1 at their foot (as a
    #                   texture reads in Unreal). Stored with V as 1 - v, like the other channels (Unreal flips V).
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
        u = (pl[:, 0] - pl[:, 0].min()) / max(pl[:, 0].max() - pl[:, 0].min(), 1e-9)
        vT = (pl[:, 1].max() - pl[:, 1]) / max(pl[:, 1].max() - pl[:, 1].min(), 1e-9)
        uvT.append(np.stack([u, 1 - vT], 1))
    mb.uvT = np.concatenate(uvT)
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
    """the lab's assembly (shaders.js vs_main, 24-11): it is born at its center. The ring opens out of a point turning
    like an iris, its pieces a hair apart while they grow (each a little after the one before); the bowl grows from the
    same center a moment later and deepens at the end. Per group a 4x4 matrix in portal-local lab meters."""
    mats = {}
    u = t / T_P
    for k in range(N_P):
        pr = min(1.0, max(0.0, (u - 0.06 * k / N_P) / 0.74))
        th = (k + 0.5) / N_P * TAU
        dr = np.array([math.cos(th), math.sin(th), 0.0])
        g = max(back(pr, 1.1), 1e-4) if pr > 0 else 1e-4
        ang = 0.55 * (1 - (back(pr, 0.85) if pr > 0 else 0.0))
        gap = 0.03 * math.sin(math.pi * pr)
        mats[k] = Matrix.Translation(Vector(dr * gap)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Scale(g, 4)
    b = min(1.0, max(0.0, (u - 0.1) / 0.74))
    sxy = max(back(b, 1.1), 1e-4) if b > 0 else 1e-4
    sz = (0.3 + 0.7 * float(smoothstep(0.35, 1.0, b))) * sxy
    S = Matrix.Identity(4); S[0][0] = sxy; S[1][1] = sxy; S[2][2] = sz
    mats[N_P] = S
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
    ob_room, _ = make_object('SM_Hall4_Sala_tmp', room_mb)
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
    ob_room.name = 'SM_Hall4_Sala_SC'; me_cut.name = 'SM_Hall4_Sala_SC'
    # the outside: ONE continuous shell from the profile (no plates: no cracks), 6 cm further out, facing out, black
    emb = MB()
    void = lin(P['bgCol'])
    th = np.linspace(0, TAU, 65)
    # not the bench (its foot's slot, face, bevel, seat): an offset of 6 cm folds over features that small, and on 64
    # sides it poked ~1 cm out of the bench's face (a black line along the step). The skirt closes the foot.
    iskip = [i for i, sk in enumerate(RSKIP) if sk]
    sB0 = RINGS[iskip[0]] if iskip and iskip[0] + 1 < len(RINGS) else None
    sB1 = RINGS[iskip[0] + 1] if sB0 is not None else None
    REP['exterior_skips_s'] = [round(float(sB0), 4), round(float(sB1), 4)] if sB0 is not None else None
    for S in STRIPS:
        a, nn = S['a'], S['n']
        if sB0 is not None and P['benchH'] > 0.05:
            keep = (a[:, 4] <= sB0 + 1e-6) | (a[:, 4] >= sB1 - 1e-6)
            if keep.sum() < 2:
                continue
            a, nn = a[keep], nn[keep]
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
    ob_ext, _ = make_object('SM_Hall4_Exterior_SC', emb)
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
    old_e = ob_ext.data; ob_ext.modifiers.clear(); ob_ext.data = me_e; bpy.data.meshes.remove(old_e); me_e.name = 'SM_Hall4_Exterior_SC'
    for L in list(me_e.uv_layers):
        if L.name not in ('UV0', 'Color_RG', 'Color_B_Extra'):
            me_e.uv_layers.remove(L)
    # the boolean adds the cylinder's own faces inside the door's tunnel (no color: they showed green): out
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me_e)
    uvl = bm.loops.layers.uv['Color_RG']
    bad = [f for f in bm.faces if all(abs(l[uvl].uv[0]) < 1e-7 and abs(l[uvl].uv[1]) < 1e-7 for l in f.loops)]
    REP['exterior_cut_faces_removed'] = len(bad)
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    bm.to_mesh(me_e); bm.free(); me_e.update()
    bpy.context.view_layer.update()
    # joints, reveal and sky: separate objects, then joined into the room
    ob_j, _ = make_object('SM_Hall4_Juntas_tmp', build_joints())
    ob_r, _ = make_object('SM_Hall4_Vano_tmp', build_reveal_and_sky())
    ob_f, _ = make_object('SM_Hall4_Marco_tmp', build_frame())
    sala = Q.join([ob_room, ob_j, ob_r, ob_f], 'SM_Hall4_Sala_SC')
    finish(sala, 'M_Hall4_SC')
    ob_beam, _ = make_object('SM_Hall4_Haz_SC', build_beam(), 'F'); finish(ob_beam, 'M_Hall4Haz_SC')
    # the new base: an SK (root, anillo, plato) with its loop and its appear / leave, plus the static one (at rest)
    bmb = build_base()
    ob_bk, GB = make_object('SK_Hall4_Base_SC', bmb); finish(ob_bk, 'M_Hall4_SC')
    ob_base = Q.link(bpy.data.objects.new('SM_Hall4_Base_SC', ob_bk.data.copy())); ob_base.data.name = 'SM_Hall4_Base_SC'
    bbones = [dict(name='root', matrix=Matrix.Identity(4), length=5),
              dict(name='anillo', matrix=Matrix.Identity(4), length=8, parent='root'),
              dict(name='plato', matrix=Matrix.Translation(Vector(L2B(np.array([0, BA['plateY0'], 0])))), length=6, parent='root')]
    brig = Q.build_rig('SK_Hall4_Base_SC_Rig', bbones)
    Q.skin(ob_bk, brig, {'root': (GB == 0).astype(float), 'anillo': (GB == 1).astype(float), 'plato': (GB == 2).astype(float)})
    brest = {b['name']: b['matrix'] for b in bbones}

    def bpose(ph, appear=1.0):
        Mr, Mg, Mp = base_pose_lab(ph, appear)
        return {'root': to_blender(Mr) @ brest['root'], 'anillo': to_blender(Mr @ Mg) @ brest['anillo'], 'plato': to_blender(Mr @ Mp) @ brest['plato']}
    nL = int(round(BA['loop'] * Q.FPS)); nAp = int(round(P['baseTime'] * Q.FPS))
    border = [['root'], ['anillo', 'plato']]
    Q.key_action(brig, 'A_Hall4_Base_Bucle_SC', nL, lambda f: bpose(f / nL), border)
    Q.key_action(brig, 'A_Hall4_Base_Aparece_SC', nAp, lambda f: bpose(0.0, f / nAp), border)
    Q.key_action(brig, 'A_Hall4_Base_Desaparece_SC', nAp, lambda f: bpose(0.0, 1 - f / nAp), border)
    for pb in brig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    REP['base_frames'] = dict(bucle=nL, aparece=nAp, fps=Q.FPS)
    # ---- the entrance
    ob_e, _ = make_object('SM_Hall4_Entrada_tmp', build_entrance())
    mb_t = build_title()
    ob_t, _ = make_object('SM_Hall4_Titulo_tmp', mb_t)
    lv = np.zeros(len(ob_t.data.loops), dtype=np.int32); ob_t.data.loops.foreach_get('vertex_index', lv)
    ob_t.data.uv_layers['UV0'].data.foreach_set('uv', mb_t.uvT.astype(np.float32)[lv].ravel())
    # two slots: 0 the capsule (same material and name as before), 1 the letters (the title's gradient, MAT)
    finish(ob_e, 'M_Hall4_SC'); finish(ob_t, 'M_Hall4Titulo_SC')
    entr = Q.join([ob_e, ob_t], 'SM_Hall4_Entrada_SC')
    REP['entrada_slots'] = [m.name for m in entr.data.materials]
    ob_g, _ = make_object('SM_Hall4_SueloLuz_SC', build_ground()); finish(ob_g, 'M_Hall4_SC')
    leaf_mb = build_leaf()
    ob_leaf, _ = make_object('SM_Hall4_Hoja_SC', leaf_mb); finish(ob_leaf, 'M_Hall4Hoja_SC')
    zLeaf = P['roomR'] + 0.6
    REP['leaf_center_lab_m'] = [0, P['doorY'], zLeaf]
    # ---- the portal (portal-local; its own origin = its center)
    pmb = build_portal()
    ob_p, G = make_object('SK_Portal3_SC', pmb, 'GlowMask'); finish(ob_p, 'M_Portal3_SC')
    st_p = Q.link(bpy.data.objects.new('SM_Portal3_SC', ob_p.data.copy())); st_p.data.name = 'SM_Portal3_SC'
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=5)]
    names = [f'pieza_{k}' for k in range(N_P)] + ['cuenco']
    R_, Wd = PP['diam'] / 2, PP['width']
    for k in range(N_P):                                        # every group grows from the portal's center
        bones.append(dict(name=names[k], matrix=Matrix.Identity(4), length=5 + k, parent='root'))
    bones.append(dict(name='cuenco', matrix=Matrix.Identity(4), length=4, parent='root'))
    rig = Q.build_rig('SK_Portal3_SC_Rig', bones)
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
    Q.key_action(rig, 'A_Portal3_Armado_SC', nA, lambda f: pose(T_P * f / nA), order)
    Q.key_action(rig, 'A_Portal3_Desarmado_SC', nD, lambda f: pose(T_P * (1 - f / nD)), order)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)

    # ---- export (each alone, at its own origin)
    def tris(ob):
        return Q.tri_count(ob.data)
    for o in list(sc.objects):
        o.hide_set(False)
    finish(ob_ext, 'M_Hall4_SC')
    finish(ob_base, 'M_Hall4_SC')
    Q.export_fbx(os.path.join(DH, 'SK_Hall4_Base_SC.fbx'), [brig, ob_bk], anim=True)
    bb = np.array([v[:] for v in ob_bk.bound_box]); REP['SK_Hall4_Base_SC'] = dict(tris=tris(ob_bk), bones=3, box_cm=[round(float(x), 1) for x in (bb.max(0) - bb.min(0))])
    hall = [(ob_ext, 'SM_Hall4_Exterior_SC'), (sala, 'SM_Hall4_Sala_SC'), (ob_beam, 'SM_Hall4_Haz_SC'), (ob_base, 'SM_Hall4_Base_SC'), (entr, 'SM_Hall4_Entrada_SC'),
            (ob_g, 'SM_Hall4_SueloLuz_SC'), (ob_leaf, 'SM_Hall4_Hoja_SC')]
    for ob, nm in hall:
        export_static(ob, os.path.join(DH, nm + '.fbx'))
        bb = np.array([v[:] for v in ob.bound_box]); REP[nm] = dict(tris=tris(ob), box_cm=[round(float(x), 1) for x in (bb.max(0) - bb.min(0))])
    Q.export_fbx(os.path.join(DP, 'SK_Portal3_SC.fbx'), [rig, ob_p], anim=True)
    export_static(st_p, os.path.join(DP, 'SM_Portal3_SC.fbx'))
    bb = np.array([v[:] for v in ob_p.bound_box]); REP['SK_Portal3_SC'] = dict(tris=tris(ob_p), bones=len(names) + 1, box_cm=[round(float(x), 1) for x in (bb.max(0) - bb.min(0))], frames=dict(armado=nA, desarmado=nD, fps=Q.FPS))
    # the leaf in the .blend at its place (the FBX has it at its own origin)
    ob_leaf.location = Vector(L2B(np.array([0, P['doorY'], zLeaf])))
    rig.location = Vector(L2B(PPOS)); st_p.location = Vector(L2B(PPOS)) + Vector((300, 0, 0)); ob_base.location = Vector((0, 0, 0)); brig.location = Vector((-400, 0, 0))
    REP['place'] = EX.get('place')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DH, 'Hall4_Quest.blend'))
    REP['portal_bones'] = {nm: [round(float(c), 2) for c in rest[nm].translation] for nm in names}
    REP['s'] = round(time.time() - T0, 1); REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
print('REPORT', json.dumps(REP, ensure_ascii=False)[:4000])
