# gen_sensor_seed.py — PROPUESTA v2 (2026-11-21): UN solo sensor para estómago y corazón, sin nada figurativo.
# Un objeto para la palma (106 x 78 x ~40 mm), asimétrico como una piedra de río:
#   - planta en gota suave: llena atrás (talón de la palma), más fina adelante (los dedos);
#   - cúpula alta atrás que baja hacia adelante (la palma se apoya sola);
#   - cintura apenas marcada a los lados, donde caen el pulgar y los dedos;
#   - cara de contacto CÓNCAVA (abraza la panza o el pecho), con una almohadilla azul pálido
#     retirada de forma constante del contorno, una línea de luz y curvas de nivel grabadas.
# Las fotos: solo el objeto, sobre un fondo neutro oscuro, cuatro vistas.
# Uso: blender --background --factory-startup --python gen_sensor_seed.py -- <dir_salida> <muestras>
import bpy, sys, math, os, json, time, traceback
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), '..', 'renders')
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4']
RES = (1400, 1050)
os.makedirs(OUT, exist_ok=True)
REPORT = {}

# ---------------------------------------------------------------- parámetros (mm)
P = dict(
    name='SM_SensorSeed_SC',
    a=53.0, b=39.0, n=2.2, egg=0.12,          # planta: semilargo, semiancho, superelipse, gota (θ=0 = atrás)
    zE=13.0, Htop=25.0, ptop=2.3,              # ecuador y cúpula
    lean=3.0, leanAng=0.0,                     # cúpula un poco más alta atrás
    dish=1.2, dishX=-6.0, dishSX=22.0, dishSY=16.0,   # cuenco suave de la palma, sobre la cúpula
    zSeam=11.2, bandSeamW=0.4, bandSeamD=0.35,         # junta fina bajo el ecuador: arriba blanco, abajo azul pálido
    rBot=10.0,                                 # filete del canto de abajo
    sag=3.2,                                   # concavidad de la cara de contacto
    grips=[(105.0, 30.0, 2.0), (-105.0, 30.0, 2.0)],   # cintura: (ángulo, ancho, hondo) a la altura del ecuador
    gripH=9.0,
    padInset=11.5, seamW=0.45, seamD=0.45, padDrop=0.25,   # almohadilla de contacto
    lightOff=2.2, lightHW=0.5, lightD=0.4,                 # línea de luz, por dentro del borde de la almohadilla
    contour=3.2, contourW=0.45, contourD=0.12,             # curvas de nivel grabadas
)
NTH = 288

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def box(x, c, hw, e):
    return ss(c - hw - e, c - hw + e, x) - ss(c + hw - e, c + hw + e, x)

def R_outline(th):
    c = np.abs(np.cos(th)) / P['a']
    s = np.abs(np.sin(th)) / P['b']
    return (c ** P['n'] + s ** P['n']) ** (-1.0 / P['n']) * (1.0 + P['egg'] * np.cos(th))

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

