# gen_bio_stones.py — PROPUESTA (2026-11-21): los sensores de Breath y Heart como objetos de diseño.
# Dos "piedras" de la familia de Alma: cuerpo mate blanquecino (cerámica), línea de partición finísima,
# base azul pálido tacto suave, y una cara de contacto circular que sobresale como el diafragma de un
# estetoscopio: lente lechosa con anillos grabados y un canal de luz (el color de Alma).
#   Breath  = guijarro ancho y bajo (la panza), lente grande con 11 anillos finos (la respiración que se expande).
#   Heart   = guijarro con forma de corazón suave, lente chica que sobresale más, punto de luz + 3 ondas (el latido).
# Construcción: un PERFIL (rho, z) que se barre alrededor de un CONTORNO en planta R(theta). Los detalles
# (partición, lente, canal de luz, grabados) son desplazamientos del perfil a lo largo de su normal, así que
# siguen la forma exacta y la malla queda en quads limpios. En la cara de contacto el contorno se vuelve
# círculo (c = 1) para que la lente sea redonda aunque el cuerpo sea ovalado o un corazón.
# Uso: blender --background --python gen_bio_stones.py -- <dir_salida> <tomas A,B,C> <muestras>
import bpy, sys, math, os, json, time, traceback
import numpy as np
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), '..', 'renders')
SHOTS = argv[1].split(',') if len(argv) > 1 else ['A', 'B', 'C']
SAMPLES = int(argv[2]) if len(argv) > 2 else 128
RES = (1600, 1000)
os.makedirs(OUT, exist_ok=True)
REPORT = {}

# ---------------------------------------------------------------- parámetros (mm)
# Silueta (v2): una PIEDRA blanca (cúpula + panza redondeada) apoyada sobre una BASE azul pálido más chica.
# Debajo de la piedra queda una sombra que la hace flotar (el truco de los objetos de producto: AirTag, Mac mini).
# La junta piedra/base es la línea de partición. La cara de contacto (abajo) es la base, con la lente al centro.
#   zE      altura del ecuador (canto de la piedra) · Htop alto de la cúpula · ptop su exponente (más alto = más llena)
#   under   z de la panza de la piedra (donde termina la curva de abajo) · rUnder radio de esa curva
#   inset   cuánto más chica es la base que la piedra · rSeam filete de la junta · rFoot filete del pie
#   lean    inclinación de la cúpula hacia un lado (mm) · leanAng hacia dónde
BREATH = dict(
    name='SM_BreathStone_SC',
    outline=dict(kind='pebble', a=75.0, b=54.0, n=2.3, egg=0.035),
    zE=14.0, Htop=24.0, ptop=2.25, under=6.5, rUnder=6.0, inset=9.0, rSeam=0.7, rFoot=2.2,
    lean=3.2, leanAng=180.0,
    well=1.5, wellSig=0.42,                       # cuenco de la palma (arriba)
    partDepth=0.35, partW=0.4, partE=0.08,        # ranura fina en la junta
    RL=32.0, rise=0.9, dome=0.7, gapW=0.6, gapDepth=0.7, gapE=0.12,  # lente / diafragma
    lights=[(28.0, 0.75, 0.55)],                   # canal de luz: (radio, medio ancho, fondo)
    dot=None,
    fine=[4.5 + 2.1 * k for k in range(11)], fineW=0.48, fineD=0.16,   # anillos grabados
)
HEART = dict(
    name='SM_HeartStone_SC',
    outline=dict(kind='heart', width=94.0, k=0.56, harmonics=6), lensShift=(0.0, -3.5),
    zE=12.0, Htop=19.0, ptop=2.3, under=5.5, rUnder=5.0, inset=7.0, rSeam=0.6, rFoot=2.0,
    lean=1.4, leanAng=90.0,
    well=1.2, wellSig=0.40,
    partDepth=0.3, partW=0.35, partE=0.07,
    RL=18.0, rise=1.7, dome=1.1, gapW=0.6, gapDepth=0.7, gapE=0.12,
    lights=[(14.5, 0.65, 0.5)],
    dot=(3.6, 0.35),                              # punto de luz central: (radio, hundido)
    fine=[6.0, 8.6, 11.2], fineW=0.5, fineD=0.18,
)
NTH = 288      # segmentos alrededor (render)

