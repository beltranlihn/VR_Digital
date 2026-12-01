# export_scanplat.py — the hand-scan platform (web/scan-lab, approved by Beltrán 2026-11-23) READY TO IMPORT (Quest 3)
# in ParaImportar/PlataformaEscaneo/.
#   blender -b --factory-startup -P export_scanplat.py -- <dst dir> <preset.json> <web/scan-lab dir>
# Same geometry as web/scan-lab/body.js (outline, eff, profile) and the same assembly as main.js/shaders.js, with a lower
# sampling for Quest:
#   · 6 RIGID halves (base L/R, edge+side back/front, frame L/R) → one bone each, keyed per frame (scale ⋅ turn ⋅ travel)
#   · the plane (with its step) → morph targets `plano_00..NN` (drop → disc → pill → corners, like the panel's window)
#   · no textures on the body: lines and zones from UV channels (UV1 = d, UV2 = kind); the hands = one SDF texture in UV0
#   · the plane sinking under the hands = WPO in the material (same mask as the web), not a morph (no curve conflicts)
import bpy, sys, os, math, json, time, traceback
import numpy as np
from mathutils import Matrix, Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(CS, 'QuestExport'))
import quest_export as Q

argv = sys.argv[sys.argv.index('--') + 1:]
DST, PRESET, WEB = (os.path.abspath(a) for a in argv[:3])
os.makedirs(DST, exist_ok=True)
P0 = json.load(open(PRESET, encoding='utf-8'))['P']
R = {}
T0 = time.time()

NT = 128                       # outline columns (arc-length, 32 per quadrant; the web uses 720)
ASM_END = 1.5                  # the web clock (s) …
ASM_TIME, DIS_TIME = 0.9, 0.72  # … runs at the knob: assembles in 0.9 s, disassembles in 80 % of that
HALVES = [   # web/scan-lab/main.js HALVES (web cm: x right, y up, z toward the person)
    dict(name='base_L', t=(0.00, 0.55), frm=(-7, -4, 0), axis=(0, 0, 1), ang=38),
    dict(name='base_R', t=(0.06, 0.61), frm=(7, -4, 0), axis=(0, 0, 1), ang=-38),
    dict(name='costado_atras', t=(0.14, 0.70), frm=(0, -1.5, -7), axis=(1, 0, 0), ang=-34),
    dict(name='costado_frente', t=(0.20, 0.76), frm=(0, -1.5, 7), axis=(1, 0, 0), ang=34),
    dict(name='marco_L', t=(0.38, 0.96), frm=(-6, 4, 0), axis=(0, 0, 1), ang=-42),
    dict(name='marco_R', t=(0.44, 1.02), frm=(6, 4, 0), axis=(0, 0, 1), ang=42),
]
PLANE_T = (0.58, 1.22)
PP_KEYS = [0.0, 0.03, 0.07, 0.12, 0.18, 0.25, 0.32, 0.40, 0.48, 0.56, 0.64, 0.72, 0.80, 0.88, 0.95]   # plane progress


