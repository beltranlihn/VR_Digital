# gen_contenedor.py — PROPUESTA 2026-11-22: el CONTENEDOR de la proto ameba y el HUD nuevo (pedido de Beltrán).
#
# Beltrán: "no es un anillo, es un contenedor donde va la proto ameba... casi el mismo tamaño de la ameba... con esos
# 5 espacios de luz de carga. Que se sienta el peso de la protoameba sobre el contenedor, como hundiendo su membrana...
# cada zona de luz de carga es un sobre relieve iluminado en esta membrana. El HUD tiene contenedores a ambos lados: en
# uno la proto ameba, en el otro distinta data según la etapa. El contenedor se arma de 0 como el panel, y luego el HUD."
#
# CONTENEDOR (cara hacia +Z local; todo en unidades del radio del contenedor RC):
#   Cúpula   — lente convexa detrás (el domo del perfil de su boceto), con la junta oscura de la familia contra el aro
#   Aro      — el frente: anillo de canto redondeado (r 0,93 → 1)
#   Membrana — el centro: plato apenas hundido; con la ameba se hunde en una CUNA que la abraza por detrás (perfil de
#              membrana tensa: logarítmico desde el aro hasta tocar la esfera, y desde ahí sigue la esfera)
#   Cargas   — 5 cintas en SOBRE-RELIEVE sobre la pendiente de la membrana, cada una su pieza, con luz y avance de carga
#   (la ameba la pone Unreal: acá hay una esfera provisoria para ver el peso)
# HUD: dos contenedores en los extremos y una LENTE delgada translúcida para el EEG entre ellos (bordes tangentes).
#
# Uso: blender --background --factory-startup --python gen_contenedor.py -- <dir> <muestras> <vistas>   env CT_RES
import bpy, bmesh, os, sys, json, math, time, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5', '6', '7', '8', '9']
RES = tuple(int(x) for x in os.environ.get('CT_RES', '1600x1000').split('x'))
REPORT = {}

# ---- medidas (en RC = radio del contenedor)
RC = 0.05                 # m: contenedor de Ø 10 cm de referencia (en Unreal se escala: grande al frente, chico en el HUD)
RM = 0.94                 # abertura de la membrana (borde interior del aro): aro fino
TP = 0.085                # espesor del aro
R_DOME, JW, DD, N_DOME = 0.975, 0.015, 0.66, 2.4    # cúpula: radio, junta oscura, hondura, forma (superelipse)
RA, ZC = 0.72, 0.04       # ameba: radio y centro (casi en el plano del aro, como el perfil del boceto: su mitad de atrás se hunde)
D_SHALLOW = 0.30          # hondura de la membrana SIN ameba
ARC_R, ARC_H = 0.835, 0.050
# 🟢 Beltrán (11-22): "fíjate lo orgánico de mi dibujo, las barras de carga son como una GOTA que inicia delgada y termina
# gruesa" → cada cinta: cola fina → cabeza gruesa en el sentido de la carga (horario), y se abre un poco hacia afuera
# (medido en su dibujo: la cabeza ~4 % más afuera que la cola) → el conjunto es una espiral suave, no un círculo
ARC_W0, ARC_W1, ARC_TAPER = 0.040, 0.100, 1.25      # ancho en la cola y en la cabeza; curva del engrosamiento
ARC_DRIFT = 0.045                                   # cuánto se abre hacia afuera de la cola a la cabeza (fracción de ARC_R)
ARC_SPAN, ARC_STEP = 63.0, 72.0
# etapas en el orden de la obra, HORARIO desde arriba (como el boceto de Beltrán): (nombre, pastel, luz, ángulo central)
STAGES = [('Entering', '#DCE8F8', '#4F8BFF', 90.0), ('Recognizing', '#F4DADA', '#FF5A5A', 18.0),
          ('Loving', '#E2DAF4', '#9257FF', -54.0), ('Attracting', '#F7E6D6', '#FF9A3D', -126.0),
          ('Surrounding', '#D6F1E4', '#2FD98C', -198.0)]
