# gen_contenedor2.py — v5 (2026-11-22): el CONTENEDOR y el HUD como UN SOLO OBJETO orgánico.
#
# Beltrán, sobre la v4: "lo hiciste muy literal de dos medias esferas y lo otro plano. Se sienten tres piezas distintas.
# Unidas deberían sentirse como un solo objeto, ergonómico, orgánico, elegante también" + "esto va con una pequeña
# curvatura para la Quest" + (antes) "las barras de carga son como una gota que inicia delgada y termina gruesa".
#
# Cómo: el cuerpo es una SUPERFICIE IMPLÍCITA (SDF): las formas se FUNDEN (unión suave), no se pegan.
#   contenedor = canto rodado: un disco de canto grueso redondeado fundido con una espalda de lente; adelante una CUNA
#                (resta suave de la esfera de la ameba: el borde blando es la membrana que cede bajo su peso)
#   HUD        = dos contenedores en los extremos fundidos con una cintura más delgada; en la cintura, un rebaje suave
#                donde va la ventana del EEG (lámina de vidrio); todo con una curvatura leve alrededor del eje vertical
#   cargas     = 5 GOTAS en sobre-relieve sobre la pendiente de la cuna (cola fina → cabeza gruesa, horario)
# Malla: "surface nets" sobre la grilla del SDF + proyección exacta a la superficie. Unidades: RC = radio del contenedor.
#
# Uso: blender --background --factory-startup --python gen_contenedor2.py -- <dir> <muestras> <vistas>  env CT_RES, CT_H
import bpy, bmesh, os, sys, json, math, time, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else [str(i) for i in range(1, 11)]
RES = tuple(int(x) for x in os.environ.get('CT_RES', '1600x1000').split('x'))
HGRID = float(os.environ.get('CT_H', '0.014'))     # paso de la grilla del SDF (en RC)
REPORT = {}

# ---- medidas (RC = radio del contenedor)
RC_SOLO, RC_HUD = 0.05, 0.034          # m: el contenedor solo (Ø 10 cm de referencia) y en el HUD
# canto rodado
DISC_Z, DISC_E, DISC_H = -0.06, 0.20, 0.17       # disco: centro z, radio del canto, medio espesor (frente en +0,11)
BACK_C, BACK_R = -0.14, (0.86, 0.86, 0.66)        # espalda de lente (fundida con el disco)
K_BODY = 0.30                                     # cuánto se funden (más = más orgánico)
# la cuna (la membrana que cede bajo la ameba)
RA, ZC, GAP = 0.72, 0.04, 0.025                   # ameba: radio, centro; aire entre ameba y membrana
K_CUNA = 0.24                                     # borde blando de la cuna (la membrana)
EMPTY_R, EMPTY_DEPTH = 2.4, 0.26                  # sin ameba: plato apenas hundido (esfera grande, poco honda)
# gotas de carga
ARC_R, ARC_H = 0.86, 0.050
ARC_W0, ARC_W1, ARC_TAPER, ARC_DRIFT = 0.040, 0.100, 1.25, 0.045
ARC_SPAN = 63.0
STAGES = [('Entering', '#DCE8F8', '#4F8BFF', 90.0), ('Recognizing', '#F4DADA', '#FF5A5A', 18.0),
          ('Loving', '#E2DAF4', '#9257FF', -54.0), ('Attracting', '#F7E6D6', '#FF9A3D', -126.0),
          ('Surrounding', '#D6F1E4', '#2FD98C', -198.0)]
CARGA = [1.0, 1.0, 0.6, 0.0, 0.0]
# HUD
HUD_D = 2.75                                      # centros de los contenedores
# 🟢 Beltrán (v5 "parece un hueso de caricatura"): "mantener más o menos la forma original donde el centro es del MISMO
# ALTO que los bordes; simplemente que la unión de todo se vea más orgánica" → de frente una PÍLDORA limpia (el centro
# del alto de los contenedores, con el mismo frente y el mismo canto); lo orgánico va en la PROFUNDIDAD: los contenedores
# tienen la espalda honda y el centro es más delgado, fundidos sin costura (como la vista de arriba de su boceto)
BRIDGE_C, BRIDGE_B, BRIDGE_R = -0.045, (2.75, 0.985, 0.155), 0.155  # centro: mismo frente (+0,11), espalda a −0,20
K_BRIDGE = 0.30
WIN_B, WIN_Z, WIN_R = (1.25, 0.58, 0.07), 0.10, 0.30               # ventana del EEG: rebaje blando en forma de píldora
# 🟡 curvatura (Beltrán: "una pequeña curvatura para la Quest"). Signo: −1 = los extremos hacia atrás (convexo; lo que
# eligió para el HUD de hoy, "para el otro lado") · +1 = hacia el usuario (cóncavo, como el panel). Radio en RC.
HUD_BEND_SIGN = int(os.environ.get('CT_BEND', '-1'))
HUD_BEND_R = 18.0                                 # ≈ ±12° en los extremos: leve
COL = {'Cuerpo': '#F4F2EE', 'Ameba': '#C9D8F5', 'Lente': '#F7F6F3', 'EEG': '#BFD2FF', 'Dato': '#F1E7DA'}


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ------------------------------------------------------------------ SDF
def length(v):
    return np.sqrt((v * v).sum(-1))


