# gen_sensor_v4.py — PROPUESTA v4 (2026-11-21): "piedra en capas".
# Un solo guijarro continuo (sin ala ni tapa encima), partido en tres capas por juntas INCLINADAS, como estratos:
#   arriba   el agarre (azul grisáceo), separado por una hendidura con la cinta de luz
#   medio    el cuerpo blanco cálido
#   abajo    la pieza de contacto (azul pálido) con el centro saliente lechoso y su anillo de luz
# Las juntas son planos inclinados que cortan la piedra; la ranura se mide por distancia SOBRE la superficie
# (f / |grad_superficie f|) para que tenga el mismo ancho en todo el recorrido. Las ranuras tienen material oscuro
# propio: en Quest (unlit) la profundidad se pinta.
# Uso: blender --background --factory-startup --python gen_sensor_v4.py -- <dir_salida> <muestras> [vistas]
import bpy, bmesh, sys, math, os, json, time, traceback
import numpy as np
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), '..', 'renders')
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5']
RES = (1400, 1050)
os.makedirs(OUT, exist_ok=True)
REPORT = {}

P = dict(
    a=58.0, b=46.0, n=2.2, egg=0.08,            # planta: 116 x 92, gota suave (θ=0 = atrás)
    zE=15.0, Htop=23.0, ptop=2.25, lean=3.0,     # cúpula
    rBot=12.0,                                   # canto de abajo, bien redondo (piedra)
    lensFrac=0.40, lensRise=1.8, lensDome=2.4, lensGapW=1.2, lensGapD=1.0,
    # juntas: z = z0 + tx*x + ty*y (mm); ancho y hondo de la ranura; 'light' = la ranura lleva luz en el fondo
    seams=[dict(name='cap', z0=27.0, tx=-0.09, ty=0.03, w=2.0, d=1.6, light=True),
           dict(name='base', z0=7.5, tx=0.06, ty=-0.02, w=0.55, d=0.5, light=False)],
)
NTH = 320
# ondas de energía desde la cara de contacto (una malla translúcida, como SM_BioSensorWaves_SC)
W = dict(length=60.0, flare=0.75, flareP=1.0, rows=140,
         count=6.0, sigma=0.012, fadeIn=0.12, fadeOut0=0.35, opacity=0.75, strength=2.8, color='#B4C8FF')
META = {}
COL = dict(Body='#EEEBE6', Grip='#9DAACB', Band='#B3C2E6', Gap='#2E3446', Light='#A9C1FF', Lens='#DCE4F4')
MATS = ['Body', 'Grip', 'Band', 'Gap', 'Light', 'Lens']
MI = {k: i for i, k in enumerate(MATS)}

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def box(x, c, hw, e):
    return ss(c - hw - e, c - hw + e, x) - ss(c + hw - e, c + hw + e, x)

def R_outline(th):
    c = np.abs(np.cos(th)) / P['a']
    s = np.abs(np.sin(th)) / P['b']
    return (c ** P['n'] + s ** P['n']) ** (-1.0 / P['n']) * (1.0 + P['egg'] * np.cos(th))

TH = np.linspace(0, 2 * np.pi, NTH, endpoint=False)
RT = R_outline(TH)
RREF = float(np.mean(RT))

def fillet_path(pts, radii, step=0.02):
    P_ = [np.array(p, float) for p in pts]
    out = [P_[0]]
    for i in range(1, len(P_) - 1):
        p0, p1, p2 = P_[i - 1], P_[i], P_[i + 1]
        d1 = (p1 - p0) / np.linalg.norm(p1 - p0)
        d2 = (p2 - p1) / np.linalg.norm(p2 - p1)
        cr = d1[0] * d2[1] - d1[1] * d2[0]
        phi = math.acos(max(-1.0, min(1.0, float(d1 @ d2))))
        r = radii[i - 1]
        t = r * math.tan(phi / 2)
        A = p1 - d1 * t
        nrm = np.array([-d1[1], d1[0]]) if cr > 0 else np.array([d1[1], -d1[0]])
        C = A + nrm * r
        a0 = math.atan2(A[1] - C[1], A[0] - C[0])
        sweep = phi if cr > 0 else -phi
        k = max(2, int(abs(sweep) * r / step))
        out.append(A)
        for j in range(1, k + 1):
            aa = a0 + sweep * j / k
            out.append(C + r * np.array([math.cos(aa), math.sin(aa)]))
    out.append(P_[-1])
    return np.array(out)