def write_png_gray(path, a):          # 8-bit grayscale PNG (data, no color management); a[0] = top row
    import zlib, struct
    h, w = a.shape
    raw = b''.join(bytes([0]) + a[r].tobytes() for r in range(h))

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    sig = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
    with open(path, 'wb') as f:
        f.write(sig + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 0, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def W2B(x, y, z):            # web cm (x right, y up, z toward the person) → Blender m (x right, -y toward the person, z up)
    return (x * 0.01, -z * 0.01, y * 0.01)


def clamp01(x):
    return min(1.0, max(0.0, x))


def back(p, k):
    return 0.0 if p <= 0 else 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2


def smooth(a, b, x):
    t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ geometry (port of body.js)
def outline_pt(P, t):
    a, b, n = P['width'] / 2, P['depth'] / 2, P['cornerN']
    c, s = math.cos(t), math.sin(t)
    x = a * math.copysign(abs(c) ** (2 / n), c) if c != 0 else 0.0
    z = b * math.copysign(abs(s) ** (2 / n), s) if s != 0 else 0.0
    z -= P['bend'] * (1 - (x / a) ** 2)
    z *= 1 + P['backFull'] * (1 if z < 0 else -1) * 0.08
    return x, z


def outline(P):
    q, O = NT // 4, []
    for k in range(4):     # arc-length sampling per quadrant: x = ±a and x = 0 are always columns (the seams of the halves)
        ts = np.linspace(k * math.pi / 2, (k + 1) * math.pi / 2, 4097)
        pts = np.array([outline_pt(P, t) for t in ts])
        cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        tg = np.linspace(0.0, cum[-1], q + 1)[:-1]
        O += list(zip(np.interp(tg, cum, pts[:, 0]), np.interp(tg, cum, pts[:, 1])))
    O = np.array(O)
    a_, b_ = np.roll(O, 1, 0), np.roll(O, -1, 0)
    t = b_ - a_; l = np.linalg.norm(t, axis=1)[:, None]
    N = np.stack([t[:, 1], -t[:, 0]], 1) / l                       # outward
    cz = float(np.mean([outline_pt(P, 2 * math.pi * j / 720)[1] for j in range(720)]))   # as the web (720 columns)
    return O, N, cz


def eff(P):
    P = dict(P)
    P['trayD'] = P['trayD'] * P['frame']
    P['edgeR'] = min(P['edgeR'], max(0.2, P['trayD'] * 0.45))
    P['hairGap'] = min(P['hairGap'], max(0.12, (P['trayD'] - P['edgeR']) * 0.55))
    return P


def sst(x):
    t = clamp01((x + 1) / 2); return t * t * t * (t * (t * 6 - 15) + 10)


def topY(P, d):          # the step (the hairline groove is drawn by the material, not modeled)
    return -P['trayDepth'] * sst((d - P['trayD']) / 0.07)


def profile(P):
    rows, eT, H, eB, ins = [], P['edgeR'], P['height'], P['bottomR'], P['inset']
    Din, jY, jr, tD = P['trayD'] + 1.6, -P['height'] * P['jointH'], 0.07, P['trayD']
    NI = 12
    for k in range(NI + 1):              # 1) the plane, scaled toward the center from the curve at d = Din
        r = k / NI; rho = math.sqrt(r)
        rows.append(dict(m='in', rho=rho, off=Din, y=-P['trayDepth'] + P['lamCrown'] * (1 - r), kind=0, d=Din + 6 * (1 - rho), g='plano'))
    for d in (tD + 1.0, tD + 0.4, tD + 0.15, tD + 0.07, tD + 0.04, tD + 0.018, tD, tD - 0.018, tD - 0.04, tD - 0.07):
        rows.append(dict(m='off', off=d, y=topY(P, d), kind=0, d=d, g='plano'))     # 2) the plane's rim and its step
    for d in ((tD - 0.07 + eT) / 2, eT):
        rows.append(dict(m='off', off=d, y=topY(P, d), kind=0, d=d, g='marco'))     # 3) the white frame (flat)
    for k in range(1, 9):                 # 4) the soft top edge
        be = math.pi / 2 * k / 8
        rows.append(dict(m='off', off=eT - eT * math.sin(be), y=-eT + eT * math.cos(be), kind=1, d=eT - eT * math.sin(be), g='costado'))
    y0, y1 = -eT, jY + jr
    for k in (1, 2):                      # 5) the side
        f = k / 2; rows.append(dict(m='off', off=-P['bulge'] * math.sin(math.pi * f), y=y0 + (y1 - y0) * f, kind=1, d=0, g='costado'))
    for k in range(1, 8):                 # 6) the joint: a fine round groove that steps the base in
        gg = math.pi * k / 7
        rows.append(dict(m='off', off=jr * math.sin(gg) + ins * (1 - math.cos(gg)) / 2, y=jY + jr * math.cos(gg), kind=2, d=0, g='costado'))
    yB0, yB1 = jY - jr, -H + eB
    for k in (1, 2):                      # 7) the base side (pale, set in) and its soft bottom edge
        rows.append(dict(m='off', off=ins, y=yB0 + (yB1 - yB0) * k / 2, kind=3, d=0, g='base'))
    for k in range(1, 7):
        be = math.pi / 2 * k / 6
        rows.append(dict(m='off', off=ins + eB - eB * math.cos(be), y=-H + eB - eB * math.sin(be), kind=3, d=0, g='base'))
    NB = 10
    for k in range(1, NB + 1):            # 8) the shallow lens underneath
        rho = 1 - k / NB
        rows.append(dict(m='in', rho=rho, off=ins + eB, y=-H - P['lens'] * (1 - rho * rho), kind=3, d=0, g='base'))
    return rows, jY, -H - P['lens']


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    P = eff(P0)
    O, N, cz = outline(P)
    rows, jointY, bottom = profile(P)
    nr = len(rows)
    G = np.zeros((nr, NT, 3))                       # web cm
    for i, rw in enumerate(rows):
        x = O[:, 0] - N[:, 0] * rw['off']; z = O[:, 1] - N[:, 1] * rw['off']
        if rw['m'] == 'in':
            x = x * rw['rho']; z = cz + (z - cz) * rw['rho']
        G[i, :, 0] = x; G[i, :, 1] = rw['y']; G[i, :, 2] = z
    # normals on the whole surface (consistent parametrization: column × row = outward everywhere)
    t1 = np.roll(G, -1, 1) - np.roll(G, 1, 1)
    up_ = np.concatenate([G[1:], G[-1:]], 0); dn_ = np.concatenate([G[:1], G[:-1]], 0)
    t2 = up_ - dn_
    Nn = np.cross(t1, t2)
    ln = np.linalg.norm(Nn, axis=2, keepdims=True)
    Nn = np.where(ln > 1e-9, Nn / np.maximum(ln, 1e-12), 0)
    Nn[0] = (0, 1, 0); Nn[-1] = (0, -1, 0)
    degen = [rw['m'] == 'in' and rw['rho'] < 1e-9 for rw in rows]
    # where the plane's step is (per column), for the growth
    Sd = np.hypot(O[:, 0] - N[:, 0] * P['trayD'], O[:, 1] - N[:, 1] * P['trayD'] - cz)

    def rows_of(g):
        ix = [i for i, rw in enumerate(rows) if rw['g'] == g]
        lo, hi = ix[0], ix[-1]
        return list(range(max(0, lo - (0 if g == 'plano' else 1)), hi + 1))     # each piece also takes the previous piece's last row
    q = NT // 4
    COLS = dict(L=list(range(q, 3 * q + 1)), R=[j % NT for j in range(3 * q, NT + q + 1)],
                atras=list(range(2 * q, NT + 1)), frente=list(range(0, 2 * q + 1)), todo=None)
    PIECES = [('base_L', 'base', 'L'), ('base_R', 'base', 'R'), ('costado_atras', 'costado', 'atras'),
              ('costado_frente', 'costado', 'frente'), ('marco_L', 'marco', 'L'), ('marco_R', 'marco', 'R'), ('root', 'plano', 'todo')]
    V, Nv, UV0, Dd, Kk, F, BONE, PLANE = [], [], [], [], [], [], [], []
    xmin, xmax = float(O[:, 0].min()), float(O[:, 0].max())
    zmin, zmax = float(O[:, 1].min()), float(O[:, 1].max())
    pieces_tris = {}
    for bone, g, cs in PIECES:
        rr = rows_of(g)
        closed = cs == 'todo'
        cols = list(range(NT)) if closed else COLS[cs] if cs != 'atras' else [j % NT for j in COLS[cs]]
        idx = {}
        nf0 = len(F)
        for i in rr:
            if degen[i]:
                jlist = [cols[0]]
            else:
                jlist = cols
            for j in jlist:
                idx[(i, j)] = len(V)
                p = G[i, j]; n = Nn[i, j]
                V.append(W2B(*p)); Nv.append((n[0], -n[2], n[1]))
                UV0.append(((p[0] - xmin) / (xmax - xmin), (zmax - p[2]) / (zmax - zmin)))
                Dd.append(rows[i]['d']); Kk.append(rows[i]['kind']); BONE.append(bone); PLANE.append(g == 'plano')
        ncol = len(cols) if closed else len(cols) - 1
        for a in range(len(rr) - 1):
            i, i2 = rr[a], rr[a + 1]
            for c in range(ncol):
                j, jn = cols[c], cols[(c + 1) % len(cols)]
                if degen[i]:
                    F.append((idx[(i, cols[0])], idx[(i2, jn)], idx[(i2, j)]))
                elif degen[i2]:
                    F.append((idx[(i, j)], idx[(i, jn)], idx[(i2, cols[0])]))
                else:
                    F.append((idx[(i, j)], idx[(i, jn)], idx[(i2, jn)], idx[(i2, j)]))
        pieces_tris[bone] = sum(len(f) - 2 for f in F[nf0:])
    V = np.array(V); Nv = np.array(Nv); NV = len(V)
    me = bpy.data.meshes.new('SK_ScanPlat_SC')
    me.from_pydata(V.tolist(), [], F)
    me.update()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    Dd = np.array(Dd, dtype=np.float32); Kk = np.array(Kk, dtype=np.float32)
    for name, data in (('UV0', np.array(UV0)[lv]), ('Distancia', np.stack([Dd[lv], np.zeros(len(lv))], 1)),
                       ('Zona', np.stack([Kk[lv], np.zeros(len(lv))], 1))):
        L = me.uv_layers.new(name=name); L.data.foreach_set('uv', np.asarray(data, dtype=np.float32).ravel())
    me.normals_split_custom_set_from_vertices([tuple(n) for n in Nv])
    mat = bpy.data.materials.new('M_ScanPlat_SC'); me.materials.append(mat)
    ob = Q.link(bpy.data.objects.new('SK_ScanPlat_SC', me))
    R['tris'] = dict(total=Q.tri_count(me), por_pieza=pieces_tris)
    R['caja_cm'] = [round(float(x) * 100, 2) for x in (V.max(0) - V.min(0))]
    st = Q.link(bpy.data.objects.new('SM_ScanPlat_SC', me.copy())); st.data.name = 'SM_ScanPlat_SC'

    # ---------------------------------------------------------------- the rig: root + one bone per half (pivot = web PIV)
    Wh, Dh, Hh = P['width'] / 4, P['depth'] / 4, P['height']
    PIV = dict(base_L=(-Wh, -Hh * 0.85, cz), base_R=(Wh, -Hh * 0.85, cz), costado_atras=(0, -Hh * 0.4, cz - Dh),
               costado_frente=(0, -Hh * 0.4, cz + Dh), marco_L=(-Wh, 0, cz), marco_R=(Wh, 0, cz))
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.05)]
    for h in HALVES:
        bones.append(dict(name=h['name'], matrix=Matrix.Translation(Vector(W2B(*PIV[h['name']]))), length=0.03, parent='root'))
    rig = Q.build_rig('SK_ScanPlat_SC_Rig', bones)
    BONE = np.array(BONE)
    Q.skin(ob, rig, {b['name']: (BONE == b['name']).astype(float) for b in bones})

    # ---------------------------------------------------------------- the plane's growth → morph targets
    E0 = P
    R0 = max(2.0, (P['depth'] / 2 - E0['trayD']) * 0.82)
    HX = max(0.0, P['width'] / 2 - E0['trayD'] - R0)
    PLANE = np.array(PLANE)
    pidx = np.nonzero(PLANE)[0]
    # web position of the plane vertices + the step distance of their column (by direction from the center)
    Pw = np.stack([V[pidx, 0] * 100, V[pidx, 2] * 100, -V[pidx, 1] * 100], 1)     # back to web cm (x, y, z)
    ang_s = np.arctan2(O[:, 1] - N[:, 1] * P['trayD'] - cz, O[:, 0] - N[:, 0] * P['trayD'])

    def pill(dx, dz, rr, hx):
        t1_ = rr / max(abs(dz), 1e-4)
        if abs(t1_ * dx) <= hx:
            return t1_
        ex = math.copysign(hx, dx) if dx != 0 else hx
        de = dx * ex
        return de + math.sqrt(max(de * de - ex * ex + rr * rr, 0.0))

    vx, vz = Pw[:, 0], Pw[:, 2] - cz
    Lr = np.hypot(vx, vz)
    av = np.arctan2(vz, vx)
    Sv = np.interp(av, np.sort(ang_s), Sd[np.argsort(ang_s)], period=2 * math.pi)
    Bv = np.maximum(Lr, Sv)                       # (rows just outside the step end exactly in place)

    def plane_at(pp):
        pgx = R0 * back(clamp01(pp / 0.38), 0.8)
        e = clamp01((pp - 0.32) / 0.38); pgy = HX * (1 - (1 - e) ** 3)
        pgz, pgw = smooth(0.62, 1.0, pp), smooth(0.0, 0.25, pp)
        out = Pw.copy()
        for k in range(len(pidx)):
            L = Lr[k]
            if L < 1e-4:
                continue
            dx, dz = vx[k] / L, vz[k] / L
            Fv = (1 - pgz) * min(pill(dx, dz, pgx, pgy), Bv[k]) + pgz * Bv[k]
            Lp = min(L, Fv)
            out[k, 0] = dx * Lp; out[k, 2] = cz + dz * Lp
        out[:, 1] -= (1 - pgw) * 0.8
        co = V.copy()
        co[pidx] = np.stack([out[:, 0] * 0.01, -out[:, 2] * 0.01, out[:, 1] * 0.01], 1)
        return co

    # key frames of the growth: start from PP_KEYS and split the worst interval until the linear blend is within 2.5 mm
    keys = list(PP_KEYS)
    cache = {}

    def at(pp):
        if pp not in cache:
            cache[pp] = plane_at(pp)
        return cache[pp]

    def err(a_, b_):
        return float(np.max(np.linalg.norm(0.5 * (at(a_) + at(b_)) - at(0.5 * (a_ + b_)), axis=1)))
    while len(keys) < 40:
        KK = keys + [1.0]
        es = [err(KK[k], KK[k + 1]) for k in range(len(keys))]
        w = int(np.argmax(es))
        if es[w] < 0.0025:
            break
        keys.insert(w + 1, round(0.5 * (KK[w] + KK[w + 1]), 5))
    PP_KEYS[:] = keys
    ob.shape_key_add(name='Basis', from_mix=False)
    names = []
    for k, pp in enumerate(PP_KEYS):
        nm = f'plano_{k:02d}'
        sk = ob.shape_key_add(name=nm, from_mix=False)
        sk.data.foreach_set('co', at(pp).astype(np.float32).ravel())
        sk.slider_min, sk.slider_max = 0.0, 1.0
        drv = sk.driver_add('value').driver; drv.type = 'AVERAGE'
        var = drv.variables.new(); var.name = 'w'; var.type = 'SINGLE_PROP'
        var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig; var.targets[0].data_path = f'["{nm}"]'
        rig[nm] = 0.0
        names.append(nm)
    me.shape_keys.use_relative = True
    PK = PP_KEYS + [1.0]
    errs = []
    for k in range(len(PP_KEYS)):
        errs.append(err(PK[k], PK[k + 1]))
    R['error_mezcla_mm'] = round(max(errs) * 1000, 2)

    def clock_props(T):
        pp = clamp01((T - PLANE_T[0]) / (PLANE_T[1] - PLANE_T[0]))
        ws = np.zeros(len(PP_KEYS))
        if pp < 1.0:
            j = max(q_ for q_ in range(len(PP_KEYS)) if PK[q_] <= pp)
            a_ = (pp - PK[j]) / (PK[j + 1] - PK[j])
            ws[j] = 1 - a_
            if j + 1 < len(PP_KEYS):
                ws[j + 1] = a_
        return {nm: float(w) for nm, w in zip(names, ws)}

    def clock_pose(T):
        mats = {'root': Matrix.Identity(4)}
        for h in HALVES:
            p = clamp01((T - h['t'][0]) / (h['t'][1] - h['t'][0]))
            s = max(back(p, 1.25), 1e-4)
            k_ = 1 - back(p, 0.55)
            off = Vector(W2B(*[c * k_ for c in h['frm']]))
            ax = Vector(W2B(*h['axis'])) * 100.0
            rot = Quaternion(ax.normalized(), math.radians(h['ang'] * (1 - back(p, 0.9))))
            piv = Vector(W2B(*PIV[h['name']]))
            mats[h['name']] = Matrix.Translation(piv + off) @ rot.to_matrix().to_4x4() @ Matrix.Scale(s, 4)
        return mats

    bpy.context.scene.render.fps = Q.FPS
    order = [['root'], [h['name'] for h in HALVES]]
    nA, nD = int(round(ASM_TIME * Q.FPS)), int(round(DIS_TIME * Q.FPS))
    cA = lambda f: ASM_END * f / nA
    cD = lambda f: ASM_END * (1 - f / nD)
    Q.key_action(rig, 'A_ScanPlat_Armado_SC', nA, lambda f: clock_pose(cA(f)), order, lambda f: clock_props(cA(f)))
    Q.key_action(rig, 'A_ScanPlat_Desarmado_SC', nD, lambda f: clock_pose(cD(f)), order, lambda f: clock_props(cD(f)))
    for nm in names:
        rig[nm] = 0.0
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)

    # ---------------------------------------------------------------- the rings of light: a flat band from the edge outward
    REACH = 18.0
    rv, ruv, rf = [], [], []
    for i, r in enumerate((0.0, REACH)):
        for j in range(NT):
            o_, n_ = O[j], N[j]
            rv.append(W2B(o_[0] + n_[0] * (r + 0.05), -P['trayDepth'], o_[1] + n_[1] * (r + 0.05))); ruv.append((r, 0.0))
    for j in range(NT):
        jn = (j + 1) % NT
        rf.append((j, NT + j, NT + jn, jn))
    rme = bpy.data.meshes.new('SM_ScanPlatAros_SC'); rme.from_pydata(rv, [], rf); rme.update()
    if rme.polygons[0].normal.z < 0:
        rme.flip_normals()
    lv2 = np.zeros(len(rme.loops), dtype=np.int32); rme.loops.foreach_get('vertex_index', lv2)
    Lr_ = rme.uv_layers.new(name='UV0'); Lr_.data.foreach_set('uv', np.asarray(ruv, dtype=np.float32)[lv2].ravel())
    rme.materials.append(bpy.data.materials.new('M_ScanPlatAros_SC'))
    rings = Q.link(bpy.data.objects.new('SM_ScanPlatAros_SC', rme))

    # ---------------------------------------------------------------- the hands: one signed-distance texture in UV0
    hj = json.load(open(os.path.join(WEB, 'hand_sdf.json'), encoding='utf-8'))
    hs = np.fromfile(os.path.join(WEB, 'hand_sdf.bin'), dtype=np.float32).reshape(hj['h'], hj['w'])
    TW, TH, RANGE = 2048, 1024, 1.2

    def sd_tex(qx, qy):       # hand-local cm (x right, y toward the fingers) → cm, bilinear like the web sampler
        px = hj['originCol'] + qx / hj['cmPerPx']; py = hj['originRow'] - qy / hj['cmPerPx']
        out = (px < -0.5) | (py < -0.5) | (px > hj['w'] - 0.5) | (py > hj['h'] - 0.5)
        x0 = np.clip(np.floor(px), 0, hj['w'] - 1).astype(int); y0 = np.clip(np.floor(py), 0, hj['h'] - 1).astype(int)
        x1 = np.clip(x0 + 1, 0, hj['w'] - 1); y1 = np.clip(y0 + 1, 0, hj['h'] - 1)
        fx = np.clip(px - np.floor(px), 0, 1); fy = np.clip(py - np.floor(py), 0, 1)
        v = (hs[y0, x0] * (1 - fx) * (1 - fy) + hs[y0, x1] * fx * (1 - fy) + hs[y1, x0] * (1 - fx) * fy + hs[y1, x1] * fx * fy)
        return np.where(out, 3.0, v)

    uu = (np.arange(TW) + 0.5) / TW; vv = 1 - (np.arange(TH) + 0.5) / TH      # image row 0 = v 1 = the back
    X = xmin + uu[None, :] * (xmax - xmin); Z = zmax - vv[:, None] * (zmax - zmin)
    X = np.broadcast_to(X, (TH, TW)); Z = np.broadcast_to(Z, (TH, TW))
    sc_, hgap, turn, fwd = P['handScale'], P['handGap'] * 0.5, math.radians(P['handTurn']), P['handFwd']
    ct, stn = math.cos(-turn), math.sin(-turn)

    def rot(qx, qy):
        return ct * qx - stn * qy, stn * qx + ct * qy
    qRx, qRy = rot(X - hgap, fwd - Z); qLx, qLy = rot(-(X + hgap), fwd - Z)
    sd = np.minimum(sd_tex(qRx / sc_, qRy / sc_) * sc_, sd_tex(qLx / sc_, qLy / sc_) * sc_)
    enc = np.clip(0.5 + sd / (2 * RANGE), 0, 1)
    write_png_gray(os.path.join(DST, 'T_ScanPlat_Manos.png'), np.round(enc * 255).astype(np.uint8))   # row 0 = top = the back
    R['manos_cm2'] = round(float((sd < 0).sum()) * ((xmax - xmin) / TW) * ((zmax - zmin) / TH), 1)

    # ---------------------------------------------------------------- export
    for o in list(bpy.context.scene.objects):
        o.hide_set(o not in (ob, rig, st, rings))
    Q.export_fbx(os.path.join(DST, 'SK_ScanPlat_SC.fbx'), [rig, ob], anim=True)
    Q.export_fbx(os.path.join(DST, 'SM_ScanPlat_SC.fbx'), [st], anim=False)
    Q.export_fbx(os.path.join(DST, 'SM_ScanPlatAros_SC.fbx'), [rings], anim=False)

    def hexs(c):
        return '#' + ''.join(f'{int(round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))):02X}' for x in c)
    info = dict(
        fuente='web/scan-lab (body.js, main.js, shaders.js) + preset ' + os.path.basename(PRESET),
        unidades='Blender: metros. Unreal: cm.',
        ejes='Blender: X a lo ancho, -Y hacia la persona, Z arriba. Unreal (espeja Y): la persona en +Y.',
        origen='en la cara blanca (y = 0 de la web), x = 0, z = 0 de la web; el centro del contorno está en y = %.2f cm (Blender)' % (-cz),
        caja_cm=R['caja_cm'], tris=R['tris'], columnas=NT, filas=nr,
        efectivo=dict(trayD=round(P['trayD'], 4), edgeR=round(P['edgeR'], 4), hairGap=round(P['hairGap'], 4), dFoot=round(P['trayD'] + 0.1, 4),
                      hairline_d=round(P['trayD'] - P['hairGap'], 4)),
        huesos={h['name']: dict(pivote_cm_blender=[round(c * 100, 2) for c in W2B(*PIV[h['name']])], tiempos_reloj_s=h['t'],
                                desde_cm_blender=[round(c * 100, 2) for c in W2B(*h['frm'])], eje_blender=list(W2B(*h['axis'])), giro_grados=h['ang'])
                for h in HALVES},
        plano=dict(tiempos_reloj_s=PLANE_T, morphs=names, progreso_de_cada_morph=PP_KEYS, R0_cm=round(R0, 2), HX_cm=round(HX, 2),
                   error_mezcla_mm=R['error_mezcla_mm']),
        reloj=dict(fin=ASM_END, armado_s=ASM_TIME, desarmado_s=DIS_TIME, cuadros_armado=nA, cuadros_desarmado=nD, fps=Q.FPS),
        textura_manos=dict(archivo='T_ScanPlat_Manos.png', tam=[TW, TH], rango_cm=RANGE, decodificar='sd_cm = (R - 0.5) * %.1f' % (2 * RANGE),
                           uv0='u = (x - %.3f) / %.3f ; v (Blender) = (zmax - z) / (zmax - zmin): la fila de arriba de la imagen es el fondo' % (xmin, xmax - xmin)),
        colores={k: hexs(P[k]) for k in ('sFace', 'sBand', 'sJoint', 'sBase', 'sLam', 'sWell', 'sShadow', 'cLight', 'cScan')},
        parametros={k: P[k] for k in ('sinkDepth', 'sinkHz', 'sinkDamp', 'glowOn', 'edgeGlow', 'glowRest', 'fadeOut', 'wakeTime', 'scanTime', 'passes',
                                      'barW', 'ribbonRest', 'ribbonOn', 'ringEvery', 'ringSpeed', 'ringWidth', 'ringAlpha', 'ringFade', 'lineW',
                                      'handOuter', 'handOuterStr', 'lineRest', 'lineLit', 'hairW', 'ribbonW', 'trayShade', 'tilt')},
        aros=dict(alcance_cm=REACH, tris=len(rf) * 2))
    with open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    for o in list(bpy.context.scene.objects):
        o.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'ScanPlat_Quest.blend'))
    R['morphs'] = len(names); R['s'] = round(time.time() - T0, 1); R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('REPORT', json.dumps(R, ensure_ascii=False)[:3000])