def sd_sphere(p, c, r):
    return length(p - np.asarray(c)) - r


def sd_ellipsoid(p, c, r):
    q = (p - np.asarray(c)); r = np.asarray(r)
    k0 = length(q / r); k1 = length(q / (r * r))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def sd_disc(p, c, R, e, h):
    """Disco de canto redondeado (eje z): radio R, radio del canto e, medio espesor h."""
    q = p - np.asarray(c)
    dxy = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - (R - e); dz = np.abs(q[:, 2]) - (h - e)
    return np.minimum(np.maximum(dxy, dz), 0) + np.sqrt(np.maximum(dxy, 0) ** 2 + np.maximum(dz, 0) ** 2) - e


def sd_round_box(p, c, b, rr):
    q = np.abs(p - np.asarray(c)) - (np.asarray(b) - rr)
    return length(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - rr


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def cradle(w):
    """(centro z, radio) de la esfera que se resta: w = 1 con la ameba (cuna) · 0 vacío (plato apenas hundido)."""
    front = DISC_Z + DISC_H
    zc0, r0 = front - EMPTY_DEPTH + EMPTY_R, EMPTY_R
    zc1, r1 = ZC, RA + GAP
    return zc0 + (zc1 - zc0) * w, r0 + (r1 - r0) * w


def pod_raw(p, cx):
    disc = sd_disc(p, (cx, 0, DISC_Z), 1.0, DISC_E, DISC_H)
    back = sd_ellipsoid(p, (cx, 0, BACK_C), BACK_R)
    return smin(disc, back, K_BODY)


def cut_cradle(d, p, cx, w):
    zc, rr = cradle(w)
    return smax(d, -sd_sphere(p, (cx, 0, zc), rr), K_CUNA)


def sdf_container(w=1.0, cut_x=False):
    def f(p):
        d = cut_cradle(pod_raw(p, 0.0), p, 0.0, w)
        if cut_x:
            d = np.maximum(d, p[:, 0])                       # corte: se queda con x < 0
        return d
    return f


def sdf_hud(wL=1.0, wR=1.0):
    def f(p):
        body = smin(smin(pod_raw(p, -HUD_D), pod_raw(p, HUD_D), 0.05), sd_round_box(p, (0, 0, BRIDGE_C), BRIDGE_B, BRIDGE_R), K_BRIDGE)
        body = cut_cradle(body, p, -HUD_D, wL); body = cut_cradle(body, p, HUD_D, wR)
        body = smax(body, -sd_round_box(p, (0, 0, WIN_Z), WIN_B, WIN_R), 0.07)
        return body
    return f


def grad(f, p, e=1e-3):
    g = np.zeros_like(p)
    for i in range(3):
        d = np.zeros(3); d[i] = e
        g[:, i] = (f(p + d) - f(p - d)) / (2 * e)
    return g


# ------------------------------------------------------------------ malla: surface nets + proyección
def surface_nets(f, lo, hi, h):
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    xs = np.arange(lo[0], hi[0] + h, h); ys = np.arange(lo[1], hi[1] + h, h); zs = np.arange(lo[2], hi[2] + h, h)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    V = f(np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1)).reshape(X.shape)
    del X, Y, Z
    nx, ny, nz = V.shape
    ins = V < 0
    sl = lambda a, i, j, k: a[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k]
    anyi = np.zeros((nx - 1, ny - 1, nz - 1), bool); alli = np.ones_like(anyi)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                c = sl(ins, i, j, k); anyi |= c; alli &= c
    act = anyi & ~alli
    idx = -np.ones(act.shape, np.int64); n = int(act.sum()); idx[act] = np.arange(n)
    acc = np.zeros((n, 3)); cnt = np.zeros(n)
    corners = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    edges = [(a, b) for a in corners for b in corners if sum(abs(np.subtract(b, a))) == 1 and corners.index(a) < corners.index(b)]
    for a, b in edges:
        Va = sl(V, *a); Vb = sl(V, *b)
        m = act & ((Va < 0) != (Vb < 0))
        t = Va[m] / (Va[m] - Vb[m])
        ci = np.argwhere(m)
        pa = lo + (ci + np.array(a)) * h; pb = lo + (ci + np.array(b)) * h
        np.add.at(acc, idx[m], pa + t[:, None] * (pb - pa)); np.add.at(cnt, idx[m], 1)
    verts = acc / np.maximum(cnt, 1)[:, None]
    quads = []
    # aristas de la grilla con cambio de signo → quad con las 4 celdas alrededor
    m = (V[:-1, 1:-1, 1:-1] < 0) != (V[1:, 1:-1, 1:-1] < 0)
    i, j, k = np.nonzero(m); j = j + 1; k = k + 1
    quads.append(np.stack([idx[i, j - 1, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i, j - 1, k]], 1))
    m = (V[1:-1, :-1, 1:-1] < 0) != (V[1:-1, 1:, 1:-1] < 0)
    i, j, k = np.nonzero(m); i = i + 1; k = k + 1
    quads.append(np.stack([idx[i - 1, j, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i - 1, j, k]], 1))
    m = (V[1:-1, 1:-1, :-1] < 0) != (V[1:-1, 1:-1, 1:] < 0)
    i, j, k = np.nonzero(m); i = i + 1; j = j + 1
    quads.append(np.stack([idx[i - 1, j - 1, k], idx[i, j - 1, k], idx[i, j, k], idx[i - 1, j, k]], 1))
    Q = np.concatenate(quads); Q = Q[(Q >= 0).all(1)]
    for _ in range(3):                                         # a la superficie exacta
        d = f(verts); g = grad(f, verts, h * 0.25)
        verts = verts - (d / np.maximum((g * g).sum(1), 1e-9))[:, None] * g
    return verts, Q


