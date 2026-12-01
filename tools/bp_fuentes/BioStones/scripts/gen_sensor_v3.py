# gen_sensor_v3.py — PROPUESTA v3 (2026-11-21): el sensor como objeto EN PIEZAS que se lee sin luz directa.
# Beltrán sobre la v2: "desde arriba solo veo algo blanco y liso; tiene que tener hendiduras que marquen la estructura,
# que se vea hecho de piezas, que se sienta que lo sostenemos y que hay una cara que va al estómago; en VR no hay luz
# directa, la geometría tiene que dar profundidad". Vuelve a la estructura de su sensor original (borde, cinta de luz en
# hendidura, centro saliente, media esfera para agarrar), hecha orgánica:
#   CUERPO   disco orgánico (planta en gota suave), borde redondeado, ranura de bisel arriba, junta en el canto.
#   AGARRE   una piedra de otro tono encastrada en un pozo del cuerpo; la luz vive en el fondo del pozo y se ve por la
#            hendidura que la rodea.
#   CONTACTO la pieza de abajo (azul pálido) con el centro saliente (lente lechosa) y un anillo de luz alrededor.
# Las ranuras tienen su propio material oscuro: en Quest (unlit) la profundidad se pinta, no la da la luz.
# Uso: blender --background --factory-startup --python gen_sensor_v3.py -- <dir_salida> <muestras> [vistas]
import bpy, sys, math, os, json, time, traceback
import numpy as np
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), '..', 'renders')
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5']
RES = (1400, 1050)
os.makedirs(OUT, exist_ok=True)
REPORT = {}

# ---------------------------------------------------------------- parámetros (mm)
P = dict(
    a=60.0, b=50.0, n=2.3, egg=0.06,           # planta del cuerpo: 120 x 100
    zTop=19.0, rimDrop=6.0, rRim=7.0, rBot=4.0, crownR=12.0,
    wellFrac=0.70, wellD=5.5, gap=1.3, shiftX=3.0,      # el agarre (y su pozo) corrido hacia atrás          # pozo del agarre (radio como fracción) y hendidura alrededor
    bezelIn=7.0, grooveW=0.6, grooveD=0.6,     # ranura de bisel (desde el canto hacia adentro)
    zPart=6.0,                                  # junta del canto: abajo empieza la pieza de contacto
    gripH=13.0, gripLift=2.0, gripP=2.1, gripLean=2.0,   # agarre: alto de la cúpula, hombro sobre el cuerpo, forma
    lensFrac=0.42, lensRise=2.0, lensDome=2.5, lensGapW=1.2, lensGapD=1.0,   # centro saliente hacia el estómago
)
NTH = 288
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

def resample(rho, z, step=0.025):
    d = np.hypot(np.diff(rho), np.diff(z))
    ok = np.concatenate([[True], d > 1e-9])
    rho, z = rho[ok], z[ok]
    d = np.hypot(np.diff(rho), np.diff(z))
    s = np.concatenate([[0.0], np.cumsum(d)])
    ns = int(s[-1] / step) + 1
    S = np.linspace(0, s[-1], ns)
    rho, z = np.interp(S, s, rho), np.interp(S, s, z)
    tr, tz = np.gradient(rho, S), np.gradient(z, S)
    tl = np.hypot(tr, tz) + 1e-12
    return S, rho, z, -tz / tl, tr / tl

