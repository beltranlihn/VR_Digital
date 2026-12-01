# gen_panel.py — PROPUESTA 2026-11-22: panel de instrucciones en la línea de los objetos nuevos (sensor v4, paleta
# terrazas, mando v2). Tamaño y distancia del marco de Inner Canvas: 137 × 75 cm a 1,5 m, casi a la altura de los ojos.
#
# Forma: silueta de SUPERELIPSE (n 4), curvado en horizontal con radio 1,5 m centrado en el ojo (todo a la misma distancia
# de lectura). Capas de atrás hacia adelante: LOSA blanca con canto de almohadón · junta oscura · MARCO blanco con lomo
# suave · junta oscura · VENTANA hundida (A: luz en degradé cobalto → lavanda, tipo Turrell · B: pizarra mate).
#
# Construcción: un contorno C(s) = el borde de la ventana; el marco y la losa son un PERFIL barrido HACIA AFUERA de C a
# distancia constante (ancho del marco igual en todo el borde); la ventana y la espalda son anillos que escalan C hacia el
# centro (malla polar). La topología es fija: el armado (desde el centro, sin estirar la escala) solo mueve vértices.
#
# Uso: blender --background --factory-startup --python gen_panel.py -- <dir> <muestras> <vistas 1,2,..>
#   env PN_RES (1600x1000), PN_ANIM=<cuadros> (vista previa del armado a 30 fps), PN_WIN=A|B
import bpy, bmesh, os, sys, json, math, time, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5']
RES = tuple(int(x) for x in os.environ.get('PN_RES', '1600x1000').split('x'))
ANIM = int(os.environ.get('PN_ANIM', '0'))
WIN = os.environ.get('PN_WIN', 'C')   # 🟢 Beltrán (11-22): el fondo es BLANCO TRANSLÚCIDO y encima van las instrucciones
REPORT = {}

# ---- medidas (m)
W, H = 1.37, 0.75                  # silueta exterior (la del marco de Inner Canvas)
N_EXP = 3.5                        # superelipse (esquinas orgánicas, no de televisor)
R_CURVE = 1.5                      # curvatura horizontal (= distancia al ojo)
DIST, EYE, BELOW = 1.5, 1.60, 0.02
# 🟢 Beltrán (11-22): "no es necesario que sea tan imponente el marco, puede ser algo sutil" → borde total 3 cm, abertura poco honda
LINE_W, BEV_W, BEV_H = 0.0015, 0.0085, 0.0055   # línea fina al borde de la luz · derrame (ancho, alto)
LIP_W, FRONT_W, SEAM_W = 0.003, 0.008, 0.003     # labio · frente del marco · junta del estrato (ancho total)
SLAB_FRONT, RE = 0.0015, 0.0045                  # frente de la losa · canto de almohadón
ZS = 0.007                         # el frente (marco y losa en el mismo plano) sobre la ventana
ZB = -0.008                        # la espalda (losa de 1,5 cm)
DS2, DS1 = 0.0010, 0.0022          # fondo de la línea al borde de la luz y de la junta del estrato
E_F = LINE_W + BEV_W + LIP_W + FRONT_W + SEAM_W / 2            # fin del marco (centro de la junta)
E_OUT = E_F + SEAM_W / 2 + SLAB_FRONT + RE                     # del borde de la ventana al borde exterior (3 cm)
AW, BW = W / 2 - E_OUT, H / 2 - E_OUT
NS = 512                           # muestras del contorno
NRING_W, NRING_B = 36, 14          # anillos de la ventana y de la espalda

COL = {'Losa': '#E4E0D9', 'Marco': '#F2F0EC', 'Junta': '#4A4744', 'Pizarra': '#2E333D',
       'VentTop': '#33407E', 'VentBot': '#BDBEE4'}