CARGA = [1.0, 1.0, 0.6, 0.0, 0.0]                  # la vista previa: Entering y Recognizing cargadas, Loving a medias
NS = 192                  # muestras alrededor
HUD_DX, HUD_RC = 2.75, 0.034                       # HUD: centros de los contenedores (en RC) y su RC en metros
COL = {'Membrana': '#F8F7F4', 'Aro': '#ECE9E3', 'Cupula': '#E2DED7', 'Junta': '#4A4744', 'Ameba': '#C9D8F5',
       'Lente': '#F7F6F3', 'EEG': '#BFD2FF'}


def sm(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ------------------------------------------------------------------ la membrana (perfil)
def solve_cradle(ra, zc, rm):
    """Membrana tensa empujada por una esfera: z = A·ln(r/rm) desde el aro hasta tocarla (tangente) en rc."""
    def f(rc):
        s = math.sqrt(ra * ra - rc * rc); return (rc * rc / s) * math.log(rc / rm) - (zc - s)
    lo, hi = 1e-3, ra * 0.9999
    for _ in range(90):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    rc = (lo + hi) / 2
    return rc, rc * rc / math.sqrt(ra * ra - rc * rc)


ZCM = ZC - 0.008                                    # la membrana va apenas detrás de la ameba (no se tocan)
RCONT, A_LOG = solve_cradle(RA, ZCM, RM)


def membrane_z(r, w):
    """w = peso de la ameba (0 = sin ameba, plato apenas hundido · 1 = cuna)."""
    r = np.asarray(r, float)
    zs = -D_SHALLOW * np.clip(1 - (r / RM) ** 2, 0, 1) ** 1.4
    zd = np.where(r < RCONT, ZCM - np.sqrt(np.maximum(RA ** 2 - r ** 2, 0)), A_LOG * np.log(np.maximum(r, 1e-6) / RM))
    z = zs * (1 - w) + zd * w
    return np.where(r > RM, -(r - RM) * 0.9, z)      # por fuera de la abertura se mete bajo el aro


def membrane_dzdr(r, w, h=1e-4):
    return (membrane_z(r + h, w) - membrane_z(r - h, w)) / (2 * h)


# ------------------------------------------------------------------ topología fija
def grid_faces(nrow, ncol, wrap_col=True, wrap_row=False):
    F = []
    for i in range(nrow if wrap_row else nrow - 1):
        i2 = (i + 1) % nrow
        for j in range(ncol if wrap_col else ncol - 1):
            j2 = (j + 1) % ncol
            F.append((i * ncol + j, i * ncol + j2, i2 * ncol + j2, i2 * ncol + j))
    return F


def make_obj(name, verts, faces, mats, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def revolve_pts(r, z):
    th = np.linspace(0, 2 * np.pi, NS, endpoint=False)
    r = np.asarray(r)[:, None]; z = np.asarray(z)[:, None] * np.ones((1, NS))
    return np.stack([r * np.cos(th)[None], r * np.sin(th)[None], z], -1).reshape(-1, 3)


def rounded_rect_loop(ri, ro, zb, zf, rad, n=8):
    """Sección del aro: rectángulo de cantos redondeados en (r, z), cerrado. rad = (frente-int, frente-ext, atrás-ext, atrás-int)."""
    fi, fo, bo, bi = rad
    pts = []
    def corner(cx, cz, rr, a0, a1):
        for a in np.linspace(a0, a1, n):
            pts.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    corner(ri + fi, zf - fi, fi, math.pi, math.pi / 2)            # frente-interior
    corner(ro - fo, zf - fo, fo, math.pi / 2, 0)                  # frente-exterior
    corner(ro - bo, zb + bo, bo, 0, -math.pi / 2)                 # atrás-exterior
    corner(ri + bi, zb + bi, bi, -math.pi / 2, -math.pi)          # atrás-interior
    return np.array(pts)


# ------------------------------------------------------------------ piezas del contenedor
NR_M = 90
UM = np.linspace(0, 1, NR_M)


def membrane_verts(w, rmax=RM + 0.03):
    r = rmax * UM
    z = membrane_z(r, w)
    return revolve_pts(r, z)


def rim_verts():
    L = rounded_rect_loop(RM - 0.012, 1.0, -TP, 0.0, (0.022, 0.03, 0.018, 0.012))
    return revolve_pts(L[:, 0], L[:, 1]), len(L)


def dome_verts(depth=DD):
    t = np.linspace(0, math.pi / 2, 48)
    r = [R_DOME, R_DOME, R_DOME] + list(R_DOME * np.cos(t[1:]) ** (2 / N_DOME))
    z0 = -TP - JW
    z = [-TP + 0.002, -TP - JW * 0.5, z0] + list(z0 - depth * np.sin(t[1:]) ** (2 / N_DOME))
    r[-1] = 0.0
    return revolve_pts(np.array(r), np.array(z)), len(r)


NCU, NRA = 64, 7                                    # cinta: contorno de estadio × anillos hacia el lomo


def arc_verts(k, w, grow=1.0, hgrow=1.0):
    """Cinta k = una GOTA sobre la membrana: cola fina (tapa chica) → cabeza gruesa (tapa grande), en sentido horario.
    El crecimiento la DIBUJA: la cola queda fija y la cabeza viaja; el ancho se toma de la forma final (nada se estira)."""
    _, _, _, thc = STAGES[k]
    span = math.radians(ARC_SPAN); L = ARC_R * span
    th_s = math.radians(thc) + span / 2                          # empieza en su extremo antihorario y corre HORARIO

    def hw(sv):
        return 0.5 * (ARC_W0 + (ARC_W1 - ARC_W0) * np.clip(sv / L, 0, 1) ** ARC_TAPER)

    ell = max(L * grow, 1e-4)
    h0 = min(hw(0.0), ell / 2)
    sA = h0
    sB = max(sA, ell - min(hw(ell), ell / 2))
    h1 = min(hw(sB), ell / 2) if grow < 1 else hw(L) * 0 + 0.5 * ARC_W1
    h1 = min(float(hw(sB)), ell / 2)
    q = NCU // 4
    cont, spine = [], []
    for a_ in np.linspace(math.pi / 2, 3 * math.pi / 2, q, endpoint=False):    # tapa de la cola (chica)
        cont.append((sA + h0 * math.cos(a_), h0 * math.sin(a_))); spine.append((sA, 0.0))
    for sv in np.linspace(sA, sB, q, endpoint=False):                          # lado de adentro
        cont.append((sv, -float(hw(sv)))); spine.append((sv, 0.0))
    for a_ in np.linspace(-math.pi / 2, math.pi / 2, q, endpoint=False):       # tapa de la cabeza (grande)
        cont.append((sB + h1 * math.cos(a_), h1 * math.sin(a_))); spine.append((sB, 0.0))
    for sv in np.linspace(sB, sA, q, endpoint=False):                          # lado de afuera
        cont.append((sv, float(hw(sv)))); spine.append((sv, 0.0))
    cont = np.array(cont); spine = np.array(spine)
    f = np.linspace(1.0, 0.0, NRA)                                             # del borde (al ras) al lomo
    P = spine[None] + f[:, None, None] * (cont - spine)[None]                  # (NRA, NCU, 2): (s, n)
    s_, n_ = P[..., 0], P[..., 1]
    loc_w = hw(spine[:, 0])[None, :] / (0.5 * ARC_W1)                          # el relieve es más alto donde es más gruesa
    hgt = ARC_H * hgrow * (0.45 + 0.55 * loc_w) * np.sqrt(np.clip(1 - f ** 2.2, 0, 1))[:, None]
    th = th_s - s_ / ARC_R
    r = ARC_R * (1 - ARC_DRIFT / 2 + ARC_DRIFT * np.clip(s_ / L, 0, 1)) + n_
    zb = membrane_z(r, w); dz = membrane_dzdr(r, w)
    nr_ = -dz / np.sqrt(1 + dz ** 2); nz_ = 1 / np.sqrt(1 + dz ** 2)
    x = (r + hgt * nr_) * np.cos(th); y = (r + hgt * nr_) * np.sin(th); z = zb + hgt * nz_ + 0.0015
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    tt = (s_ / L).reshape(-1)                                                  # avance de la carga (0 cola → 1 cabeza)
    return V, tt


def arc_faces():
    F = grid_faces(NRA, NCU, wrap_col=True)
    return F


# ------------------------------------------------------------------ materiales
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
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 60.0; tex.inputs['Detail'].default_value = 8
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], tex.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.002
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m


def arc_material(k):
    """Cinta de carga: pastel mate donde no cargó; luz de su etapa donde cargó (atributo t contra 'Carga')."""
    nm, pastel, luz, _ = STAGES[k]
    m = principled(f'M_CT_Carga_{nm}', pastel, 0.6, spec=0.2, sss=0.15)
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 't'
    vl = nt.nodes.new('ShaderNodeValue'); vl.name = 'Carga'; vl.outputs[0].default_value = CARGA[k]
    cmp_ = nt.nodes.new('ShaderNodeMath'); cmp_.operation = 'LESS_THAN'
    nt.links.new(at.outputs['Fac'], cmp_.inputs[0]); nt.links.new(vl.outputs[0], cmp_.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY_ADD'; mul.inputs[1].default_value = 4.0; mul.inputs[2].default_value = 0.0
    nt.links.new(cmp_.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value = (*srgb(luz), 1)
    return m


def glass_edge(name, color, base_opac, edge_opac, glow=1.0):
    """Lámina casi invisible de frente; el canto (rasante) se enciende: así se lee la forma de la lente."""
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


def translucent(name, color, opac, glow=0.9):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(color), 1); em.inputs['Strength'].default_value = glow
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = opac
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def ghost(m_src, name, opac):
    """Versión semitransparente de un material (vista de perfil 'transparente', como el boceto)."""
    m = m_src.copy(); m.name = name
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    src = out.inputs['Surface'].links[0].from_socket
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = opac
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(src, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


# ------------------------------------------------------------------ armar un contenedor
def build_container(tag, parent, mats, with_arcs=True, w=1.0, with_ameba=True):
    obs = {}
    mv = membrane_verts(w)
    obs['Membrana'] = make_obj(f'CT{tag}_Membrana', mv, grid_faces(NR_M, NS), [mats['Membrana']], parent)
    rv, nl = rim_verts()
    obs['Aro'] = make_obj(f'CT{tag}_Aro', rv, grid_faces(nl, NS, wrap_row=True), [mats['Aro']], parent)
    dv, nd = dome_verts()
    dome = make_obj(f'CT{tag}_Cupula', dv, grid_faces(nd, NS), [mats['Cupula'], mats['Junta']], parent)
    mi = np.zeros(len(dome.data.polygons), dtype=np.int32); mi[:2 * NS] = 1          # las dos primeras filas: la junta
    dome.data.polygons.foreach_set('material_index', mi)
    for p in dome.data.polygons:                                                       # la cúpula mira hacia afuera
        pass
    obs['Cupula'] = dome
    if with_arcs:
        for k in range(5):
            V, tt = arc_verts(k, w)
            ob = make_obj(f'CT{tag}_Carga{k}_{STAGES[k][0]}', V, arc_faces(), [mats[f'Carga{k}']], parent)
            at = ob.data.attributes.new('t', 'FLOAT', 'POINT'); at.data.foreach_set('value', tt.astype(np.float32))
            obs[f'Carga{k}'] = ob
    if with_ameba:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=RA, location=(0, 0, ZC))
        am = bpy.context.active_object; am.name = f'CT{tag}_AmebaProvisoria'; am.parent = parent
        for p in am.data.polygons:
            p.use_smooth = True
        am.data.materials.append(mats['Ameba']); obs['Ameba'] = am
    # normales hacia afuera en todo (cerrados o "estrellados" desde adentro)
    for key, ob in obs.items():
        if key in ('Ameba',):
            continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        if key == 'Aro':
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        else:
            for f_ in bm.faces:
                c = f_.calc_center_median()
                want = Vector((0, 0, 1)) if key in ('Membrana',) or key.startswith('Carga') else Vector((c.x, c.y, c.z + 0.2)).normalized()
                if f_.normal.dot(want) < 0:
                    f_.normal_flip()
        bm.to_mesh(ob.data); bm.free()
    return obs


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
    sc.render.film_transparent = False
    REPORT['cuna'] = dict(r_contacto=round(RCONT, 3), A=round(A_LOG, 3), hondura_centro=round(float(membrane_z(0.0, 1.0)), 3),
                          z_cinta=round(float(membrane_z(ARC_R, 1.0)), 3))
    mats = {'Membrana': principled('M_CT_Membrana', COL['Membrana'], 0.82, spec=0.22, sss=0.05, bump=0.16),
            'Aro': principled('M_CT_Aro', COL['Aro'], 0.68, spec=0.3, sss=0.08, bump=0.04),
            'Cupula': principled('M_CT_Cupula', COL['Cupula'], 0.7, spec=0.28, sss=0.06, bump=0.04),
            'Junta': principled('M_CT_Junta', COL['Junta'], 0.9, spec=0.1),
            'Ameba': principled('M_CT_Ameba', COL['Ameba'], 0.32, spec=0.5, sss=0.7, emis='#B9CCFF', emis_str=0.35)}
    for k in range(5):
        mats[f'Carga{k}'] = arc_material(k)
    # el contenedor solo (al frente, como se ve mientras carga) y el vacío al lado (sin ameba: plato apenas hundido)
    root = empty('CT_Raiz', (0, 0, 0.30), scale=RC)
    C = build_container('', root, mats, True, 1.0, True)
    root_v = empty('CTV_Raiz', (0.45, 0, 0.30), scale=RC)
    CV = build_container('V', root_v, mats, True, 0.0, False)
    # HUD: dos contenedores + lente del EEG
    hud = empty('HUD_Raiz', (0, 0.9, 0.30), scale=HUD_RC)
    hl = empty('HUD_IzqRaiz'); hl.parent = hud; hl.rotation_euler = (0, 0, 0); hl.location = (-HUD_DX, 0, 0)
    hr = empty('HUD_DerRaiz'); hr.parent = hud; hr.rotation_euler = (0, 0, 0); hr.location = (HUD_DX, 0, 0)
    HL = build_container('L', hl, mats, False, 1.0, True)        # izquierda: data de la etapa (sin cargas)
    HR = build_container('R', hr, mats, True, 1.0, True)         # derecha: la proto ameba con sus cargas
    HL['Ameba'].data.materials[0] = principled('M_CT_DatoEtapa', '#F1E7DA', 0.35, spec=0.45, sss=0.6, emis='#FFE3C4', emis_str=0.3)
    # lente: entre los contenedores, bordes arriba/abajo tangentes; los extremos siguen el círculo (con junta de aire)
    NX, NY = 120, 40
    ys = np.linspace(-0.97, 0.97, NY)
    verts_f, verts_b = [], []
    for y in ys:
        xe = HUD_DX - math.sqrt(max(1.025 ** 2 - y * y, 0))
        for x in np.linspace(-xe, xe, NX):
            bx = math.sqrt(max(1 - (x / 2.5) ** 2, 0)); by = max(1 - (y / 0.97) ** 2, 0) ** 0.35
            verts_f.append((x, y, -0.035 + 0.085 * bx * by)); verts_b.append((x, y, -0.065 - 0.085 * bx * by))
    F = grid_faces(NY, NX, wrap_col=False)
    lens_f = make_obj('HUD_LenteFrente', verts_f, F, [glass_edge('M_HUD_Lente', COL['Lente'], 0.025, 0.5, 0.7)], hud)
    lens_b = make_obj('HUD_LenteAtras', verts_b, [tuple(reversed(f_)) for f_ in F], [lens_f.data.materials[0]], hud)
    # contorno: los dos filos (arriba y abajo) en el color del aro
    for nm_, ysg in (('Arriba', 1), ('Abajo', -1)):
        y0 = 0.985 * ysg; xe = HUD_DX - math.sqrt(max(1.0 - 0.985 ** 2, 0))
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.016, depth=2 * xe, location=(0, y0, -0.05), rotation=(0, math.radians(90), 0))
        cy = bpy.context.active_object; cy.name = f'HUD_Filo{nm_}'; cy.parent = hud; cy.data.materials.append(mats['Aro'])
        for p in cy.data.polygons:
            p.use_smooth = True
    # EEG de muestra (el real es el widget)
    xs = np.linspace(-1.55, 1.55, 400)
    yy = 0.32 * np.sin(xs * 7.0) * np.exp(-0.15 * xs ** 2) + 0.12 * np.sin(xs * 23 + 1.3) + 0.05 * np.sin(xs * 61)
    cu = bpy.data.curves.new('HUD_EEG', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012
    sp = cu.splines.new('POLY'); sp.points.add(len(xs) - 1)
    for i, (a, b) in enumerate(zip(xs, yy)):
        sp.points[i].co = (a, b, 0.06, 1)
    eeg = bpy.data.objects.new('HUD_EEG', cu); sc.collection.objects.link(eeg); eeg.parent = hud
    eem = bpy.data.materials.new('M_HUD_EEG'); eem.use_nodes = True
    eb = next(n for n in eem.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    eb.inputs['Base Color'].default_value = (*srgb(COL['EEG']), 1); eb.inputs['Emission Color'].default_value = (*srgb(COL['EEG']), 1)
    eb.inputs['Emission Strength'].default_value = 3.0
    cu.materials.append(eem)
    REPORT['tris'] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('CT_') or o.name.startswith('CT') and o.type == 'MESH' and o.parent == root}

    world('#34373E', '#8E96AA', 0.05)
    # luces en el estudio (el contenedor ~ 10 cm)
    tgt = Vector((0.0, 0.0, 0.30))
    lights = [area('KEY', tgt + Vector((-0.50, -0.08, 0.40)), 0.22, 30, (1.0, 0.97, 0.93), tgt),
              area('FILL', tgt + Vector((0.50, -0.55, -0.10)), 0.6, 2.2, (0.84, 0.88, 1.0), tgt),
              area('RIM', tgt + Vector((0.35, 0.55, 0.40)), 0.3, 16, (0.92, 0.94, 1.0), tgt)]
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0.0))
    fl = bpy.context.active_object; fl.name = 'Piso'; fl.data.materials.append(principled('M_Piso', '#2E3036', 0.9, spec=0.1))
    fl.hide_render = True
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam

    def cam_at(loc, target, lens):
        cam.location = Vector(loc); look_at(cam, target); cd.lens = lens

    def only(groups):
        allg = {'C': list(C.values()) + [root], 'V': list(CV.values()) + [root_v],
                'H': list(HL.values()) + list(HR.values()) + [o for o in bpy.data.objects if o.name.startswith('HUD_')]}
        for g, obs in allg.items():
            for o in obs:
                o.hide_render = g not in groups

    c0 = Vector((0, 0, 0.30)); cv = Vector((0.45, 0, 0.30)); ch = Vector((0, 0.9, 0.30))
    views = {
        '1': ('frente', 'C', lambda: cam_at(c0 + Vector((0.0, -0.27, 0.025)), c0, 50)),
        '2': ('tres_cuartos', 'C', lambda: cam_at(c0 + Vector((-0.19, -0.19, 0.075)), c0 + Vector((0, 0.004, -0.003)), 50)),
        '3': ('perfil', 'C', lambda: cam_at(c0 + Vector((-0.27, 0.0, 0.012)), c0 + Vector((0, 0.004, 0)), 50)),
        '4': ('perfil_transparente', 'C', lambda: cam_at(c0 + Vector((-0.27, 0.0, 0.012)), c0 + Vector((0, 0.004, 0)), 50)),
        '5': ('vacio_tres_cuartos', 'V', lambda: cam_at(cv + Vector((-0.17, -0.19, 0.11)), cv, 50)),
        '6': ('vacio_frente', 'V', lambda: cam_at(cv + Vector((0.0, -0.27, 0.02)), cv, 50)),
        '7': ('hud_frente', 'H', lambda: cam_at(ch + Vector((0.0, -0.44, 0.02)), ch, 50)),
        '8': ('hud_tres_cuartos', 'H', lambda: cam_at(ch + Vector((-0.30, -0.33, 0.12)), ch, 50)),
        '9': ('hud_desde_arriba', 'H', lambda: cam_at(ch + Vector((0.0, -0.001, 0.44)), ch, 50)),
    }
    for k_ in VIEWS:
        if k_ not in views:
            continue
        nm, grp, setup = views[k_]
        only({grp}); setup()
        saved = {}
        if k_ == '4':
            for key in ('Cupula', 'Aro'):
                ob = C[key]; saved[ob.name] = list(ob.data.materials)
                ob.data.materials[0] = ghost(saved[ob.name][0], saved[ob.name][0].name + '_fantasma', 0.28)
        sc.render.filepath = os.path.join(OUT, f'contenedor_{k_}_{nm}.png')
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
        for nmo, ms in saved.items():
            ob = bpy.data.objects[nmo]
            for i, m in enumerate(ms):
                ob.data.materials[i] = m
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'Contenedor.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('CT_REPORT ' + json.dumps(REPORT))