def decimate(rho2, z2, mat):
    ns = len(rho2)
    ang = np.unwrap(np.arctan2(np.gradient(z2), np.gradient(rho2)))
    sarc = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(rho2), np.diff(z2)))])
    keep, last = [0], 0
    for i in range(1, ns - 1):
        if mat[i] != mat[i - 1] or mat[i + 1] != mat[i]:
            keep.append(i); last = i; continue
        if abs(ang[i] - ang[last]) > math.radians(1.5) or (sarc[i] - sarc[last]) > 0.8:
            keep.append(i); last = i
    keep.append(ns - 1)
    keep = np.array(keep)
    segmat = np.array([mat[(keep[k] + keep[k + 1]) // 2] for k in range(len(keep) - 1)])
    return keep, segmat

# ---------------------------------------------------------------- perfiles
def body_profile():
    zT, Rr = P['zTop'], RREF
    rw = P['wellFrac'] * Rr
    zf = zT - P['wellD']
    pts = [(0.0, zf), (rw, zf), (rw, zT), (0.5 * (rw + Rr), zT - 0.6), (Rr, zT - P['rimDrop']), (Rr, 0.0), (0.0, 0.0)]
    path = fillet_path(pts, [0.8, 1.0, P['crownR'], P['rRim'], P['rBot']])
    S, rho, z, nr, nz = resample(path[:, 0], path[:, 1])
    D = np.zeros_like(S)
    mat = np.full(len(S), MI['Body'])
    floor = (np.abs(z - zf) < 0.02) & (rho < rw - 0.5)
    wall = (np.abs(rho - rw) < 1.2) & (z > zf + 0.3) & (z < zT - 0.2)
    topsurf = (z > zT - P['rimDrop'] - P['rRim'] + 0.5) & (rho > rw + 0.8) & ~wall
    side = (np.abs(rho - Rr) < 0.05) & (z < zT - P['rimDrop'] - 0.5)
    bottom = (np.abs(z) < 0.02) & (rho < Rr - P['rBot'])
    # el fondo del pozo: la luz se ve por la hendidura; bajo el agarre, oscuro (no se ve)
    mat[floor] = MI['Gap']
    mat[floor & (rho > rw - P['gap'] - 2.5)] = MI['Light']
    mat[wall] = MI['Light']          # la hendidura alrededor del agarre es la cinta de luz
    # ranura de bisel arriba
    rb = Rr - P['bezelIn']
    g = topsurf & (np.abs(rho - rb) < 3)
    D = np.where(g, D - P['grooveD'] * box(rho, rb, P['grooveW'] / 2, 0.08), D)
    mat[g & (np.abs(rho - rb) < P['grooveW'] / 2)] = MI['Gap']
    # junta del canto: abajo la pieza de contacto
    iw = np.where(side)[0]
    sp = float(np.interp(P['zPart'], z[iw][::-1], S[iw][::-1]))
    D -= P['grooveD'] * box(S, sp, P['grooveW'] / 2, 0.08)
    after = S > sp
    mat[after] = MI['Band']
    mat[np.abs(S - sp) < P['grooveW'] / 2] = MI['Gap']
    # centro saliente (lente) con anillo de luz en su hendidura
    rL = P['lensFrac'] * Rr
    w, e = P['lensGapW'], 0.3
    s1 = ss(rL - w / 2 - e, rL - w / 2 + e, rho)
    s2 = ss(rL + w / 2 - 0.08, rL + w / 2 + 0.08, rho)
    lens = P['lensRise'] + P['lensDome'] * (1 - (rho / rL) ** 2)
    Dl = lens * (1 - s1) - P['lensGapD'] * (s1 - s2)
    D = np.where(bottom, D + Dl, D)
    mat[bottom & (rho < rL - w / 2)] = MI['Lens']
    mat[bottom & (np.abs(rho - rL) < w / 2) ] = MI['Light']
    rho2, z2 = rho + D * nr, z + D * nz
    rho2[0] = 0.0; rho2[-1] = 0.0
    keep, segmat = decimate(rho2, z2, mat)
    shw = np.where(z > 10.0, 1 - ss(rw + 0.5, rb - 1.0, rho), 0.0)
    return rho2[keep], z2[keep], np.zeros(len(keep)), segmat, shw[keep]

def grip_profile():
    zT = P['zTop']
    rg = P['wellFrac'] * RREF - P['gap']
    zE = zT + P['gripLift']
    zb = zT - P['wellD'] + 0.8
    u = np.linspace(0, np.pi / 2, 6000)
    rt = rg * np.sin(u) ** (2 / P['gripP'])
    zt = zE + P['gripH'] * np.cos(u) ** (2 / P['gripP'])
    path = fillet_path([(rg, zE), (rg, zb), (0.0, zb)], [1.0])
    rho = np.concatenate([rt, path[1:, 0]])
    z = np.concatenate([zt, path[1:, 1]])
    S, rho, z, nr, nz = resample(rho, z)
    mat = np.full(len(S), MI['Grip'])
    mat[z < zT - 0.3] = MI['Gap']       # lo que entra en el pozo, oscuro (contrasta con la luz)
    lean = np.where(z >= zE - 1e-6, np.sin(np.pi * np.clip(rho / rg, 0, 1)) * (1 - ss(0.85, 1.0, rho / rg)), 0.0)
    keep, segmat = decimate(rho, z, mat)
    return rho[keep], z[keep], lean[keep] * P['gripLean'], segmat, np.ones(len(keep))

# ---------------------------------------------------------------- malla
def mapping(rho):
    o = ss(0.45 * RREF, 0.75 * RREF, rho)[:, None]
    return o * (RT[None, :] + rho[:, None] - RREF) + (1 - o) * rho[:, None] * RT[None, :] / RREF

def make_mesh(name, rho, z, lean, segmat, shw):
    M = len(rho)
    rad = mapping(rho)
    X = rad * np.cos(TH)[None, :] + shw[:, None] * P['shiftX']
    Y = rad * np.sin(TH)[None, :]
    Z = z[:, None] + lean[:, None] * np.cos(TH)[None, :]
    verts = [(float(shw[0] * P['shiftX']), 0.0, float(z[0]))]
    verts += [tuple(v) for v in np.stack([X[1:M - 1], Y[1:M - 1], Z[1:M - 1]], -1).reshape(-1, 3)]
    verts.append((float(shw[-1] * P['shiftX']), 0.0, float(z[-1])))
    last = len(verts) - 1
    def vi(i, j):
        return 1 + (i - 1) * NTH + (j % NTH)
    faces, fmat = [], []
    for j in range(NTH):
        faces.append((0, vi(1, j + 1), vi(1, j))); fmat.append(segmat[0])
    for i in range(1, M - 2):
        for j in range(NTH):
            faces.append((vi(i, j), vi(i, j + 1), vi(i + 1, j + 1), vi(i + 1, j))); fmat.append(segmat[i])
    for j in range(NTH):
        faces.append((vi(M - 2, j), vi(M - 2, j + 1), last)); fmat.append(segmat[M - 2])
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
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], faces)
    me.update()
    me.polygons.foreach_set('material_index', np.array(fmat, dtype=np.int32))
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    REPORT[name] = dict(tris=len(tri), volume_cm3=round(vol * 1e6, 1))
    return ob, V

# ---------------------------------------------------------------- materiales y escena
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
        'Body': principled('M_S3_Body', srgb(COL['Body']), 0.62, spec=0.3, sss=0.12, bump=0.25),
        'Grip': principled('M_S3_Grip', srgb(COL['Grip']), 0.78, spec=0.2, sheen=0.35, bump=0.15),
        'Band': principled('M_S3_Band', srgb(COL['Band']), 0.8, spec=0.2, sheen=0.35, bump=0.12),
        'Gap': principled('M_S3_Gap', srgb(COL['Gap']), 0.9, spec=0.1),
        'Light': principled('M_S3_Light', srgb(COL['Light']), 0.5, spec=0.2, emis=srgb(COL['Light']), emis_str=5.0),
        'Lens': principled('M_S3_Lens', srgb(COL['Lens']), 0.5, spec=0.3, sss=0.4),
    }
    body, Vb = make_mesh('SM_Sensor3_Body_SC', *body_profile())
    grip, Vg = make_mesh('SM_Sensor3_Grip_SC', *grip_profile())
    for ob in (body, grip):
        for k in MATS:
            ob.data.materials.append(mats[k])
    allV = np.vstack([Vb, Vg])
    lo, hi = allV.min(0), allV.max(0)
    REPORT['size_mm'] = [round(float(v) * 1000, 1) for v in (hi - lo)]
    ctr = (lo + hi) / 2
    root = bpy.data.objects.new('SENSOR3', None); sc.collection.objects.link(root)
    for ob in (body, grip):
        ob.data.transform(Matrix.Translation(Vector(-ctr)))
        ob.parent = root
    world('#3F4451', '#9AA3BD', 0.16)
    lights = [area('KEY', (-0.55, -0.45, 0.6), 0.6, 18, (1.0, 0.975, 0.95)),
              area('FILL', (0.6, -0.35, 0.15), 0.8, 4, (0.8, 0.86, 1.0)),
              area('RIM', (0.2, 0.65, 0.35), 0.5, 16, (0.9, 0.93, 1.0))]
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam)
    cam.location = (0.0, -0.62, 0.2); look_at(cam, (0, 0, 0)); cd.lens = 100; sc.camera = cam
    root.rotation_mode = 'ZXY'
    views = {
        '1': ('tres_cuartos', (0, 0, math.radians(120))),
        '2': ('perfil', (math.radians(-17), 0, math.radians(180))),
        '3': ('cara_de_contacto', (math.radians(-145), 0, math.radians(-150))),
        '4': ('desde_arriba', (math.radians(72), 0, math.radians(-90))),
        '5': ('sin_luz', (0, 0, math.radians(120))),
    }
    for k in VIEWS:
        nm, rot = views[k]
        root.rotation_euler = Euler(rot)
        if k == '5':
            # prueba "sin luz directa": cada pieza con su color plano (como un unlit sin sombreado)
            for L in lights:
                L.hide_render = True
            world('#3F4451', '#000000', 0.0)
            for kk, m in mats.items():
                b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                b.inputs['Emission Color'].default_value = (*srgb(COL[kk]), 1)
                b.inputs['Emission Strength'].default_value = 1.0 if kk != 'Light' else 2.0
        p = os.path.join(OUT, f'sensor_v3_{k}_{nm}.png'); sc.render.filepath = p
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
    root.rotation_euler = (0, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'Sensor_v3.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('S3_REPORT ' + json.dumps(REPORT))