def build_profile(Rref):
    zE, Ht, pt = P['zE'], P['Htop'], P['ptop']
    u = np.linspace(0, np.pi / 2, 8000)
    rt = Rref * np.sin(u) ** (2 / pt)
    zt = zE + Ht * np.cos(u) ** (2 / pt)
    path = fillet_path([(Rref, zE), (Rref, 0.0), (0.0, 0.0)], [P['rBot']])
    rho = np.concatenate([rt, path[1:, 0]])
    z = np.concatenate([zt, path[1:, 1]])
    half = len(rt)
    d = np.hypot(np.diff(rho), np.diff(z))
    ok = np.concatenate([[True], d > 1e-9])
    rho, z = rho[ok], z[ok]
    d = np.hypot(np.diff(rho), np.diff(z))
    s = np.concatenate([[0.0], np.cumsum(d)])
    s_eq = s[half - 1]
    ns = int(s[-1] / 0.025) + 1
    S = np.linspace(0, s[-1], ns)
    rho = np.interp(S, s, rho)
    z = np.interp(S, s, z)
    tr, tz = np.gradient(rho, S), np.gradient(z, S)
    tl = np.hypot(tr, tz) + 1e-12
    nr, nz = -tz / tl, tr / tl
    top = S <= s_eq
    rf = Rref - P['rBot']                                  # donde empieza la cara plana
    face = (~top) & (z < 0.02) & (rho <= rf + 1e-6)
    r = rho
    D = np.zeros(ns)
    # cara de contacto cóncava: (1-(r/rf)^2)^2 -> pendiente 0 en el borde (sin pliegue con el filete)
    bowl = np.where(face, (1 - np.clip(r / rf, 0, 1) ** 2) ** 2, 0.0)
    D -= P['sag'] * bowl
    rp = Rref - P['padInset']
    e = 0.1
    padm = 1 - ss(rp - e, rp + e, r)                       # 1 dentro de la almohadilla
    Df = -P['padDrop'] * padm - P['seamD'] * box(r, rp + P['seamW'] / 2, P['seamW'] / 2, 0.08)
    rl = rp - P['lightOff']
    Df = Df - P['lightD'] * box(r, rl, P['lightHW'], 0.1)
    rings = []
    rk = rl - 3.0
    while rk > 5.0:
        rings.append(rk); rk -= P['contour']
    for rk in rings:
        q = np.clip(np.abs(r - rk) / (P['contourW'] / 2), 0, 1)
        Df = Df - P['contourD'] * (np.cos(q * np.pi / 2) ** 2) * (q < 1)
    D = np.where(face, D + Df, D)
    # junta en la pared vertical, bajo el ecuador
    wall = (~top) & (rho > Rref - 0.05) & (z < zE) & (z > P['rBot'])
    iw = np.where(wall)[0]
    s_seam = float(np.interp(P['zSeam'], z[iw][::-1], S[iw][::-1]))
    D -= P['bandSeamD'] * box(S, s_seam, P['bandSeamW'] / 2, 0.07)
    rho2 = rho + D * nr
    z2 = z + D * nz
    rho2[0] = 0.0; rho2[-1] = 0.0
    rho2 = np.maximum(rho2, 0.0)
    mat = np.zeros(ns, dtype=int)                          # 0 Shell, 1 Band, 2 Pad, 3 Light
    mat[S > s_seam] = 1
    mat[face & (r < rp)] = 2
    mat[face & (np.abs(r - rl) < P['lightHW'])] = 3
    leanw = np.where(top, np.sin(np.pi * np.clip(rho / Rref, 0, 1)) * (1 - ss(0.85, 1.0, rho / Rref)), 0.0)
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
    REPORT['rings'] = len(rings)
    return dict(rho=rho2[keep], z=z2[keep], lean=leanw[keep], face=face[keep], top=top[keep], segmat=segmat)