def dense_profile():
    """Perfil denso (paso 0,025 mm) con la lente ya desplazada; sin diezmar."""
    Rr, zE = RREF, P['zE']
    u = np.linspace(0, np.pi / 2, 8000)
    rt = Rr * np.sin(u) ** (2 / P['ptop'])
    zt = zE + P['Htop'] * np.cos(u) ** (2 / P['ptop'])
    path = fillet_path([(Rr, zE), (Rr, 0.0), (0.0, 0.0)], [P['rBot']])
    rho = np.concatenate([rt, path[1:, 0]])
    z = np.concatenate([zt, path[1:, 1]])
    d = np.hypot(np.diff(rho), np.diff(z))
    ok = np.concatenate([[True], d > 1e-9])
    rho, z = rho[ok], z[ok]
    d = np.hypot(np.diff(rho), np.diff(z))
    s = np.concatenate([[0.0], np.cumsum(d)])
    ns = int(s[-1] / 0.025) + 1
    S = np.linspace(0, s[-1], ns)
    rho, z = np.interp(S, s, rho), np.interp(S, s, z)
    i_eq = int(np.argmax(rho))
    s_eq = float(S[i_eq])
    tr, tz = np.gradient(rho, S), np.gradient(z, S)
    tl = np.hypot(tr, tz) + 1e-12
    nr, nz = -tz / tl, tr / tl
    bottom = (S > s_eq) & (z < 0.02) & (rho < Rr - P['rBot'])
    s_face = float(S[np.where(bottom)[0][0]])
    rL = P['lensFrac'] * Rr
    w, e = P['lensGapW'], 0.3
    s1 = ss(rL - w / 2 - e, rL - w / 2 + e, rho)
    s2 = ss(rL + w / 2 - 0.08, rL + w / 2 + 0.08, rho)
    lens = P['lensRise'] + P['lensDome'] * (1 - (rho / rL) ** 2)
    D = np.where(bottom, lens * (1 - s1) - P['lensGapD'] * (s1 - s2), 0.0)
    rho2, z2 = rho + D * nr, z + D * nz
    rho2[0] = 0.0; rho2[-1] = 0.0
    pmat = np.full(ns, -1)
    pmat[bottom & (rho < rL - w / 2)] = MI['Lens']
    pmat[bottom & (np.abs(rho - rL) < w / 2)] = MI['Light']
    leanw = np.where(S <= s_eq, np.sin(np.pi * np.clip(rho / Rr, 0, 1)) * (1 - ss(0.85, 1.0, rho / Rr)), 0.0)
    return dict(S=S, rho=rho2, z=z2, lean=leanw, pmat=pmat, s_eq=s_eq, s_face=s_face)