def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def sm(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3


def back(p, k):
    p = min(1.0, max(0.0, p)); q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2


# ------------------------------------------------------------------ contorno y perfil
def _resample(P):
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    tgt = np.linspace(0, L[-1], NS, endpoint=False)
    Pc = np.concatenate([P, P[:1]])
    return np.stack([np.interp(tgt, L, Pc[:, 0]), np.interp(tgt, L, Pc[:, 1])], 1)


def superellipse(ax, by, n):
    th = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    return _resample(np.stack([ax * np.sign(c) * np.abs(c) ** (2 / n), by * np.sign(s) * np.abs(s) ** (2 / n)], 1))


def roundrect(ax, by, rc):
    """Rectángulo con esquinas de radio rc (rc = by: píldora; ax = by = rc: círculo), desde (ax, 0) antihorario."""
    rc = min(rc, ax, by)
    hx, hy = ax - rc, by - rc
    pts = []
    for (cx, cy, a0) in ((hx, hy, 0), (-hx, hy, 90), (-hx, -hy, 180), (hx, -hy, 270)):
        for a in np.linspace(a0, a0 + 90, 256, endpoint=False):
            r = math.radians(a); pts.append((cx + rc * math.cos(r), cy + rc * math.sin(r)))
    P = np.array(pts)
    k = int(np.argmin(np.abs(np.arctan2(P[:, 1], P[:, 0]))))       # arrancar en el eje +x, como la superelipse
    return _resample(np.roll(P, -k, 0))


def contour(ax, by, rc, lam):
    """Contorno de la ventana: mezcla de la píldora/círculo (crecimiento) y la superelipse final (lam 0..1)."""
    Q = roundrect(ax, by, rc)
    if lam > 0:
        Q = (1 - lam) * Q + lam * superellipse(AW, BW, N_EXP)
    T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.stack([T[:, 1], -T[:, 0]], 1)            # hacia afuera (contorno antihorario)
    return Q, N


def frame_profile(fw, fh):
    """Perfil del marco (e hacia afuera desde el borde de la ventana, z sobre la ventana): línea fina al borde de la luz,
    derrame corto (bisel), labio suave, frente casi plano y mitad de la junta del estrato."""
    pts = []
    for q in np.linspace(0, 1, 5):                      # línea fina al borde de la luz
        e = LINE_W * q; u = (e - LINE_W / 2) / (LINE_W / 2)
        pts.append((e, -DS2 * (1 - u ** 4), 'J'))
    e0 = LINE_W
    for q in np.linspace(0, 1, 11)[1:]:                 # derrame: casi recto, pie cóncavo
        sq = q * q * (3 - 2 * q)
        pts.append((e0 + BEV_W * q, BEV_H * (0.7 * q + 0.3 * sq), 'M'))
    e0 += BEV_W
    for q in np.linspace(0, 1, 5)[1:]:                  # labio
        pts.append((e0 + LIP_W * q, BEV_H + (ZS - BEV_H) * math.sin(math.pi / 2 * q), 'M'))
    e0 += LIP_W
    for q in np.linspace(0, 1, 6)[1:]:                  # frente
        pts.append((e0 + FRONT_W * q, ZS + 0.0003 * math.sin(math.pi * q), 'M'))
    e0 += FRONT_W
    for q in np.linspace(0, 1, 4)[1:]:                  # mitad de la junta del estrato
        e = e0 + SEAM_W / 2 * q; u = (e - E_F) / (SEAM_W / 2)
        pts.append((e, ZS - DS1 * (1 - u ** 4), 'J'))
    e = np.array([p[0] for p in pts]) * fw
    z = np.array([p[1] for p in pts]) * fh
    return e, z, [p[2] for p in pts]


def slab_profile(e0, fh, so, sd):
    """Perfil de la losa: mitad de la junta, un poco de frente y el canto suave que vuelve a la espalda."""
    zf = ZS * fh; zb = min(-0.0005, ZS * fh - (ZS - ZB) * sd)
    pts = []
    for q in np.linspace(0, 1, 4):
        d = SEAM_W / 2 * q; u = d / (SEAM_W / 2)
        pts.append((e0 + d * so, zf - DS1 * fh * (1 - u ** 4), 'J'))
    for q in np.linspace(0, 1, 3)[1:]:
        pts.append((e0 + (SEAM_W / 2 + SLAB_FRONT * q) * so, zf, 'L'))
    rz = (zf - zb) / 2; zc = (zf + zb) / 2; rx = RE * so
    ec = e0 + (SEAM_W / 2 + SLAB_FRONT) * so
    for a in np.linspace(90, -90, 17)[1:]:
        r = math.radians(a)
        pts.append((ec + rx * math.cos(r), zc + rz * math.sin(r), 'L'))
    e = np.array([p[0] for p in pts]); z = np.array([p[1] for p in pts])
    return e, z, [p[2] for p in pts]


def bend(x, y, z, k):
    """Curva el panel alrededor de un eje vertical (concavo hacia el ojo). k = curvatura (1/m). Devuelve el mundo."""
    if k < 1e-4:
        X, Y = x, DIST - z
    else:
        rr = 1.0 / k; phi = x * k
        X = (rr - z) * np.sin(phi); Y = (DIST - rr) + (rr - z) * np.cos(phi)
    return np.stack([X, Y, EYE - BELOW + y], -1)


# ------------------------------------------------------------------ geometría (topología fija)
def faces_grid(nr, ns, closed_center=False):
    F = []
    for i in range(nr - 1):
        for j in range(ns):
            a = i * ns + j; b = i * ns + (j + 1) % ns
            F.append((a, b, b + ns, a + ns))
    return F


def make_obj(name, nverts, faces, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, 0, 0)] * nverts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def pose_params(t):
    """Estado del armado en el tiempo t (s). t >= 1,6 = armado. 🔴 Nada se estira:
    gota en el centro → disco → PÍLDORA cuyos extremos redondos ruedan hacia afuera → las esquinas se llenan (superelipse)."""
    r = BW * ease_out(t / 0.38)                                   # el disco crece hasta el alto de la ventana
    ax = r + (AW - BW) * sm((t - 0.22) / 0.55)                    # los extremos de la píldora viajan hacia los costados
    lam = sm((t - 0.58) / 0.40)                                   # las esquinas se llenan
    dome = 0.020 * math.sin(math.pi * min(1.0, max(0.0, t / 0.7))) * (1 - sm((t - 0.35) / 0.4))
    gam = 1.0 + 0.8 * (1 - sm(t / 0.8))                           # los anillos de adentro van primero (no es una escala)
    fw = sm((t - 0.30) / 0.45)
    fh = back((t - 0.40) / 0.50, 0.7)
    so = sm((t - 0.55) / 0.40)
    sd = sm((t - 0.62) / 0.45)
    k = sm((t - 0.45) / 0.75) / R_CURVE
    return dict(ax=ax, by=r, rc=r, lam=lam, dome=dome, gam=gam, fw=fw, fh=fh, so=so, sd=sd, k=k)