def mesh_from(name, verts, quads, mats, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], quads.tolist()); me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def trace_front(f, xy, z0=0.6, it=120):
    """Baja por −z desde arriba hasta tocar la superficie (la cara de adelante): z y normal."""
    p = np.column_stack([xy, np.full(len(xy), z0)])
    for _ in range(it):
        d = f(p); p[:, 2] -= np.maximum(d, 0) * 0.9 + 1e-5
    g = grad(f, p); nrm = g / np.maximum(length(g), 1e-9)[:, None]
    return p, nrm


# ------------------------------------------------------------------ gotas de carga
NCU, NRA = 64, 7


def drop_verts(k, f, cx=0.0, grow=1.0, hgrow=1.0):
    _, _, _, thc = STAGES[k]
    span = math.radians(ARC_SPAN); L = ARC_R * span
    th_s = math.radians(thc) + span / 2

    def hw(sv):
        return 0.5 * (ARC_W0 + (ARC_W1 - ARC_W0) * np.clip(sv / L, 0, 1) ** ARC_TAPER)

    ell = max(L * grow, 1e-4)
    h0 = min(float(hw(0.0)), ell / 2); sA = h0
    sB = max(sA, ell - min(float(hw(ell)), ell / 2)); h1 = min(float(hw(sB)), ell / 2)
    q = NCU // 4; cont, spine = [], []
    for a_ in np.linspace(math.pi / 2, 3 * math.pi / 2, q, endpoint=False):
        cont.append((sA + h0 * math.cos(a_), h0 * math.sin(a_))); spine.append((sA, 0.0))
    for sv in np.linspace(sA, sB, q, endpoint=False):
        cont.append((sv, -float(hw(sv)))); spine.append((sv, 0.0))
    for a_ in np.linspace(-math.pi / 2, math.pi / 2, q, endpoint=False):
        cont.append((sB + h1 * math.cos(a_), h1 * math.sin(a_))); spine.append((sB, 0.0))
    for sv in np.linspace(sB, sA, q, endpoint=False):
        cont.append((sv, float(hw(sv)))); spine.append((sv, 0.0))
    cont = np.array(cont); spine = np.array(spine)
    fr = np.linspace(1.0, 0.0, NRA)
    P = spine[None] + fr[:, None, None] * (cont - spine)[None]
    s_, n_ = P[..., 0].ravel(), P[..., 1].ravel()
    loc_w = np.repeat((hw(spine[:, 0]) / (0.5 * ARC_W1))[None, :], NRA, 0).ravel()
    hgt = ARC_H * hgrow * (0.45 + 0.55 * loc_w) * np.repeat(np.sqrt(np.clip(1 - fr ** 2.2, 0, 1))[:, None], NCU, 1).ravel()
    th = th_s - s_ / ARC_R
    r = ARC_R * (1 - ARC_DRIFT / 2 + ARC_DRIFT * np.clip(s_ / L, 0, 1)) + n_
    xy = np.column_stack([cx + r * np.cos(th), r * np.sin(th)])
    p, nrm = trace_front(f, xy)
    V = p + nrm * (hgt + 0.002)[:, None]
    F = []
    for i in range(NRA - 1):
        for j in range(NCU):
            j2 = (j + 1) % NCU
            F.append((i * NCU + j, i * NCU + j2, (i + 1) * NCU + j2, (i + 1) * NCU + j))
    return V, np.array(F), (s_ / L)