# ---------------------------------------------------------------- utilidades
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def box(x, c, hw, e):
    return ss(c - hw - e, c - hw + e, x) - ss(c + hw - e, c + hw + e, x)

def outline_fn(o):
    if o['kind'] == 'pebble':
        a, b, n, egg = o['a'], o['b'], o['n'], o['egg']
        def R(th):
            c = np.abs(np.cos(th)) / a
            s = np.abs(np.sin(th)) / b
            return (c ** n + s ** n) ** (-1.0 / n) * (1.0 + egg * np.cos(th))
        return R
    # corazón suave: mezcla del corazón clásico con un círculo + filtro de Fourier (sin punta ni pliegue duro)
    t = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
    hx = 16 * np.sin(t) ** 3
    hy = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    hx, hy = hx / 16.0, hy / 16.0
    cx, cy, cr = 0.0, -0.16, 0.93
    k = o['k']
    px = (1 - k) * (cx + cr * np.sin(t)) + k * hx
    py = (1 - k) * (cy + cr * np.cos(t)) + k * hy
    zc = px + 1j * py
    F = np.fft.fft(zc)
    nh = o['harmonics']
    freqs = np.fft.fftfreq(len(zc), d=1.0 / len(zc))
    w = np.exp(-(freqs / nh) ** 2)            # paso bajo suave
    zc = np.fft.ifft(F * w)
    px, py = zc.real, zc.imag
    # centroide de área
    x2, y2 = np.roll(px, -1), np.roll(py, -1)
    cr_ = px * y2 - x2 * py
    A = cr_.sum() / 2
    gx = ((px + x2) * cr_).sum() / (6 * A)
    gy = ((py + y2) * cr_).sum() / (6 * A)
    px, py = px - gx, py - gy
    scale = o['width'] / (px.max() - px.min())
    px, py = px * scale, py * scale
    ang = np.arctan2(py, px)
    rad = np.hypot(px, py)
    order = np.argsort(ang)
    ang, rad = ang[order], rad[order]
    REPORT.setdefault('heart_outline', {})['star_ok'] = bool(np.all(np.diff(ang) > 0))
    REPORT['heart_outline']['size_mm'] = [round(float(px.max() - px.min()), 1), round(float(py.max() - py.min()), 1)]
    def R(th):
        th = (np.asarray(th) + np.pi) % (2 * np.pi) - np.pi
        return np.interp(th, ang, rad, period=2 * np.pi)
    return R

def fillet_path(pts, radii, step=0.02):
    """Polilínea con esquinas redondeadas (arcos tangentes). pts: esquinas; radii: un radio por esquina interior."""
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
        B = p1 + d2 * t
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