def build():
    d = dense_profile()
    S = d['S']
    ns = len(S)
    # 1) dónde cruza cada junta, columna por columna (perfil denso, con la inclinación de la cúpula)
    rho_c = d['rho'][:, None]
    o = ss(0.55 * RREF, 0.8 * RREF, rho_c)
    rad = o * (RT[None, :] + rho_c - RREF) + (1 - o) * rho_c * RT[None, :] / RREF
    Xd = rad * np.cos(TH)[None, :]
    Yd = rad * np.sin(TH)[None, :]
    Zd = d['z'][:, None] + P['lean'] * d['lean'][:, None] * np.cos(TH)[None, :]
    cross = []
    for k, sm in enumerate(P['seams']):
        f = Zd - (sm['z0'] + sm['tx'] * Xd + sm['ty'] * Yd)
        start = 1 if k == 0 else int(np.searchsorted(S, d['s_eq']))
        sc = np.zeros(NTH)
        for j in range(NTH):
            i = int(np.argmax(f[start:, j] <= 0)) + start
            f0, f1 = f[i - 1, j], f[i, j]
            sc[j] = S[i - 1] + (S[i] - S[i - 1]) * f0 / (f0 - f1)
        cross.append(sc)
    c_cap, c_base = cross
    REPORT['seam_s_mm'] = dict(cap=[round(float(c_cap.min()), 1), round(float(c_cap.max()), 1)],
                               base=[round(float(c_base.min()), 1), round(float(c_base.max()), 1)], face=round(d['s_face'], 1))
    # 2) filas que SIGUEN las juntas: anclas por columna, cada tramo con la misma cantidad de filas en todas
    sm1, sm2 = P['seams']
    w1, w2 = sm1['w'], sm2['w']
    m1, m2 = w1 / 2 + 0.7, w2 / 2 + 0.6
    sf = d['s_face']
    ib = np.where(S >= sf)[0]
    zz, rr_ = d['z'][ib], d['rho'][ib]
    ang = np.unwrap(np.arctan2(np.gradient(zz), np.gradient(rr_)))
    pm = d['pmat'][ib]
    keep, last = [0], 0
    for i in range(1, len(ib) - 1):
        if pm[i] != pm[i - 1] or pm[i + 1] != pm[i] or abs(ang[i] - ang[last]) > math.radians(1.5) or (S[ib[i]] - S[ib[last]]) > 0.8:
            keep.append(i); last = i
    keep.append(len(ib) - 1)
    s_bottom = S[ib[np.array(keep)]]
    def seg(a, b, n):
        t = np.linspace(0, 1, n, endpoint=False)
        return a[None, :] + (b - a)[None, :] * t[:, None]
    zero, face = np.zeros(NTH), np.full(NTH, sf)
    rows = np.vstack([
        seg(zero, c_cap - m1, 150),
        seg(c_cap - m1, c_cap + m1, int(2 * m1 / 0.05)),
        seg(c_cap + m1, c_base - m2, 130),
        seg(c_base - m2, c_base + m2, int(2 * m2 / 0.05)),
        seg(c_base + m2, face, 70),
        np.repeat(s_bottom[:, None], NTH, axis=1),
    ])
    M = rows.shape[0]
    # 3) muestrear el perfil en esas filas y mapear a 3D
    rho = np.interp(rows, S, d['rho'])
    z = np.interp(rows, S, d['z'])
    lw = np.interp(rows, S, d['lean'])
    o = ss(0.55 * RREF, 0.8 * RREF, rho)
    rad = o * (RT[None, :] + rho - RREF) + (1 - o) * rho * RT[None, :] / RREF
    X = rad * np.cos(TH)[None, :]
    Y = rad * np.sin(TH)[None, :]
    Z = z + P['lean'] * lw * np.cos(TH)[None, :]
    Pg = np.stack([X, Y, Z], -1)
    Ti = np.zeros_like(Pg)
    Ti[1:-1] = Pg[2:] - Pg[:-2]
    Tj = np.roll(Pg, -1, axis=1) - np.roll(Pg, 1, axis=1)
    N = np.cross(Tj, Ti)
    N /= (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)
    ctr = np.array([0, 0, (Z.max() + Z.min()) / 2])
    if np.mean(np.sum((Pg[1:-1] - ctr) * N[1:-1], -1)) < 0:
        N = -N
    dc = rows - c_cap[None, :]
    db = rows - c_base[None, :]
    Dsp = -sm1['d'] * box(dc, 0.0, w1 / 2, 0.12) - sm2['d'] * box(db, 0.0, w2 / 2, 0.1)
    Dsp[0] = 0; Dsp[-1] = 0
    Pg = Pg + N * Dsp[..., None]
    # 4) materiales por cara, alineados con las filas
    def fm(A):
        return 0.25 * (A[:-1] + np.roll(A[:-1], -1, axis=1) + A[1:] + np.roll(A[1:], -1, axis=1))
    fc, fb, fs = fm(dc), fm(db), fm(rows)
    Fm = np.full(fc.shape, MI['Body'])
    Fm[fc < -w1 / 2] = MI['Grip']
    Fm[np.abs(fc) <= w1 / 2] = MI['Gap']
    if sm1['light']:
        Fm[np.abs(fc) < w1 * 0.27] = MI['Light']
    Fm[np.abs(fb) <= w2 / 2] = MI['Gap']
    Fm[fb > w2 / 2] = MI['Band']
    pmf = d['pmat'][np.clip(np.searchsorted(S, fs), 0, ns - 1)]
    Fm = np.where(pmf >= 0, pmf, Fm)
    # 5) malla
    verts = [tuple(Pg[0, 0])] + [tuple(v) for v in Pg[1:M - 1].reshape(-1, 3)] + [tuple(Pg[M - 1, 0])]
    last = len(verts) - 1
    def vi(i, j):
        return 1 + (i - 1) * NTH + (j % NTH)
    faces, fmat = [], []
    for j in range(NTH):
        faces.append((0, vi(1, j + 1), vi(1, j))); fmat.append(Fm[0, j])
    for i in range(1, M - 2):
        for j in range(NTH):
            faces.append((vi(i, j), vi(i, j + 1), vi(i + 1, j + 1), vi(i + 1, j))); fmat.append(Fm[i, j])
    for j in range(NTH):
        faces.append((vi(M - 2, j), vi(M - 2, j + 1), last)); fmat.append(Fm[M - 2, j])
    V = np.array(verts) * 0.001
    tri = []
    for f in faces:
        tri.append((f[0], f[1], f[2]))
        if len(f) == 4:
            tri.append((f[0], f[2], f[3]))
    T = np.array(tri)
    vol = float(np.einsum('ij,ij->i', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum() / 6.0)
    if vol < 0:
        faces = [tuple(reversed(f)) for f in faces]; vol = -vol
    lo, hi = V.min(0), V.max(0)
    V = V - (lo + hi) / 2
    ib2 = np.where(S >= d['s_face'])[0]
    k = ib2[np.argmin(np.abs(d['rho'][ib2] - P['lensFrac'] * RREF))]
    META.update(ctr=(lo + hi) / 2, ring_z=float(d['z'][k]), rL=float(P['lensFrac'] * RREF))
    me = bpy.data.meshes.new('SM_Sensor4_SC')
    me.from_pydata([tuple(v) for v in V], [], faces)
    me.update()
    me.polygons.foreach_set('material_index', np.array(fmat, dtype=np.int32))
    me.shade_smooth()
    ob = bpy.data.objects.new('SM_Sensor4_SC', me)
    bpy.context.scene.collection.objects.link(ob)
    REPORT['mesh'] = dict(rows=M, tris=len(tri), volume_cm3=round(vol * 1e6, 1), size_mm=[round(float(v) * 1000, 1) for v in (hi - lo)])
    return ob

def build_waves(parent):
    """Una manga abierta que sale del anillo de la lente hacia el cuerpo (-Z) y se abre de a poco.
    Cada anillo tiene la forma ORGÁNICA de la lente (mismo contorno escalado). UV: u alrededor, v a lo largo."""
    rL, z0 = META['rL'], META['ring_z']
    v = np.linspace(0, 1, W['rows'])
    rr = rL * (1 + W['flare'] * v ** W['flareP'])
    zz = z0 - 0.4 - W['length'] * v
    sh = np.array([0.0])
    verts, uvs = [], []
    NT = NTH
    for i in range(W['rows']):
        rad = rr[i] * RT / RREF
        for j in range(NT):
            verts.append((rad[j] * math.cos(TH[j]), rad[j] * math.sin(TH[j]), zz[i]))
    faces = []
    for i in range(W['rows'] - 1):
        for j in range(NT):
            a, b = i * NT + j, i * NT + (j + 1) % NT
            faces.append((a, b, b + NT, a + NT))
    V = np.array(verts) * 0.001 - META['ctr'][None, :]
    me = bpy.data.meshes.new('SM_Sensor4Waves_SC')
    me.from_pydata([tuple(x) for x in V], [], faces)
    me.update()
    uv = me.uv_layers.new(name='UV0')
    loops = []
    for f in faces:
        for vid in f:
            i, j = divmod(vid, NT)
            loops.append((j / NT, v[i]))
    uv.data.foreach_set('uv', np.array(loops, dtype=np.float32).ravel())
    me.shade_smooth()
    ob = bpy.data.objects.new('SM_Sensor4Waves_SC', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    # material: bandas gaussianas que viajan por v, con entrada y salida suaves (sin pulso)
    m = bpy.data.materials.new('M_S4_Waves')
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    def N(t, **kw):
        n = nt.nodes.new(t)
        for k, val in kw.items():
            setattr(n, k, val)
        return n
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], sep.inputs[0])
    tval = N('ShaderNodeValue'); tval.name = 'WAVE_TIME'; tval.outputs[0].default_value = 0.0
    mul = N('ShaderNodeMath', operation='MULTIPLY'); mul.inputs[1].default_value = W['count']
    nt.links.new(sep.outputs['Y'], mul.inputs[0])
    sub = N('ShaderNodeMath', operation='SUBTRACT'); nt.links.new(mul.outputs[0], sub.inputs[0]); nt.links.new(tval.outputs[0], sub.inputs[1])
    fr = N('ShaderNodeMath', operation='FRACT'); nt.links.new(sub.outputs[0], fr.inputs[0])
    c5 = N('ShaderNodeMath', operation='SUBTRACT'); c5.inputs[1].default_value = 0.5; nt.links.new(fr.outputs[0], c5.inputs[0])
    sq = N('ShaderNodeMath', operation='MULTIPLY'); nt.links.new(c5.outputs[0], sq.inputs[0]); nt.links.new(c5.outputs[0], sq.inputs[1])
    k2 = N('ShaderNodeMath', operation='MULTIPLY'); k2.inputs[1].default_value = -1.0 / (2 * W['sigma'] ** 2); nt.links.new(sq.outputs[0], k2.inputs[0])
    ex = N('ShaderNodeMath', operation='EXPONENT'); nt.links.new(k2.outputs[0], ex.inputs[0])
    fin = N('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); fin.inputs['From Min'].default_value = 0.0; fin.inputs['From Max'].default_value = W['fadeIn']
    nt.links.new(sep.outputs['Y'], fin.inputs['Value'])
    fout = N('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); fout.inputs['From Min'].default_value = W['fadeOut0']; fout.inputs['From Max'].default_value = 1.0
    fout.inputs['To Min'].default_value = 1.0; fout.inputs['To Max'].default_value = 0.0
    nt.links.new(sep.outputs['Y'], fout.inputs['Value'])
    e1 = N('ShaderNodeMath', operation='MULTIPLY'); nt.links.new(ex.outputs[0], e1.inputs[0]); nt.links.new(fin.outputs['Result'], e1.inputs[1])
    e2 = N('ShaderNodeMath', operation='MULTIPLY'); nt.links.new(e1.outputs[0], e2.inputs[0]); nt.links.new(fout.outputs['Result'], e2.inputs[1])
    e3 = N('ShaderNodeMath', operation='MULTIPLY'); e3.name = 'WAVE_OPACITY'; e3.inputs[1].default_value = W['opacity']; nt.links.new(e2.outputs[0], e3.inputs[0])
    em = N('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(W['color']), 1); em.inputs['Strength'].default_value = W['strength']
    tr = N('ShaderNodeBsdfTransparent')
    mx = N('ShaderNodeMixShader')
    nt.links.new(e3.outputs[0], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    me.materials.append(m)
    REPORT['waves'] = dict(tris=len(faces) * 2)
    return ob, tval

def plane_in_mesh(sm):
    cx, cy, cz = META['ctr']
    co = Vector((-cx, -cy, sm['z0'] / 1000.0 - cz))
    no = Vector((-sm['tx'], -sm['ty'], 1.0)).normalized()
    return co, no

def cut_piece(name, src, cuts, mat_list):
    """Copia la malla, la corta con planos (keep_pos = se queda con el lado de la normal) y tapa cada corte."""
    bm = bmesh.new(); bm.from_mesh(src)
    for co, no, keep_pos in cuts:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-7, plane_co=co, plane_no=no,
                               clear_inner=keep_pos, clear_outer=not keep_pos)
        bnd = [e for e in bm.edges if e.is_boundary]
        fr = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
        for f in fr['faces']:
            f.material_index = MI['Gap']; f.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mat_list:
        me.materials.append(m)
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    c = co.mean(0)
    me.transform(Matrix.Translation(Vector(tuple(-c))))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    REPORT.setdefault('pieces', {})[name] = len(me.polygons)
    return ob, Vector(tuple(c))

def back(p, k):
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2

def run_assembly(ob, waves, mats, sc, cam):
    ob.hide_render = True; waves.hide_render = True
    ml = [mats[k] for k in MATS]
    cap_co, cap_no = plane_in_mesh(P['seams'][0])
    base_co, base_no = plane_in_mesh(P['seams'][1])
    y0, ny = Vector((0, 0, 0)), Vector((0, 1, 0))
    x0, nx = Vector((0, 0, 0)), Vector((1, 0, 0))
    pcf, ccf = cut_piece('PIECE_CapFront', ob.data, [(cap_co, cap_no, True), (x0, nx, False)], ml)
    pcb, ccb = cut_piece('PIECE_CapBack', ob.data, [(cap_co, cap_no, True), (x0, nx, True)], ml)
    pb, cb = cut_piece('PIECE_Base', ob.data, [(base_co, base_no, False)], ml)
    pl, cl = cut_piece('PIECE_BodyL', ob.data, [(cap_co, cap_no, False), (base_co, base_no, True), (y0, ny, False)], ml)
    pr, cr = cut_piece('PIECE_BodyR', ob.data, [(cap_co, cap_no, False), (base_co, base_no, True), (y0, ny, True)], ml)
    root = bpy.data.objects.new('ASSEMBLY', None); sc.collection.objects.link(root)
    root.rotation_euler = Euler((0, 0, math.radians(120)))
    R = math.radians
    specs = [
        dict(ob=pb, c=cb, t0=0.00, t1=0.55, off=(0, 0, -0.045), rot=(0, 0, R(-55))),
        dict(ob=pl, c=cl, t0=0.12, t1=0.72, off=(-0.012, -0.062, -0.012), rot=(R(42), 0, R(-28))),
        dict(ob=pr, c=cr, t0=0.18, t1=0.78, off=(0.012, 0.062, -0.012), rot=(R(-42), 0, R(28))),
        dict(ob=pcf, c=ccf, t0=0.40, t1=1.00, off=(-0.05, 0, 0.045), rot=(0, R(-55), R(30))),
        dict(ob=pcb, c=ccb, t0=0.48, t1=1.08, off=(0.05, 0, 0.045), rot=(0, R(55), R(-30))),
    ]
    for sp in specs:
        sp['ob'].parent = root
    cam.location = (0.0, -0.66, 0.17)
    look_at(cam, (0, 0, 0.004)); cam.data.lens = 95
    light_b = next(n for n in mats['Light'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    fps = int(os.environ.get('S4_FPS', '30'))
    rx, ry = [int(v) for v in os.environ.get('S4_RES', '800x600').split('x')]
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    nfr = int(round(1.5 * fps))
    wnt = waves.data.materials[0].node_tree
    wop, wtm = wnt.nodes['WAVE_OPACITY'], wnt.nodes['WAVE_TIME']
    wop.inputs[1].default_value = 0.0
    outdir = os.path.join(OUT, 'assembly'); os.makedirs(outdir, exist_ok=True)
    for fi in range(1, nfr + 1):
        t = fi / fps
        for sp in specs:
            p = min(1.0, max(0.0, (t - sp['t0']) / (sp['t1'] - sp['t0'])))
            o = sp['ob']
            if p <= 0.0:
                o.hide_render = True; continue
            o.hide_render = False
            sc_ = max(0.0, back(p, 1.25))
            q = back(p, 0.55)
            r = back(p, 0.9)
            off = Vector(sp['off'])
            o.location = sp['c'] + off * (1.0 - q)
            o.rotation_euler = Euler(tuple(a * (1.0 - r) for a in sp['rot']))
            o.scale = (sc_, sc_, sc_)
        e = max(0.0, min(1.0, (t - 1.02) / 0.36))
        light_b.inputs['Emission Strength'].default_value = 5.0 * e * e * (3 - 2 * e)
        sc.render.filepath = os.path.join(outdir, f'arma_{fi:03d}.png')
        bpy.ops.render.render(write_still=True)
    REPORT['assembly_frames'] = nfr
    # después del armado, en el mismo plano: las ondas nacen de la cara de contacto
    tail = float(os.environ.get('S4_TAIL', '0'))
    if tail > 0:
        waves.parent = root
        waves.hide_render = False
        n2 = int(round(tail * fps))
        for k in range(1, n2 + 1):
            t = k / fps
            e = max(0.0, min(1.0, (t - 0.1) / 0.6))
            wop.inputs[1].default_value = W['opacity'] * e * e * (3 - 2 * e)
            wtm.outputs[0].default_value = (t / 1.1) % 1.0
            sc.render.filepath = os.path.join(outdir, f'arma_{nfr + k:03d}.png')
            bpy.ops.render.render(write_still=True)
        REPORT['tail_frames'] = n2

def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def principled(name, color, rough, spec=0.3, sss=0.0, sheen=0.0, emis=None, emis_str=0.0, bump=0.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.7, 0.5)
        b.inputs['Subsurface Scale'].default_value = 0.002
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Roughness'].default_value = 0.6
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = emis_str
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 2600.0
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], tex.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.00002
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m

def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()

def area(name, loc, size, energy, color):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = energy; L.color = color
    ob = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; look_at(ob, (0, 0, 0))
    return ob

def world(bg_hex, amb_hex, amb):
    w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w
    if w.node_tree is None:
        w.use_nodes = True
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    for n in list(nt.nodes):
        if n.name != out.name:
            nt.nodes.remove(n)
    lp = nt.nodes.new('ShaderNodeLightPath')
    b1 = nt.nodes.new('ShaderNodeBackground'); b1.inputs['Color'].default_value = (*srgb(amb_hex), 1); b1.inputs['Strength'].default_value = amb
    b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs['Color'].default_value = (*srgb(bg_hex), 1); b2.inputs['Strength'].default_value = 1.0
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    nt.links.new(b1.outputs['Background'], mx.inputs[1]); nt.links.new(b2.outputs['Background'], mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])

try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences
        pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException as ex:
        REPORT['gpu_error'] = repr(ex)
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.view_settings.view_transform = 'AgX'
    mats = {
        'Body': principled('M_S4_Body', srgb(COL['Body']), 0.62, spec=0.3, sss=0.12, bump=0.25),
        'Grip': principled('M_S4_Grip', srgb(COL['Grip']), 0.78, spec=0.2, sheen=0.35, bump=0.15),
        'Band': principled('M_S4_Band', srgb(COL['Band']), 0.8, spec=0.2, sheen=0.35, bump=0.12),
        'Gap': principled('M_S4_Gap', srgb(COL['Gap']), 0.9, spec=0.1),
        'Light': principled('M_S4_Light', srgb(COL['Light']), 0.5, spec=0.2, emis=srgb(COL['Light']), emis_str=5.0),
        'Lens': principled('M_S4_Lens', srgb(COL['Lens']), 0.5, spec=0.3, sss=0.4),
    }
    ob = build()
    for k in MATS:
        ob.data.materials.append(mats[k])
    waves, wtime = build_waves(ob)
    world('#3F4451', '#9AA3BD', 0.16)
    lights = [area('KEY', (-0.55, -0.45, 0.6), 0.6, 18, (1.0, 0.975, 0.95)),
              area('FILL', (0.6, -0.35, 0.15), 0.8, 4, (0.8, 0.86, 1.0)),
              area('RIM', (0.2, 0.65, 0.35), 0.5, 16, (0.9, 0.93, 1.0))]
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam)
    cam.location = (0.0, -0.62, 0.2); look_at(cam, (0, 0, 0)); cd.lens = 100; sc.camera = cam
    if os.environ.get('S4_ASSEMBLY'):
        run_assembly(ob, waves, mats, sc, cam)
        VIEWS = []
    if os.environ.get('S4_EXPORT'):
        VIEWS = []
    ob.rotation_mode = 'ZXY'
    views = {
        '1': ('tres_cuartos', (0, 0, math.radians(120))),
        '2': ('perfil', (math.radians(-17), 0, math.radians(180))),
        '3': ('cara_de_contacto', (math.radians(-145), 0, math.radians(-150))),
        '4': ('desde_arriba', (math.radians(72), 0, math.radians(-90))),
        '5': ('sin_luz', (0, 0, math.radians(120))),
        '6': ('ondas_perfil', (math.radians(-17), 0, math.radians(180))),
        '7': ('ondas_desde_abajo', (math.radians(-118), 0, math.radians(-150))),
        '8': ('ondas_de_lado', None),
    }
    GIF = os.environ.get('S4_GIF')
    for k in VIEWS:
        nm, rot = views[k]
        waves.hide_render = int(k) < 6
        if k == '8':
            # sostenido de lado, la cara de contacto apuntando hacia atrás a la derecha (hacia "el cuerpo")
            ob.rotation_mode = 'XYZ'
            ob.rotation_euler = Euler((math.radians(90), 0, math.radians(-55)))
        else:
            ob.rotation_mode = 'ZXY'
            ob.rotation_euler = Euler(rot)
        if GIF and k == GIF:
            nfr = 24
            sc.render.resolution_x, sc.render.resolution_y = 800, 600
            for fi in range(nfr):
                wtime.outputs[0].default_value = fi / nfr
                p = os.path.join(OUT, 'gif', f'{nm}_{fi:03d}.png'); os.makedirs(os.path.dirname(p), exist_ok=True)
                sc.render.filepath = p
                bpy.ops.render.render(write_still=True)
            sc.render.resolution_x, sc.render.resolution_y = RES
            wtime.outputs[0].default_value = 0.35
            continue
        wtime.outputs[0].default_value = 0.35
        if k == '5':
            for L in lights:
                L.hide_render = True
            world('#3F4451', '#000000', 0.0)
            for kk, m in mats.items():
                b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                b.inputs['Emission Color'].default_value = (*srgb(COL[kk]), 1)
                b.inputs['Emission Strength'].default_value = 1.0 if kk != 'Light' else 2.0
        p = os.path.join(OUT, f'sensor_v4_{k}_{nm}.png'); sc.render.filepath = p
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
    ob.rotation_euler = (0, 0, 0)
    if os.environ.get('S4_EXPORT'):
        # listo para importar en Unreal: malla baja + esqueleto + armado/desarmado + texturas + ondas (export_sensor4.py)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import export_sensor4
        export_sensor4.run(globals(), ob, mats)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'Sensor_v4.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('S4_REPORT ' + json.dumps(REPORT))