def make_object():
    th = np.linspace(0, 2 * np.pi, NTH, endpoint=False)
    Rt = R_outline(th)
    Rref = float(np.mean(Rt))
    pr = build_profile(Rref)
    rho, z, segmat = pr['rho'], pr['z'], pr['segmat']
    M = len(rho)
    o = ss(0.55 * Rref, 0.8 * Rref, rho)[:, None]
    rad = o * (Rt[None, :] + rho[:, None] - Rref) + (1 - o) * rho[:, None] * Rt[None, :] / Rref
    # cintura (pulgar / dedos): hundido radial suave a la altura del ecuador, nunca en la cara de contacto
    W = np.exp(-((z - P['zE']) / P['gripH']) ** 2) * (~pr['face'])
    G = np.zeros(NTH)
    for (ang, wid, dep) in P['grips']:
        dth = np.angle(np.exp(1j * (th - math.radians(ang))))
        G += dep * np.exp(-(dth / math.radians(wid)) ** 2)
    rad = rad - W[:, None] * G[None, :] * np.clip(rho / Rref, 0, 1)[:, None]
    X = rad * np.cos(th)[None, :]
    Y = rad * np.sin(th)[None, :]
    Z = z[:, None] + P['lean'] * pr['lean'][:, None] * np.cos(th - math.radians(P['leanAng']))[None, :]
    topw = pr['top'][:, None] * (1 - ss(0.7, 0.9, rho / Rref))[:, None]
    Z = Z - P['dish'] * topw * np.exp(-((X - P['dishX']) / P['dishSX']) ** 2 - (Y / P['dishSY']) ** 2)
    verts = [(0.0, 0.0, float(Z[0, 0]))]
    ring = np.stack([X[1:M - 1], Y[1:M - 1], Z[1:M - 1]], -1).reshape(-1, 3)
    verts += [tuple(v) for v in ring]
    verts.append((0.0, 0.0, float(z[-1])))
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
    me = bpy.data.meshes.new(P['name'])
    me.from_pydata([tuple(v) for v in V], [], faces)
    me.update()
    me.polygons.foreach_set('material_index', np.array(fmat, dtype=np.int32))
    me.shade_smooth()
    ob = bpy.data.objects.new(P['name'], me)
    bpy.context.scene.collection.objects.link(ob)
    xs, ys, zs = V[:, 0], V[:, 1], V[:, 2]
    REPORT[P['name']] = dict(size_mm=[round(float(xs.max() - xs.min()) * 1000, 1), round(float(ys.max() - ys.min()) * 1000, 1),
                                      round(float(zs.max() - zs.min()) * 1000, 1)], tris=len(tri), volume_cm3=round(vol * 1e6, 1))
    # centrar el origen en el centro de la caja (para girarlo en las vistas)
    cx, cy, cz = (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2, (zs.max() + zs.min()) / 2
    me.transform(__import__('mathutils').Matrix.Translation((-cx, -cy, -cz)))
    return ob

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

def world(bg_hex, amb_hex, amb):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w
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
    ob = make_object()
    for m in (principled('M_Seed_Shell', srgb('#EEEBE6'), 0.62, spec=0.3, sss=0.12, bump=0.25),
              principled('M_Seed_Band', srgb('#B3C2E6'), 0.8, spec=0.2, sheen=0.4, bump=0.12),
              principled('M_Seed_Pad', srgb('#DCE4F4'), 0.5, spec=0.3, sss=0.4, bump=0.05),
              principled('M_Seed_Light', srgb('#AFC4FF'), 0.5, spec=0.2, emis=srgb('#A9C1FF'), emis_str=6.0)):
        ob.data.materials.append(m)
    world('#3F4451', '#9AA3BD', 0.16)
    area('KEY', (-0.55, -0.45, 0.6), 0.6, 18, (1.0, 0.975, 0.95))
    area('FILL', (0.6, -0.35, 0.15), 0.8, 4, (0.8, 0.86, 1.0))
    area('RIM', (0.2, 0.65, 0.35), 0.5, 16, (0.9, 0.93, 1.0))
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam)
    cam.location = (0.0, -0.62, 0.2); look_at(cam, (0, 0, 0)); cd.lens = 115; sc.camera = cam
    # el objeto gira, la cámara y la luz quedan fijas (θ=0 = atrás del objeto, -Y = hacia la cámara)
    # orden ZXY: primero gira sobre su propio eje (Z), después se inclina hacia la cámara (X del mundo)
    ob.rotation_mode = 'ZXY'
    views = {
        '1': ('tres_cuartos', (0, 0, math.radians(120))),                       # 3/4 desde arriba, la punta adelante a la derecha
        '2': ('perfil', (math.radians(-17), 0, math.radians(180))),             # de lado, a la altura del ojo (punta a la derecha)
        '3': ('cara_de_contacto', (math.radians(-145), 0, math.radians(-150))), # dado vuelta: la cara que va al cuerpo
        '4': ('planta', (math.radians(72), 0, math.radians(-90))),              # desde arriba: la gota y la cintura (punta arriba)
    }
    for k in VIEWS:
        nm, rot = views[k]
        ob.rotation_euler = Euler(rot)
        p = os.path.join(OUT, f'sensor_v2_{k}_{nm}.png'); sc.render.filepath = p
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
    ob.rotation_euler = (0, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'SensorSeed_v2.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('SEED_REPORT ' + json.dumps(REPORT))