def build_profile(P, Rref):
    zE, Ht, pt = P['zE'], P['Htop'], P['ptop']
    # cúpula: superelipse desde el polo de arriba hasta el ecuador (tangente vertical en el ecuador)
    u = np.linspace(0, np.pi / 2, 8000)
    rt = Rref * np.sin(u) ** (2 / pt)
    zt = zE + Ht * np.cos(u) ** (2 / pt)
    zt = zt - P['well'] * np.exp(-(rt / (P['wellSig'] * Rref)) ** 2) * (1 - ss(0.6 * Rref, 0.92 * Rref, rt))
    # panza + base: polilínea con filetes, desde el ecuador hasta el polo de abajo (z = 0 = cara de contacto)
    Rb = Rref - P['inset']
    path = fillet_path([(Rref, zE), (Rref, P['under']), (Rb, P['under']), (Rb, 0.0), (0.0, 0.0)],
                       [P['rUnder'], P['rSeam'], P['rFoot']])
    rho = np.concatenate([rt, path[1:, 0]])
    z = np.concatenate([zt, path[1:, 1]])
    half = len(rt)
    d = np.hypot(np.diff(rho), np.diff(z))
    keepu = np.concatenate([[True], d > 1e-9])
    rho, z = rho[keepu], z[keepu]
    d = np.hypot(np.diff(rho), np.diff(z))
    s = np.concatenate([[0.0], np.cumsum(d)])
    L = s[-1]
    ns = int(L / 0.025) + 1
    S = np.linspace(0, L, ns)
    s_eq = s[half - 1]
    rho = np.interp(S, s, rho)
    z = np.interp(S, s, z)
    tr = np.gradient(rho, S)
    tz = np.gradient(z, S)
    tl = np.hypot(tr, tz) + 1e-12
    nr, nz = -tz / tl, tr / tl                    # normal hacia afuera
    bottom = S > s_eq
    top = ~bottom
    D = np.zeros(ns)
    # junta piedra/base: el punto de la base que está justo debajo del filete de la junta
    band = bottom & (np.abs(rho - Rb) < 0.05) & (z < P['under'] - P['rSeam'] - 0.2) & (z > P['rFoot'] + 0.2)
    sp = float(S[np.where(band)[0][0]]) + 0.45
    D -= P['partDepth'] * box(S, sp, P['partW'] / 2, P['partE'])
    # cara de contacto: lente que sobresale, ranura, canal de luz, grabados
    RL, w, e = P['RL'], P['gapW'], P['gapE']
    face = bottom & (z < 0.05) & (rho < Rb - P['rFoot'])
    m = face & (rho < RL + 6.0)
    r = rho
    s1 = ss(RL - w / 2 - e, RL - w / 2 + e, r)
    s2 = ss(RL + w / 2 - e, RL + w / 2 + e, r)
    lens = P['rise'] + P['dome'] * (1 - (r / RL) ** 2)
    Dl = lens * (1 - s1) - P['gapDepth'] * (s1 - s2)
    for (rc, hw, dep) in P['lights']:
        Dl = Dl - dep * box(r, rc, hw, 0.12)
    if P['dot']:
        Dl = Dl - P['dot'][1] * (1 - ss(P['dot'][0] - 0.15, P['dot'][0] + 0.15, r))
    for rk in P['fine']:
        q = np.clip(np.abs(r - rk) / (P['fineW'] / 2), 0, 1)
        Dl = Dl - P['fineD'] * (np.cos(q * np.pi / 2) ** 2) * (q < 1)
    D = np.where(m, D + Dl, D)
    rho2 = rho + D * nr
    z2 = z + D * nz
    rho2[0] = 0.0
    rho2[-1] = 0.0
    rho2 = np.maximum(rho2, 0.0)
    # materiales: 0 Shell, 1 Base, 2 Lens, 3 Light
    mat = np.zeros(ns, dtype=int)
    mat[S > sp] = 1
    mat[m & (r < RL - w / 2)] = 2
    for (rc, hw, dep) in P['lights']:
        mat[m & (np.abs(r - rc) < hw)] = 3
    if P['dot']:
        mat[m & (r < P['dot'][0])] = 3
    # circularidad: solo la cara de contacto (plana) pasa del contorno al círculo, en rampa LINEAL:
    # en una cara plana la rampa no se ve, y lineal tiene la pendiente mínima (no pliega la malla)
    rf = Rb - P['rFoot']
    rc_ = RL + P.get('lensMargin', 2.0)
    c = np.where(face, np.clip((rf - rho) / (rf - rc_), 0.0, 1.0), 0.0)
    region = np.where(top, 0, np.where(face, 2, 1))
    # inclinación de la cúpula (0 en el polo y en el ecuador)
    leanw = np.where(top, np.sin(np.pi * np.clip(rho / Rref, 0, 1)) * (1 - ss(0.85, 1.0, rho / Rref)), 0.0)
    # diezmado adaptativo: se queda con los puntos donde el perfil gira o cambia de material
    ang = np.unwrap(np.arctan2(np.gradient(z2), np.gradient(rho2)))
    s2arc = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(rho2), np.diff(z2)))])
    keep = [0]
    last = 0
    for i in range(1, ns - 1):
        if mat[i] != mat[i - 1] or mat[i + 1] != mat[i]:
            keep.append(i); last = i; continue
        if abs(ang[i] - ang[last]) > math.radians(1.6) or (s2arc[i] - s2arc[last]) > 0.9 or abs(c[i] - c[last]) > 0.04:
            keep.append(i); last = i
    keep.append(ns - 1)
    keep = np.array(keep)
    segmat = np.array([mat[(keep[k] + keep[k + 1]) // 2] for k in range(len(keep) - 1)])
    return dict(rho=rho2[keep], z=z2[keep], c=c[keep], lean=leanw[keep], region=region[keep], segmat=segmat, s_part=sp, n_dense=ns)

def make_device(P):
    R = outline_fn(P['outline'])
    th = np.linspace(0, 2 * np.pi, NTH, endpoint=False)
    Rt = R(th)
    Rref = float(np.mean(Rt))
    pr = build_profile(P, Rref)
    rho, z, c, segmat = pr['rho'], pr['z'], pr['c'], pr['segmat']
    M = len(rho)
    # cerca del canto: el perfil se DESPLAZA (filetes y retiro de la base constantes en todo el contorno);
    # hacia el centro: se ESCALA (sin pliegues); en la cara de contacto: círculo (corrido por lensShift)
    reg = pr['region']
    o = np.where(reg == 0, ss(0.55 * Rref, 0.8 * Rref, rho), 1.0)[:, None]
    rad = o * (Rt[None, :] + rho[:, None] - Rref) + (1 - o) * rho[:, None] * Rt[None, :] / Rref
    rr = (1 - c[:, None]) * rad + c[:, None] * rho[:, None]
    shx, shy = P.get('lensShift', (0.0, 0.0))
    X = rr * np.cos(th)[None, :] + c[:, None] * shx
    Y = rr * np.sin(th)[None, :] + c[:, None] * shy
    # control de pliegues: el radio tiene que bajar siempre desde el canto hacia el centro, en cada dirección
    rad3 = np.hypot(X - c[:, None] * shx, Y - c[:, None] * shy)
    dr = np.diff(rad3, axis=0)
    ib = np.where(reg == 2)[0]
    folds = int((dr[ib[0]:ib[-1]] > 1e-4).sum()) if len(ib) > 1 else -1
    REPORT.setdefault('fold_check', {})[P['name']] = dict(Rmin=round(float(Rt.min()), 1), Rmax=round(float(Rt.max()), 1), Rref=round(Rref, 1),
        base_min=round(float(Rt.min() - P['inset']), 1), lens_edge=round(P['RL'] + P['gapW'], 1), folds=folds)
    Z = z[:, None] + P['lean'] * pr['lean'][:, None] * np.cos(th - math.radians(P['leanAng']))[None, :]
    verts = [(0.0, 0.0, float(z[0]))]
    ring = np.stack([X[1:M - 1], Y[1:M - 1], Z[1:M - 1]], axis=-1).reshape(-1, 3)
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
    # volumen con signo: >0 = caras hacia afuera
    tri = []
    for f in faces:
        tri.append((f[0], f[1], f[2]))
        if len(f) == 4:
            tri.append((f[0], f[2], f[3]))
    T = np.array(tri)
    a, b, cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    vol = float(np.einsum('ij,ij->i', a, np.cross(b, cc)).sum() / 6.0)
    if vol < 0:
        faces = [tuple(reversed(f)) for f in faces]
        vol = -vol
    me = bpy.data.meshes.new(P['name'])
    me.from_pydata([tuple(v) for v in V], [], faces)
    me.update()
    me.polygons.foreach_set('material_index', np.array(fmat, dtype=np.int32))
    me.shade_smooth()
    ob = bpy.data.objects.new(P['name'], me)
    bpy.context.scene.collection.objects.link(ob)
    xs, ys, zs = V[:, 0], V[:, 1], V[:, 2]
    REPORT[P['name']] = dict(
        size_mm=[round(float(xs.max() - xs.min()) * 1000, 1), round(float(ys.max() - ys.min()) * 1000, 1), round(float(zs.max() - zs.min()) * 1000, 1)],
        profile_pts=int(M), dense=int(pr['n_dense']), faces=len(faces), tris=len(tri), volume_cm3=round(vol * 1e6, 1),
        z_min_mm=round(float(zs.min()) * 1000, 2), z_max_mm=round(float(zs.max()) * 1000, 2))
    return ob

# ---------------------------------------------------------------- materiales
def new_mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    return m

def setin(node, key, val):
    if key in node.inputs:
        node.inputs[key].default_value = val
    else:
        REPORT.setdefault('missing_inputs', []).append(key)

def principled(name, color, rough, spec=0.3, sss=0.0, sss_rad=(1.0, 0.7, 0.5), sss_scale=0.002, sheen=0.0, bump=0.0, emis=None, emis_str=0.0):
    m = new_mat(name)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    setin(bsdf, 'Base Color', (*color, 1.0))
    setin(bsdf, 'Roughness', rough)
    setin(bsdf, 'Specular IOR Level', spec)
    if sss > 0:
        setin(bsdf, 'Subsurface Weight', sss)
        setin(bsdf, 'Subsurface Radius', sss_rad)
        setin(bsdf, 'Subsurface Scale', sss_scale)
    if sheen > 0:
        setin(bsdf, 'Sheen Weight', sheen)
        setin(bsdf, 'Sheen Roughness', 0.6)
        setin(bsdf, 'Sheen Tint', (0.9, 0.93, 1.0, 1.0))
    if emis is not None:
        setin(bsdf, 'Emission Color', (*emis, 1.0))
        setin(bsdf, 'Emission Strength', emis_str)
    if bump > 0:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 2600.0
        tex.inputs['Detail'].default_value = 2.0
        coord = nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(coord.outputs['Object'], tex.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump')
        bn.inputs['Strength'].default_value = bump
        bn.inputs['Distance'].default_value = 0.00002
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height'])
        nt.links.new(bn.outputs['Normal'], bsdf.inputs['Normal'])
    return m, bsdf

def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

MAT = {}
def build_materials():
    MAT['Shell'], _ = principled('M_Stone_Shell', srgb('#EEEBE6'), 0.62, spec=0.32, sss=0.12, bump=0.25)
    MAT['Base'], _ = principled('M_Stone_Base', srgb('#A9BBE4'), 0.8, spec=0.2, sheen=0.4, bump=0.15)
    MAT['Lens'], _ = principled('M_Stone_Lens', srgb('#E4EAF6'), 0.42, spec=0.4, sss=0.55, sss_rad=(0.6, 0.75, 1.0), sss_scale=0.003,
                                emis=srgb('#B9CCFF'), emis_str=0.06)
    MAT['Light'], MAT['_light_bsdf'] = principled('M_Stone_Light', srgb('#AFC4FF'), 0.5, spec=0.2, emis=srgb('#A9C1FF'), emis_str=4.0)

def assign(ob):
    for k in ('Shell', 'Base', 'Lens', 'Light'):
        ob.data.materials.append(MAT[k])

# ---------------------------------------------------------------- escena
def look_at(ob, target, up='Y'):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', up).to_euler()

def area(name, loc, target, size, energy, color, shape='DISK'):
    L = bpy.data.lights.new(name, 'AREA')
    L.shape = shape
    L.size = size
    L.energy = energy
    L.color = color
    ob = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob

def make_ground(name, dimples, size=2.4, n=700, color='#BCC3E4', rough=0.92):
    xs = np.linspace(-size / 2, size / 2, n)
    X, Y = np.meshgrid(xs, xs)
    Z = np.zeros_like(X)
    for (x0, y0, D, sig, A, lam) in dimples:
        r = np.hypot(X - x0, Y - y0)
        Z += -D * np.exp(-(r / sig) ** 2) + A * np.sin(2 * np.pi * r / 0.03) * np.exp(-r / lam) * ss(0.0, 0.035, r)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    faces = []
    for i in range(n - 1):
        for j in range(n - 1):
            a = i * n + j
            faces.append((a, a + 1, a + n + 1, a + n))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], faces)
    me.update()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    m, _ = principled('M_' + name, srgb(color), rough, spec=0.2)
    me.materials.append(m)
    return ob

def make_backdisk(name, radius, loc, target):
    n = 256
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    verts = [(0, 0, 0)] + [(radius * math.cos(t), radius * math.sin(t), 0) for t in th]
    faces = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    m = new_mat('M_' + name)
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(nd)
    out = next(nd for nd in nt.nodes if nd.type == 'OUTPUT_MATERIAL')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    nt.links.new(tc.outputs['Object'], ln.inputs[0])
    mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'DIVIDE'; mr.inputs[1].default_value = radius
    nt.links.new(ln.outputs['Value'], mr.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (*srgb('#E9EEFF'), 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (*srgb('#141C66'), 1)
    e = cr.elements.new(0.42); e.color = (*srgb('#7F95F2'), 1)
    e2 = cr.elements.new(0.8); e2.color = (*srgb('#2B3BC2'), 1)
    nt.links.new(mr.outputs['Value'], ramp.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 2.2
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    me.materials.append(m)
    return ob

def set_world(color, strength):
    w = bpy.context.scene.world or bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    if w.node_tree is None:
        w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (*color, 1.0)
    bg.inputs['Strength'].default_value = strength

def setup_render():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = 'GPU'
        REPORT['gpu'] = [d.name for d in prefs.devices if d.use]
    except BaseException as ex:
        REPORT['gpu_error'] = repr(ex)
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.render.film_transparent = False

def camera(loc, target, lens, fstop=None, focus=None):
    cam = bpy.data.objects.get('CAM')
    if cam is None:
        cd = bpy.data.cameras.new('CAM')
        cam = bpy.data.objects.new('CAM', cd)
        bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    cam.data.lens = lens
    cam.data.sensor_width = 36
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = focus if focus else (Vector(target) - Vector(loc)).length
    else:
        cam.data.dof.use_dof = False
    bpy.context.scene.camera = cam

def render(tag):
    p = os.path.join(OUT, f'bio_stones_{tag}.png')
    bpy.context.scene.render.filepath = p
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    REPORT.setdefault('renders', {})[tag] = dict(path=p, sec=round(time.time() - t0, 1))

# ---------------------------------------------------------------- main
try:
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    setup_render()
    build_materials()
    br = make_device(BREATH); assign(br)
    ht = make_device(HEART); assign(ht)
    lights = []

    def clear_lights():
        for o in list(bpy.data.objects):
            if o.type == 'LIGHT' or o.name.startswith('GROUND') or o.name.startswith('BACKDISK'):
                bpy.data.objects.remove(o, do_unlink=True)

    # A — la familia en el estudio (membrana con ondas, estilo Quantum Lens / Six N. Five)
    if 'A' in SHOTS:
        clear_lights()
        bpos, hpos = (-0.088, 0.03), (0.092, -0.005)
        br.location = (bpos[0], bpos[1], 0.05); br.rotation_euler = Euler((math.radians(-4), math.radians(-5), math.radians(30)))
        ht.location = (hpos[0], hpos[1], 0.068); ht.rotation_euler = Euler((math.radians(-122), math.radians(0), math.radians(-14)))
        make_ground('GROUND_A', [(bpos[0], bpos[1], 0.012, 0.07, 0.0022, 0.1), (hpos[0], hpos[1], 0.01, 0.055, 0.002, 0.09)])
        set_world(srgb('#A9B2DC'), 0.08)
        area('KEY', (-0.85, -0.45, 0.75), (0, 0, 0.03), 0.6, 75, (1.0, 0.975, 0.945))
        area('FILL', (0.85, -0.45, 0.32), (0, 0, 0.04), 0.9, 14, (0.78, 0.85, 1.0))
        area('RIM', (0.15, 0.75, 0.5), (0, 0, 0.04), 0.7, 40, (0.86, 0.9, 1.0))
        MAT['_light_bsdf'].inputs['Emission Strength'].default_value = 7.0
        camera((0.0, -0.64, 0.3), (0.0, 0.012, 0.042), 64, fstop=5.6)
        render('A_familia')

    # B — las caras de contacto (de cerca)
    if 'B' in SHOTS:
        clear_lights()
        bpos, hpos = (-0.07, 0.02), (0.075, -0.02)
        br.location = (bpos[0], bpos[1], 0.058); br.rotation_euler = Euler((math.radians(180), 0, math.radians(18)))
        ht.location = (hpos[0], hpos[1], 0.052); ht.rotation_euler = Euler((math.radians(180), 0, math.radians(-8)))
        make_ground('GROUND_B', [(bpos[0], bpos[1], 0.007, 0.08, 0.0011, 0.09), (hpos[0], hpos[1], 0.006, 0.06, 0.001, 0.08)])
        set_world(srgb('#A9B2DC'), 0.08)
        area('KEY', (-0.75, -0.3, 0.8), (0, 0, 0.04), 0.6, 75, (1.0, 0.975, 0.945))
        area('FILL', (0.7, -0.5, 0.45), (0, 0, 0.04), 0.9, 13, (0.78, 0.85, 1.0))
        area('RIM', (0.1, 0.8, 0.45), (0, 0, 0.04), 0.7, 35, (0.86, 0.9, 1.0))
        MAT['_light_bsdf'].inputs['Emission Strength'].default_value = 7.0
        camera((0.0, -0.36, 0.5), (0.0, 0.0, 0.05), 60, fstop=8.0)
        render('B_contacto')

    # C — en la obra: vacío azul noche, un disco de luz detrás (Turrell / Quantum Lens), base y anillos encendidos,
    #     y tres ondas que salen de la lente hacia el cuerpo (como SM_BioSensorWaves)
    if 'C' in SHOTS:
        clear_lights()
        bpos, hpos = (-0.088, 0.03), (0.092, -0.005)
        br.location = (bpos[0], bpos[1], 0.05); br.rotation_euler = Euler((math.radians(-4), math.radians(-5), math.radians(30)))
        ht.location = (hpos[0], hpos[1], 0.068); ht.rotation_euler = Euler((math.radians(-122), math.radians(0), math.radians(-14)))
        make_ground('GROUND_C', [(bpos[0], bpos[1], 0.012, 0.07, 0.0022, 0.1), (hpos[0], hpos[1], 0.01, 0.055, 0.002, 0.09)], color='#0B1030', rough=0.5)
        make_backdisk('BACKDISK', 0.24, (0.0, 1.25, 0.2), (0.0, -0.6, 0.2))
        set_world(srgb('#03050D'), 1.0)
        area('FILL', (-0.55, -0.6, 0.45), (0, 0, 0.04), 1.0, 22, (0.72, 0.8, 1.0))
        MAT['_light_bsdf'].inputs['Emission Strength'].default_value = 10.0
        bb = next(n for n in MAT['Base'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bb.inputs['Emission Color'].default_value = (*srgb('#8EA6FF'), 1.0)
        bb.inputs['Emission Strength'].default_value = 1.4
        bpy.context.view_layer.update()
        mw = ht.matrix_world
        sh = HEART.get('lensShift', (0.0, 0.0))
        c0 = mw @ Vector((sh[0] * 0.001, sh[1] * 0.001, -0.003))
        axis = (mw.to_3x3() @ Vector((0, 0, -1))).normalized()
        for k, (dist, rad, st) in enumerate([(0.012, 0.02, 2.2), (0.026, 0.025, 1.1), (0.042, 0.031, 0.45)]):
            bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.00042, major_segments=160, minor_segments=10,
                                             location=c0 + axis * dist, rotation=axis.to_track_quat('Z', 'Y').to_euler())
            tor = bpy.context.active_object; tor.name = f'WAVE_{k}'
            wm = new_mat(f'M_Wave_{k}'); nt = wm.node_tree
            bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
            bs.inputs['Base Color'].default_value = (0, 0, 0, 1)
            bs.inputs['Emission Color'].default_value = (*srgb('#B4C6FF'), 1.0)
            bs.inputs['Emission Strength'].default_value = st
            tor.data.materials.append(wm)
        camera((0.0, -0.64, 0.22), (0.0, 0.03, 0.07), 60, fstop=5.6, focus=0.64)
        render('C_en_la_obra')
        for o in list(bpy.data.objects):
            if o.name.startswith('WAVE_'):
                bpy.data.objects.remove(o, do_unlink=True)
        bb.inputs['Emission Strength'].default_value = 0.0

    # D — macro: la junta, la lente y los anillos grabados (los detalles "de producto")
    if 'D' in SHOTS:
        clear_lights()
        ht.location = (0.4, 0.4, -1.0)
        # el canto, desde un poco abajo del ecuador: piedra, sombra que flota, junta, base azul, pie y la lente asomando
        br.location = (0.0, 0.0, 0.07); br.rotation_euler = Euler((math.radians(-14), math.radians(0), math.radians(12)))
        make_ground('GROUND_D', [(0.0, 0.0, 0.012, 0.08, 0.0022, 0.1)])
        set_world(srgb('#A9B2DC'), 0.08)
        area('KEY', (-0.5, -0.35, 0.45), (0, 0, 0.07), 0.5, 45, (1.0, 0.975, 0.945))
        area('FILL', (0.6, -0.5, 0.15), (0, 0, 0.07), 0.8, 12, (0.78, 0.85, 1.0))
        area('RIM', (0.1, 0.7, 0.35), (0, 0, 0.07), 0.6, 35, (0.86, 0.9, 1.0))
        MAT['_light_bsdf'].inputs['Emission Strength'].default_value = 7.0
        camera((0.07, -0.34, 0.058), (0.012, -0.03, 0.074), 95, fstop=6.3)
        render('D_detalle')

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'BioStones_propuesta.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('BIOSTONES_REPORT ' + json.dumps(REPORT))