# ------------------------------------------------------------------ curvatura del HUD
def bend(V, sign=None, R=None):
    sign = HUD_BEND_SIGN if sign is None else sign; R = HUD_BEND_R if R is None else R
    V = np.array(V, float); th = V[:, 0] / R
    if sign > 0:            # cóncavo: centro de la curva adelante (+z)
        x = (R - V[:, 2]) * np.sin(th); z = R - (R - V[:, 2]) * np.cos(th)
    else:                   # convexo: centro atrás (−z)
        x = (R + V[:, 2]) * np.sin(th); z = -R + (R + V[:, 2]) * np.cos(th)
    return np.column_stack([x, V[:, 1], z])


# ------------------------------------------------------------------ materiales y escena
def principled(name, color, rough, spec=0.3, sss=0.0, bump=0.0, emis=None, emis_str=0.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*srgb(color), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1.0, 0.75, 0.55)
        b.inputs['Subsurface Scale'].default_value = 0.004
    if emis:
        b.inputs['Emission Color'].default_value = (*srgb(emis), 1); b.inputs['Emission Strength'].default_value = emis_str
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 45.0; tex.inputs['Detail'].default_value = 6
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], tex.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.002
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m


def drop_material(k):
    nm, pastel, luz, _ = STAGES[k]
    m = principled(f'M_CT_Carga_{nm}', pastel, 0.6, spec=0.2, sss=0.15)
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 't'
    vl = nt.nodes.new('ShaderNodeValue'); vl.name = 'Carga'; vl.outputs[0].default_value = CARGA[k]
    cmp_ = nt.nodes.new('ShaderNodeMath'); cmp_.operation = 'LESS_THAN'
    nt.links.new(at.outputs['Fac'], cmp_.inputs[0]); nt.links.new(vl.outputs[0], cmp_.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 4.0
    nt.links.new(cmp_.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value = (*srgb(luz), 1)
    return m


def glass_edge(name, color, base_opac, edge_opac, glow=1.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = base_opac; mr.inputs['To Max'].default_value = edge_opac
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(color), 1); em.inputs['Strength'].default_value = glow
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mr.outputs['Result'], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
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


def empty(name, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), scale=1.0):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = rot; e.scale = (scale, scale, scale)
    return e


def sphere(name, c, r, mat, parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=c)
    s = bpy.context.active_object; s.name = name; s.parent = parent
    for p in s.data.polygons:
        p.use_smooth = True
    s.data.materials.append(mat)
    return s


def build_container(tag, parent, mats, f, w, ameba=True, drops=True, cut=False):
    t0 = time.time()
    lo, hi = (-1.12, -1.12, -0.92), (1.12, 1.12, 0.30)
    V, Q = surface_nets(f, lo, hi, HGRID)
    obs = {'Cuerpo': mesh_from(f'CT{tag}_Cuerpo', V, Q, [mats['Cuerpo']], parent)}
    if drops:
        for k in range(5):
            Vd, Fd, tt = drop_verts(k, f)
            ob = mesh_from(f'CT{tag}_Gota{k}_{STAGES[k][0]}', Vd, Fd, [mats[f'Carga{k}']], parent)
            ob.data.attributes.new('t', 'FLOAT', 'POINT').data.foreach_set('value', tt.astype(np.float32))
            obs[f'Gota{k}'] = ob
    if ameba:
        obs['Ameba'] = sphere(f'CT{tag}_AmebaProvisoria', (0, 0, ZC), RA, mats['Ameba'], parent)
    REPORT.setdefault('mallas', {})[tag or 'solo'] = dict(verts=len(V), quads=len(Q), s=round(time.time() - t0, 1))
    return obs


def build_hud(tag, parent, mats):
    t0 = time.time()
    f = sdf_hud(1.0, 1.0)
    lo, hi = (-HUD_D - 1.12, -1.12, -0.92), (HUD_D + 1.12, 1.12, 0.30)
    V, Q = surface_nets(f, lo, hi, HGRID * 1.25)
    obs = {'Cuerpo': mesh_from(f'HUD{tag}_Cuerpo', bend(V), Q, [mats['Cuerpo']], parent)}
    for k in range(5):
        Vd, Fd, tt = drop_verts(k, f, cx=HUD_D)
        ob = mesh_from(f'HUD{tag}_Gota{k}_{STAGES[k][0]}', bend(Vd), Fd, [mats[f'Carga{k}']], parent)
        ob.data.attributes.new('t', 'FLOAT', 'POINT').data.foreach_set('value', tt.astype(np.float32))
    for side, cx, mat in (('Izq', -HUD_D, mats['Dato']), ('Der', HUD_D, mats['Ameba'])):
        c = bend(np.array([[cx, 0.0, ZC]]))[0]
        s = sphere(f'HUD{tag}_{"DatoEtapa" if side == "Izq" else "AmebaProvisoria"}', tuple(c), RA, mat, parent)
    # ventana del EEG: lámina de vidrio en el rebaje + un EEG de muestra (el real es el widget)
    bx, by = WIN_B[0] - 0.05, WIN_B[1] - 0.05
    nx_, ny_ = 80, 24
    xs = np.linspace(-bx, bx, nx_); ys = np.linspace(-by, by, ny_)
    XY = np.array([(x, y) for y in ys for x in xs])
    p, _ = trace_front(f, XY)
    Vw = p + np.array([0, 0, 0.012])
    Fw = [(j * nx_ + i, j * nx_ + i + 1, (j + 1) * nx_ + i + 1, (j + 1) * nx_ + i) for j in range(ny_ - 1) for i in range(nx_ - 1)]
    mesh_from(f'HUD{tag}_Ventana', bend(Vw), np.array(Fw), [mats['Lente']], parent)
    xs = np.linspace(-bx * 0.92, bx * 0.92, 360)
    yy = 0.15 * np.sin(xs * 9.0) * np.exp(-0.25 * xs ** 2) + 0.06 * np.sin(xs * 27 + 1.3) + 0.025 * np.sin(xs * 71)
    pe, _ = trace_front(f, np.column_stack([xs, yy]))
    pe = bend(pe + np.array([0, 0, 0.02]))
    cu = bpy.data.curves.new(f'HUD{tag}_EEG', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.008
    sp = cu.splines.new('POLY'); sp.points.add(len(pe) - 1)
    for i, q in enumerate(pe):
        sp.points[i].co = (q[0], q[1], q[2], 1)
    eeg = bpy.data.objects.new(f'HUD{tag}_EEG', cu); bpy.context.scene.collection.objects.link(eeg); eeg.parent = parent
    cu.materials.append(mats['EEG'])
    REPORT.setdefault('mallas', {})['hud' + tag] = dict(verts=len(V), quads=len(Q), s=round(time.time() - t0, 1))


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException as ex:
        REPORT['gpu_error'] = repr(ex)
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except BaseException:
        pass
    mats = {'Cuerpo': principled('M_CT_Cuerpo', COL['Cuerpo'], 0.8, spec=0.24, sss=0.06, bump=0.05),
            'Ameba': principled('M_CT_Ameba', COL['Ameba'], 0.32, spec=0.5, sss=0.7, emis='#B9CCFF', emis_str=0.35),
            'Dato': principled('M_CT_DatoEtapa', COL['Dato'], 0.35, spec=0.45, sss=0.6, emis='#FFE3C4', emis_str=0.3),
            'Lente': glass_edge('M_HUD_Ventana', COL['Lente'], 0.05, 0.4, 0.8)}
    eem = bpy.data.materials.new('M_HUD_EEG'); eem.use_nodes = True
    eb = next(n for n in eem.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    eb.inputs['Base Color'].default_value = (*srgb(COL['EEG']), 1); eb.inputs['Emission Color'].default_value = (*srgb('#6F9BFF'), 1)
    eb.inputs['Emission Strength'].default_value = 3.0
    mats['EEG'] = eem
    for k in range(5):
        mats[f'Carga{k}'] = drop_material(k)
    need = set(VIEWS)
    groups = {}
    if need & {'1', '2', '3'}:
        r = empty('C_Raiz', (0, 0, 0.30), scale=RC_SOLO); groups['C'] = [r] + list(build_container('', r, mats, sdf_container(1.0), 1.0).values())
    if '4' in need:
        r = empty('K_Raiz', (0, 0, 0.30), scale=RC_SOLO); groups['K'] = [r] + list(build_container('K', r, mats, sdf_container(1.0, True), 1.0, drops=False).values())
    if need & {'5', '6'}:
        r = empty('V_Raiz', (0, 0, 0.30), scale=RC_SOLO); groups['V'] = [r] + list(build_container('V', r, mats, sdf_container(0.0), 0.0, ameba=False).values())
    if need & {'7', '8', '9'}:
        r = empty('H_Raiz', (0, 0, 0.30), scale=RC_HUD); n0 = set(bpy.data.objects); build_hud('', r, mats)
        groups['H'] = [o for o in bpy.data.objects if o not in n0] + [r]
    if '10' in need:
        HUD_BEND_SIGN = -HUD_BEND_SIGN
        r = empty('H2_Raiz', (0, 0, 0.30), scale=RC_HUD); n0 = set(bpy.data.objects)
        build_hud('2', r, mats)
        groups['H2'] = [o for o in bpy.data.objects if o not in n0] + [r]
    REPORT['cuna'] = dict(cradle_con_ameba=[round(x, 3) for x in cradle(1.0)], vacio=[round(x, 3) for x in cradle(0.0)])

    world('#34373E', '#8E96AA', 0.05)
    tgt = Vector((0.0, 0.0, 0.30))
    area('KEY', tgt + Vector((-0.50, -0.10, 0.40)), 0.22, 30, (1.0, 0.97, 0.93), tgt)
    area('FILL', tgt + Vector((0.50, -0.55, -0.10)), 0.6, 2.4, (0.84, 0.88, 1.0), tgt)
    area('RIM', tgt + Vector((0.35, 0.55, 0.40)), 0.3, 16, (0.92, 0.94, 1.0), tgt)
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam

    def cam_at(loc, target, lens):
        cam.location = Vector(loc); look_at(cam, target); cd.lens = lens

    c0 = Vector((0, 0, 0.30))
    views = {
        '1': ('frente', 'C', lambda: cam_at(c0 + Vector((0.0, -0.27, 0.025)), c0, 50)),
        '2': ('tres_cuartos', 'C', lambda: cam_at(c0 + Vector((-0.19, -0.19, 0.075)), c0 + Vector((0, 0.004, -0.003)), 50)),
        '3': ('perfil', 'C', lambda: cam_at(c0 + Vector((-0.27, 0.0, 0.012)), c0 + Vector((0, 0.008, 0)), 50)),
        '4': ('corte', 'K', lambda: cam_at(c0 + Vector((0.26, -0.04, 0.03)), c0 + Vector((0, 0.008, 0)), 50)),
        '5': ('vacio_tres_cuartos', 'V', lambda: cam_at(c0 + Vector((-0.17, -0.19, 0.11)), c0, 50)),
        '6': ('vacio_frente', 'V', lambda: cam_at(c0 + Vector((0.0, -0.27, 0.02)), c0, 50)),
        '7': ('hud_frente', 'H', lambda: cam_at(c0 + Vector((0.0, -0.44, 0.02)), c0, 50)),
        '8': ('hud_tres_cuartos', 'H', lambda: cam_at(c0 + Vector((-0.30, -0.33, 0.12)), c0 + Vector((0, 0.01, 0)), 50)),
        '9': ('hud_desde_arriba', 'H', lambda: cam_at(c0 + Vector((0.0, -0.06, 0.44)), c0 + Vector((0, -0.005, 0)), 50)),
        '10': ('hud_desde_arriba_otra_curva', 'H2', lambda: cam_at(c0 + Vector((0.0, -0.06, 0.44)), c0 + Vector((0, -0.005, 0)), 50)),
    }
    for k_ in VIEWS:
        if k_ not in views:
            continue
        nm, grp, setup = views[k_]
        for g, obs in groups.items():
            for o in obs:
                o.hide_render = g != grp
        setup()
        sc.render.filepath = os.path.join(OUT, f'contenedor_{k_}_{nm}.png')
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'Contenedor_v5.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('CT_REPORT ' + json.dumps(REPORT))