def build_positions(pp):
    C, N = contour(max(pp['ax'], 1e-5), max(pp['by'], 1e-5), max(pp['rc'], 1e-5), pp['lam'])
    # ventana: anillos u^gam escalando el contorno, con un domo que se relaja
    u = np.linspace(0, 1, NRING_W)
    uu = u ** pp['gam']
    xw = (C[None, :, 0] * uu[:, None]); yw = (C[None, :, 1] * uu[:, None])
    zw = pp['dome'] * (1 - u[:, None] ** 2) ** 2 * np.ones_like(xw)
    win = (xw, yw, zw)
    # marco
    fe, fz, ft = frame_profile(pp['fw'], pp['fh'])
    xf = C[None, :, 0] + N[None, :, 0] * fe[:, None]; yf = C[None, :, 1] + N[None, :, 1] * fe[:, None]
    zf = fz[:, None] * np.ones_like(xf)
    # losa
    e0 = fe[-1]
    le, lz, lt = slab_profile(e0, pp['fh'], pp['so'], pp['sd'])
    xl = C[None, :, 0] + N[None, :, 0] * le[:, None]; yl = C[None, :, 1] + N[None, :, 1] * le[:, None]
    zl = lz[:, None] * np.ones_like(xl)
    # espalda: anillos desde el borde de atrás de la losa hacia el centro
    eb = le[-1]
    Bx = C[:, 0] + N[:, 0] * eb; By = C[:, 1] + N[:, 1] * eb
    ub = np.linspace(1, 0, NRING_B)
    xb = Bx[None, :] * ub[:, None]; yb = By[None, :] * ub[:, None]; zb = lz[-1] * np.ones_like(xb)
    k = pp['k']
    out = {}
    for nm, (x, y, z) in (('Ventana', win), ('Marco', (xf, yf, zf)), ('Losa', (np.concatenate([xl, xb]), np.concatenate([yl, yb]), np.concatenate([zl, zb])))):
        out[nm] = bend(x, y, z, k).reshape(-1, 3)
    gy = np.clip(yw / BW, -1, 1).reshape(-1)
    return out, ft, lt, gy


# ------------------------------------------------------------------ materiales y escena
def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def principled(name, color, rough, spec=0.3, sss=0.0, sheen=0.0, bump=0.0):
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
        b.inputs['Subsurface Scale'].default_value = 0.003
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.6
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 900.0
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], tex.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.00003
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


VENT_OPAC, VENT_BRILLO = 0.62, 0.92     # la lámina blanca: opacidad y blanco (unlit en Unreal)


def window_material(kind):
    """C: blanco translúcido (la elegida) · A: luz en degradé (emisiva) · B: pizarra mate."""
    if kind == 'C':
        m = bpy.data.materials.new('M_PN_Lamina')
        if m.node_tree is None:
            m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type != 'OUTPUT_MATERIAL':
                nt.nodes.remove(n)
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#F7F6F3'), 1)
        em.inputs['Strength'].default_value = VENT_BRILLO
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = VENT_OPAC
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])
        return m
    if kind == 'B':
        return principled('M_PN_Pizarra', srgb(COL['Pizarra']), 0.85, spec=0.15, sheen=0.2)
    m = bpy.data.materials.new('M_PN_Luz')
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'gy'
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = -1.0; mr.inputs['From Max'].default_value = 1.0
    nt.links.new(at.outputs['Fac'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(mr.outputs['Result'], mx.inputs['Factor'])
    mx.inputs['A'].default_value = (*srgb(COL['VentBot']), 1); mx.inputs['B'].default_value = (*srgb(COL['VentTop']), 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    nt.links.new(mx.outputs['Result'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    m['emis'] = True
    return m


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, size, energy, color, target):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = energy; L.color = color
    ob = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; look_at(ob, target)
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


FONT_DIR = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts')
CS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def on_panel(x, y, z=0.0):
    """Punto del panel armado (local x, y, z hacia el ojo) en el mundo, y su giro para mirar al ojo."""
    P = bend(np.array(x), np.array(y), np.array(z), 1.0 / R_CURVE)
    return Vector(P.tolist()), -float(x) / R_CURVE


def text_obj(txt, size, x, y, font, color, align='LEFT', z=0.003):
    """Texto curvado con el panel: el renglón plano se iría detrás de la ventana (el panel se curva hacia el ojo)."""
    cu = bpy.data.curves.new('T_' + txt[:10], 'FONT'); cu.body = txt; cu.size = size; cu.align_x = align
    cu.font = bpy.data.fonts.load(os.path.join(FONT_DIR, font), check_existing=True)
    tmp = bpy.data.objects.new('__t', cu); bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp, do_unlink=True)
    co = np.array([v.co[:] for v in me.vertices])
    P = bend(x + co[:, 0], y + co[:, 1], np.full(len(co), z), 1.0 / R_CURVE)
    me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update()
    ob = bpy.data.objects.new('TXT_' + txt[:10], me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new('M_TXT_' + txt[:6])
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    me.materials.append(m)
    return ob


def line_obj(name, pts, width, color):
    """Línea fina (cinta) entre puntos del panel, más un punto en la punta."""
    me = bpy.data.meshes.new(name); verts, faces = [], []
    for i, (x, y) in enumerate(pts):
        a, _ = on_panel(x, y + width / 2, 0.004); b, _ = on_panel(x, y - width / 2, 0.004)
        verts += [a[:], b[:]]
        if i:
            k = 2 * i; faces.append((k - 2, k - 1, k + 1, k))
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new('M_' + name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1)
    nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    me.materials.append(m)
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.0055, fill_type='NGON')
    d = bpy.context.active_object; d.name = name + '_punto'
    loc, rz = on_panel(pts[-1][0], pts[-1][1], 0.0045); d.location = loc; d.rotation_euler = (math.radians(90), 0, rz)
    d.data.materials.append(m)
    return ob


def append_objects(path, names):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in src.objects if n in names or any(n.startswith(p) for p in names)]
    out = []
    for o in dst.objects:
        if o is None or o.type != 'MESH':
            continue
        bpy.context.scene.collection.objects.link(o); out.append(o)
    return out


def add_context():
    """Como en Inner Canvas: la paleta y el mando grandes 7 cm delante de la ventana, con un título y dos rótulos."""
    white = srgb('#4A4744') if WIN == 'C' else srgb('#F4F2EE')     # sobre la lámina blanca, tinta oscura
    pal = append_objects(os.path.join(CS, 'DrawPaletteV5', 'PaletteTerrazas4_APROBADA.blend'), ['SM_PaletteTerr4_'])
    piv = bpy.data.objects.new('PAL_PIVOT', None); bpy.context.scene.collection.objects.link(piv)
    for o in pal:
        o.parent = piv
    loc, rz = on_panel(-0.20, -0.04, 0.07)
    piv.location = loc; piv.rotation_euler = (math.radians(90), 0, rz); piv.scale = (0.91, 0.91, 0.91)
    mv = append_objects(os.path.join(CS, 'MandoV2', 'renders', 'MandoV2_blanco.blend'), ['MV2_'])
    piv2 = bpy.data.objects.new('MANDO_PIVOT', None); bpy.context.scene.collection.objects.link(piv2)
    for o in mv:
        o.parent = piv2
    loc2, rz2 = on_panel(0.27, -0.06, 0.07)
    piv2.location = loc2
    piv2.rotation_euler = (Matrix.Rotation(rz2, 4, 'Z') @ Matrix.Rotation(math.radians(150), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'X')).to_euler()
    piv2.scale = (1.8, 1.8, 1.8)
    text_obj('Instructions', 0.042, -0.56, 0.23, 'Avenir Book.ttf', white)
    text_obj('Choose a color', 0.026, -0.56, 0.08, 'Avenir Book.ttf', white)
    line_obj('L_color', [(-0.38, 0.09), (-0.27, 0.09), (-0.20, 0.03)], 0.0022, white)
    text_obj('Press the trigger to draw', 0.026, 0.56, -0.22, 'Avenir Book.ttf', white, align='RIGHT')
    line_obj('L_draw', [(0.56 - 0.0, -0.20), (0.40, -0.20), (0.30, -0.10)], 0.0022, white)
    REPORT['contexto'] = dict(paleta=len(pal), mando=len(mv))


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
        'Losa': principled('M_PN_Losa', srgb(COL['Losa']), 0.7, spec=0.25, sss=0.08, bump=0.15),
        'Marco': principled('M_PN_Marco', srgb(COL['Marco']), 0.62, spec=0.3, sss=0.1, bump=0.15),
        'Junta': principled('M_PN_Junta', srgb(COL['Junta']), 0.9, spec=0.1),
        'Ventana': window_material(WIN),
    }
    # topología
    fe, fz, ft = frame_profile(1, 1); le, lz, lt = slab_profile(fe[-1], 1, 1, 1)
    nF, nL = len(fe), len(le)
    win = make_obj('PN_Ventana', NRING_W * NS, faces_grid(NRING_W, NS), [mats['Ventana']])
    mar = make_obj('PN_Marco', nF * NS, faces_grid(nF, NS), [mats['Marco'], mats['Junta']])
    los = make_obj('PN_Losa', (nL + NRING_B) * NS, faces_grid(nL + NRING_B, NS), [mats['Losa'], mats['Junta']])
    # material por fila del perfil (las juntas en Gap)
    for ob, types, nrows in ((mar, ft, nF), (los, lt + ['L'] * NRING_B, nL + NRING_B)):
        mi = np.zeros(len(ob.data.polygons), dtype=np.int32)
        for i in range(nrows - 1):
            jj = types[i] == 'J' and types[i + 1] == 'J'
            if jj:
                mi[i * NS:(i + 1) * NS] = 1
        ob.data.polygons.foreach_set('material_index', mi)
    gy_at = win.data.attributes.new('gy', 'FLOAT', 'POINT')

    def apply_pose(t):
        pp = pose_params(t)
        pos, _, _, gy = build_positions(pp)
        for ob, key in ((win, 'Ventana'), (mar, 'Marco'), (los, 'Losa')):
            ob.data.vertices.foreach_set('co', pos[key].astype(np.float32).ravel()); ob.data.update()
        win.data.attributes['gy'].data.foreach_set('value', gy.astype(np.float32))
        vis = pp['by'] > 1e-4
        for ob in (win, mar, los):
            ob.hide_render = not vis
        return pp

    apply_pose(99.0)
    REPORT['tris'] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (win, mar, los)}
    world('#3F4451', '#9AA3BD', 0.16)
    ctr = Vector((0.0, DIST - 0.05, EYE - BELOW))
    lights = [area('KEY', ctr + Vector((-1.6, -1.4, 1.6)), 2.0, 260, (1.0, 0.975, 0.95), ctr),
              area('FILL', ctr + Vector((1.9, -1.0, 0.3)), 2.5, 70, (0.8, 0.86, 1.0), ctr),
              area('RIM', ctr + Vector((0.6, 1.8, 1.0)), 1.6, 180, (0.9, 0.93, 1.0), ctr)]
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    eye = Vector((0.0, 0.0, EYE))

    def cam_at(loc, target, lens):
        cam.location = Vector(loc); look_at(cam, target); cd.lens = lens

    views = {
        '1': ('vista_del_usuario', lambda: cam_at(eye, eye + Vector((0, 1, -0.012)), 26)),
        '2': ('tres_cuartos', lambda: cam_at(ctr + Vector((-1.55, -1.05, 0.35)), ctr + Vector((0.08, 0.0, -0.03)), 40)),
        '3': ('canto', lambda: cam_at(Vector((-0.40, 1.08, EYE + 0.38)), Vector((-0.60, 1.33, EYE + 0.27)), 55)),
        '4': ('desde_arriba', lambda: cam_at(Vector((0.0, 0.62, EYE + 2.8)), Vector((0.0, 0.62, EYE)), 34)),
        '5': ('sin_luz', lambda: cam_at(eye, eye + Vector((0, 1, -0.012)), 26)),
        '6': ('perfil_de_canto', lambda: cam_at(Vector((-1.55, 1.05, EYE + 0.12)), Vector((-0.55, 1.33, EYE - 0.02)), 50)),
        '7': ('contexto', lambda: cam_at(eye, eye + Vector((0, 1, -0.012)), 26)),
        '8': ('contexto_cerca', lambda: cam_at(eye + Vector((0.0, 0.55, -0.03)), eye + Vector((0.0, 1.5, -0.06)), 30)),
    }
    base_objs = set(bpy.data.objects)
    if any(k_ in VIEWS for k_ in ('7', '8')):
        add_context()
    ctx_objs = [o for o in bpy.data.objects if o not in base_objs]
    for k_ in VIEWS:
        if k_ not in views:
            continue
        nm, setup = views[k_]
        setup()
        for o in ctx_objs:
            o.hide_render = k_ not in ('7', '8')
        unlit = k_ == '5'
        saved = {}
        if unlit:
            for L in lights:
                L.hide_render = True
            world('#3F4451', '#000000', 0.0)
            for kk in ('Losa', 'Marco', 'Junta'):
                b = bsdf(mats[kk]); saved[kk] = b.inputs['Emission Strength'].default_value
                b.inputs['Emission Color'].default_value = (*srgb(COL[kk]), 1); b.inputs['Emission Strength'].default_value = 1.0
        sc.render.filepath = os.path.join(OUT, f'panel_{WIN}_{k_}_{nm}.png')
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
        if unlit:
            for L in lights:
                L.hide_render = False
            world('#3F4451', '#9AA3BD', 0.16)
            for kk in ('Losa', 'Marco', 'Junta'):
                bsdf(mats[kk]).inputs['Emission Strength'].default_value = saved[kk]
    if ANIM:
        # vista previa del armado: desde el centro en 0 hasta su forma (1,6 s), pausa, y se deshace al revés (1,2 s)
        od = os.path.join(OUT, 'armado'); os.makedirs(od, exist_ok=True)
        cam_at(eye + Vector((-0.30, -0.25, 0.12)), ctr + Vector((0.04, 0.0, -0.03)), 24)
        fps = 30
        seq = [k / fps for k in range(int(1.6 * fps) + 1)] + [1.6] * 18 + [1.6 * (1 - k / (1.2 * fps)) for k in range(1, int(1.2 * fps) + 1)] + [0.0] * 6
        seq = seq[:ANIM] if ANIM > 1 else seq
        if os.environ.get('PN_TIMES'):
            seq = [float(x) for x in os.environ['PN_TIMES'].split(',')]
        cache = {}
        for fi, t in enumerate(seq):
            dst = os.path.join(od, f'p_{fi:03d}.png'); key = round(t, 4)
            if key in cache:
                import shutil; shutil.copyfile(cache[key], dst); continue
            apply_pose(t)
            sc.render.filepath = dst; bpy.ops.render.render(write_still=True); cache[key] = dst
        apply_pose(99.0)
        REPORT['anim_frames'] = len(seq)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', f'Panel_{WIN}.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('PN_REPORT ' + json.dumps(REPORT))
