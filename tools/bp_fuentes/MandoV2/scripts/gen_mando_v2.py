# gen_mando_v2.py — PROPUESTA 2026-11-22: el mando de la obra en la línea "piedra en capas" (sensor v4 / paleta terrazas).
# Pedido de Beltrán: el mando actual (forma del Touch Plus) está bien de forma, pero no está hecho de piezas que se armen
# animadas, tiene una parte NEGRA y le faltan líneas que definan la geometría sin luz direccional. Incluir el botón
# (gatillo) y la punta desde donde sale el dibujo (la pelotita que flota adelante).
#
# Forma: la superficie calculada sobre el Touch Plus (QuestController/qc_cage_*_R_fit.obj + Catmull-Clark), intacta.
# Encima, el lenguaje de la familia:
#   - la TAPA (azul grisáceo, donde va el pulgar) separada del cuerpo por una hendidura con la CINTA DE LUZ en el fondo;
#   - el mango en dos cáscaras (adelante / atrás) con una junta fina a lo largo del costado;
#   - un PIE azul pálido con junta inclinada (estrato);
#   - la tapa LISA: en este mando solo se usa el gatillo (sin botón de Meta ni joystick);
#   - el GATILLO azul grisáceo (lo que tocan los dedos);
#   - la PUNTA: una perla lechosa que flota adelante, con un anillo fino; toma el color del pincel.
# Todas las juntas son planos: se cortan exactos (bisect) a varias distancias, así la hendidura no sale dentada.
#
# Uso: blender --background --factory-startup --python gen_mando_v2.py -- <out_dir> <muestras> <vistas 1,2,..>
#   env MV_LEVEL (3), MV_RES (1600x1200)
import bpy, bmesh, os, sys, json, math, time, traceback
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mv_fields as mf

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5', '6', '7', '8']
LEVEL = int(os.environ.get('MV_LEVEL', '3'))
RES = tuple(int(x) for x in os.environ.get('MV_RES', '1600x1200').split('x'))
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'QuestController')
MM = 0.001
REPORT = {}

COL = {'Body': '#EEEBE6', 'Grip': '#9DAACB', 'Band': '#B3C2E6', 'Gap': '#2E3446', 'Light': '#A9C1FF', 'Lens': '#DCE4F4'}
MATS = ['Body', 'Grip', 'Band', 'Gap', 'Light', 'Lens']
MI = {k: i for i, k in enumerate(MATS)}

# ---- perillas (mm)
CAP_W, CAP_D, CAP_LIGHT = 1.0, 1.4, 0.45     # hendidura de la tapa: media anchura, fondo, fracción con luz
SEAM_W, SEAM_D = 0.35, 0.45                  # juntas finas (costado y pie)
END_FROM_TIP, END_TILT = 15.0, 18.0          # pie: distancia desde la punta del mango y giro del plano (estrato)
FB_ROT, FB_OFF = 0.0, 0.0                    # junta del costado: plano que contiene el eje del mango (al medio del costado)
COL_TILT, COL_GAP = 18.0, float(os.environ.get('MV_COLGAP', '9'))                # 🔴 Beltrán: la división NO pasa por el gatillo. Ningún plano largo esquiva el
                                             # hueco del gatillo (al medio del costado lo cruza). Arreglo: un ANILLO (cuello)
                                             # inclinado como el pie, justo debajo del hueco (todo el hueco arriba, COL_GAP mm
                                             # de aire); la junta del costado corre solo del cuello al pie.
SHELL = 1.2                                  # espesor de las cáscaras (se ve en el despiece)
PEARL_R, PEARL_AHEAD = 5.5, 28.0
FRONT_COLOR = os.environ.get('MV_FRONT', 'Body')
TERRACOTA = '#C9876A'
PALETTE = os.environ.get('MV_PALETTE', 'blanco')   # 🟢 Beltrán eligió la B (11-22): solo blancos + divisiones oscuras
if PALETTE == 'blanco':                      # solo tonos blancos y divisiones más oscuras, sin luz en la tapa
    COL.update({'Grip': '#F4F2EE', 'Band': '#E2DFD9', 'Gap': '#4A4744'})
    CAP_LIGHT = 0.0
PRESS_FRAMES = int(os.environ.get('MV_PRESS', '0'))   # > 0: además, cuadros del gatillo apretándose (30 fps)


def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def import_dense(name, level):
    bpy.ops.wm.obj_import(filepath=os.path.join(SRC, name + '.obj'), forward_axis='Y', up_axis='Z')
    ob = bpy.context.selected_objects[0]
    m = ob.modifiers.new('sub', 'SUBSURF'); m.levels = level
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    return me


def build_body():
    me = import_dense('qc_cage_body_R_fit', LEVEL)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    P0 = np.array([v.co[:] for v in bm.verts])
    N0 = np.array([v.normal[:] for v in bm.verts])           # normales de la superficie lisa, ANTES de cortar
    F = mf.frames(P0)
    n_cap, c_cap = F['cap']
    a, cH, tmax = F['axis']
    side = mf.nrm(np.cross(a, n_cap))
    fwd = F['fwd']
    n_fb = mf.nrm(fwd - np.dot(fwd, a) * a)
    n_fb = mf.rot(n_fb, a, FB_ROT)
    n_end = mf.nrm(mf.rot(a, side, END_TILT))
    c_end = cH + a * (tmax - END_FROM_TIP * MM)
    # cuello: el hueco del gatillo (cuerpo a < 7 mm del gatillo, suelto y apretado 16°) queda entero ARRIBA del plano
    T = np.array([list(map(float, l.split()[1:4])) for l in open(os.path.join(SRC, 'qc_trigger_R_final.obj')) if l.startswith('v ')])
    hj = json.load(open(os.path.join(SRC, 'qc_trigger_hinge.json')))
    piv = np.array(hj['pivot_mm']) * MM; hax = mf.nrm(hj['axis'])
    TA = np.vstack([T, np.array([mf.rot(q, hax, 16) for q in (T - piv)]) + piv])
    from mathutils.kdtree import KDTree as _KD
    kdt = _KD(len(TA))
    for i_, q in enumerate(TA):
        kdt.insert(q, i_)
    kdt.balance()
    pocket = np.array([q for q in P0 if kdt.find(q)[2] < 0.007])
    n_col = mf.nrm(mf.rot(a, side, COL_TILT))
    off_col = ((pocket - cH) @ n_col).max() + COL_GAP * MM
    c_col = cH + n_col * off_col
    REPORT['cuello'] = dict(pocket_verts=len(pocket), off_mm=round(off_col * 1000, 1))
    PL = {'cap': (n_cap, c_cap, CAP_W), 'fb': (n_fb, cH + n_fb * FB_OFF * MM, SEAM_W), 'end': (n_end, c_end, SEAM_W),
          'col': (n_col, c_col, SEAM_W)}
    REPORT['planes'] = {k: dict(n=np.round(v[0], 3).tolist(), c_mm=np.round(v[1] * 1000, 1).tolist()) for k, v in PL.items()}
    # cortes exactos: el centro, los bordes y filas intermedias de cada hendidura
    for k, (n, c, w) in PL.items():
        if k == 'cap':
            fr = sorted(set((-1, -0.8, -0.6, -CAP_LIGHT, -0.22, 0, 0.22, CAP_LIGHT, 0.6, 0.8, 1)))
        else:
            fr = (-1, -0.5, 0, 0.5, 1)              # (cuello, costado y pie)
        for f in fr:
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            # dist 2 µm: si el plano pasa casi por un vértice, lo usa (sin triángulos astilla)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=2e-6, plane_co=Vector(c + n * f * w * MM), plane_no=Vector(n))
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    bm.verts.index_update(); bm.faces.index_update()
    P = np.array([v.co[:] for v in bm.verts])
    # 🔴 las normales de los vértices nuevos de los cortes (astillas) son erráticas: interpolar las de la superficie lisa
    from mathutils.kdtree import KDTree
    kd = KDTree(len(P0))
    for i, q in enumerate(P0):
        kd.insert(q, i)
    kd.balance()
    N = np.zeros_like(P)
    for i, q in enumerate(P):
        acc = Vector((0, 0, 0))
        for (co, j, dist) in kd.find_n(q, 3):
            acc += Vector(N0[j]) / (dist + 1e-6)
        N[i] = acc.normalized()[:]
    D = {k: (P - c) @ n / MM for k, (n, c, w) in PL.items()}           # mm con signo
    # profundidad de cada hendidura (perfil en U con labios redondeados), con su máscara
    def prof(d, w):
        return 1.0 - ss(0.45, 1.0, np.abs(d) / w)
    dep = CAP_D * prof(D['cap'], CAP_W)
    m_fb = (D['col'] > 0) & (D['end'] < 0)
    dep = np.maximum(dep, SEAM_D * prof(D['fb'], SEAM_W) * m_fb)
    m_end = D['cap'] < -10
    dep = np.maximum(dep, SEAM_D * prof(D['end'], SEAM_W) * m_end)
    dep = np.maximum(dep, SEAM_D * prof(D['col'], SEAM_W) * (D['cap'] < -CAP_W))
    Pn = P - N * (dep[:, None] * MM)
    lx, ly, lz = (bm.verts.layers.float.new(k) for k in ('nx', 'ny', 'nz'))
    for v, p, nn in zip(bm.verts, Pn, N):
        v.co = p
        v[lx], v[ly], v[lz] = nn
    # pieza y material por cara (centro de la cara en los campos SIN desplazar: exacto tras los cortes)
    pl = bm.faces.layers.int.new('piece')
    tri = np.array([[v.index for v in f.verts] for f in bm.faces])
    C = P[tri].mean(1)
    Dc = {k: (C - c) @ n / MM for k, (n, c, w) in PL.items()}
    piece = np.where(Dc['cap'] > 0, 0, np.where(Dc['end'] > 0, 3, np.where(Dc['col'] < 0, 4,
                     np.where(Dc['fb'] > 0, 1, 2))))   # 0 tapa 1 adelante 2 atrás 3 pie 4 cuello
    reg_mat = np.array([MI['Grip'], MI[FRONT_COLOR], MI['Body'], MI['Band'], MI['Body']])
    mat = reg_mat[piece]
    g_cap = np.abs(Dc['cap']) < CAP_W
    mat = np.where(g_cap, np.where(np.abs(Dc['cap']) < CAP_W * CAP_LIGHT, MI['Light'], MI['Gap']), mat)
    g_fb = (np.abs(Dc['fb']) < SEAM_W) & (Dc['col'] > 0) & (Dc['end'] < 0)
    g_end = (np.abs(Dc['end']) < SEAM_W) & (Dc['cap'] < -10)
    g_col = (np.abs(Dc['col']) < SEAM_W) & (Dc['cap'] < -CAP_W)
    mat = np.where(g_fb | g_end | g_col, MI['Gap'], mat)
    for f, pc, mi in zip(bm.faces, piece, mat):
        f[pl] = int(pc); f.material_index = int(mi); f.smooth = True
    REPORT['body_tris'] = len(bm.faces)
    REPORT['piece_faces'] = np.bincount(piece, minlength=5).tolist()
    # frente de la tapa (de donde sale la punta) y punto del pulgar
    rim = np.abs(D['cap']) < 0.3
    nose = P[rim][np.argmax(P[rim] @ fwd)]
    F.update(dict(PL=PL, n_fb=n_fb, n_end=n_end, n_col=n_col, side=side, nose=nose, a=a, cH=cH))
    return bm, F


def split_pieces(bm, names):
    """Una malla por pieza: cáscara con espesor hacia adentro (adentro y canto en Gap). El espesor se hace a mano con las
    normales de la superficie lisa: el Solidify usa las de la malla cortada y las astillas lo hacen explotar."""
    pl = bm.faces.layers.int['piece']
    obs = []
    for i, nm in enumerate(names):
        b2 = bm.copy()
        pl2 = b2.faces.layers.int['piece']
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f[pl2] != i], context='FACES')
        lx, ly, lz = (b2.verts.layers.float[k] for k in ('nx', 'ny', 'nz'))
        shl = b2.faces.layers.int.new('shell')
        orig_v = list(b2.verts); orig_f = list(b2.faces)
        border = [e for e in b2.edges if len(e.link_faces) == 1]
        ret = bmesh.ops.duplicate(b2, geom=orig_f)
        vmap = ret['vert_map']
        for v in orig_v:
            if v in vmap:
                nv = vmap[v]
                nv.co = v.co - Vector((v[lx], v[ly], v[lz])) * SHELL * MM
        newf = [f for f in ret['geom'] if isinstance(f, bmesh.types.BMFace)]
        bmesh.ops.reverse_faces(b2, faces=newf)
        for f in newf:
            f.material_index = MI['Gap']; f[shl] = 1
        for e in border:
            v1, v2 = e.verts
            try:
                f = b2.faces.new((v2, v1, vmap[v1], vmap[v2]))
                f.material_index = MI['Gap']; f.smooth = False; f[shl] = 1
            except (ValueError, KeyError):
                pass
        me = bpy.data.meshes.new(nm); b2.to_mesh(me); b2.free()
        ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
    return obs


def add_shell(ob):
    m = ob.modifiers.new('cascara', 'SOLIDIFY')
    m.thickness = SHELL * MM; m.offset = -1.0; m.use_rim = True
    m.material_offset = len(MATS); m.material_offset_rim = len(MATS)
    m.use_even_offset = False


def revolve(name, prof_rz, nth=96):
    """Perfil (r, z) en mm, de r=0 hacia afuera; malla de revolución alrededor de +Z local."""
    verts, faces = [], []
    pr = [(r * MM, z * MM) for r, z in prof_rz]
    rings = []
    for (r, z) in pr:
        if r < 1e-9:
            rings.append([len(verts)]); verts.append((0, 0, z))
        else:
            ring = []
            for j in range(nth):
                th = 2 * math.pi * j / nth
                ring.append(len(verts)); verts.append((r * math.cos(th), r * math.sin(th), z))
            rings.append(ring)
    for A, B in zip(rings[:-1], rings[1:]):
        if len(A) == 1 and len(B) > 1:
            for j in range(nth):
                faces.append((A[0], B[j], B[(j + 1) % nth]))
        elif len(A) > 1 and len(B) == 1:
            for j in range(nth):
                faces.append((A[j], B[0], A[(j + 1) % nth]))
        else:
            for j in range(nth):
                faces.append((A[j], B[j], B[(j + 1) % nth], A[(j + 1) % nth]))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def fillet_arc(cx, cz, r, a0, a1, n=10):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def torus(name, R, r, nu=160, nv=24):
    verts, faces = [], []
    for i in range(nu):
        u = 2 * math.pi * i / nu
        for j in range(nv):
            v = 2 * math.pi * j / nv
            verts.append(((R + r * math.cos(v)) * math.cos(u) * MM, (R + r * math.cos(v)) * math.sin(u) * MM, r * math.sin(v) * MM))
    for i in range(nu):
        for j in range(nv):
            a = i * nv + j; b = ((i + 1) % nu) * nv + j; c = ((i + 1) % nu) * nv + (j + 1) % nv; d = i * nv + (j + 1) % nv
            faces.append((a, b, c, d))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def frame_to(ob, origin, z_axis, x_hint=(1, 0, 0)):
    z = Vector(z_axis).normalized()
    x = Vector(x_hint); x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = Vector(origin)
    ob.matrix_world = M


# ------------------------------------------------------------------ materiales y escena (igual que el sensor v4)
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


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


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


try:
    t_start = time.time()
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
        'Body': principled('M_MV2_Body', srgb(COL['Body']), 0.62, spec=0.3, sss=0.12, bump=0.25),
        'Grip': principled('M_MV2_Grip', srgb(COL['Grip']), 0.78, spec=0.2, sheen=0.35, bump=0.15),
        'Band': principled('M_MV2_Band', srgb(COL['Band']), 0.8, spec=0.2, sheen=0.35, bump=0.12),
        'Gap': principled('M_MV2_Gap', srgb(COL['Gap']), 0.9, spec=0.1),
        'Light': principled('M_MV2_Light', srgb(COL['Light']), 0.5, spec=0.2, emis=srgb(COL['Light']), emis_str=5.0),
        'Lens': principled('M_MV2_Lens', srgb(COL['Lens']), 0.45, spec=0.3, sss=0.4),
    }
    pearl_m = principled('M_MV2_Pearl', srgb('#E8EEFA'), 0.35, spec=0.4, sss=0.6, emis=srgb(COL['Light']), emis_str=1.6)

    def slots(ob):
        for k in MATS:
            ob.data.materials.append(mats[k])
        for k in MATS:
            ob.data.materials.append(mats['Gap'])

    t0 = time.time()
    bm, F = build_body()
    REPORT['t_body'] = round(time.time() - t0, 1)
    pieces = split_pieces(bm, ['MV2_Tapa', 'MV2_CascaraAdelante', 'MV2_CascaraAtras', 'MV2_Pie', 'MV2_Cuello'])
    bm.free()
    for ob in pieces:
        slots(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in pieces:
        em = ob.evaluated_get(dg).to_mesh()
        co = np.array([v.co[:] for v in em.vertices])
        REPORT.setdefault('bbox_mm', {})[ob.name] = [np.round(co.min(0) * 1000, 1).tolist(), np.round(co.max(0) * 1000, 1).tolist()]
        ob.evaluated_get(dg).to_mesh_clear()
    # gatillo
    tme = import_dense('qc_cage_trigger_R_fit', LEVEL)
    trig = bpy.data.objects.new('MV2_Gatillo', tme); sc.collection.objects.link(trig)
    for p in tme.polygons:
        p.use_smooth = True; p.material_index = MI['Grip']
    slots(trig)
    hinge = json.load(open(os.path.join(SRC, 'qc_trigger_hinge.json')))
    piv = Vector(hinge['pivot_mm']) * MM; hax = Vector(hinge['axis']).normalized()

    def set_trigger(deg):
        R4 = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(deg), 4, hax) @ Matrix.Translation(-piv)
        trig.matrix_world = R4

    # Beltrán (11-22): SIN lente/botón en la tapa — en este mando solo se usa el gatillo. La tapa queda lisa.
    n_cap = Vector(F['PL']['cap'][0])
    # punta: una perla-lente lechosa, achatada en el eje del rayo, con una línea de luz en el ecuador (misma familia que
    # la tapa). La luz y el brillo toman el color del pincel.
    fwd = Vector(F['fwd'])
    nose = Vector(F['nose'])
    pc = nose + fwd * PEARL_AHEAD * MM
    pa, pcz = PEARL_R * 0.95, PEARL_R * 0.78
    prof_b = []
    for i in range(61):
        th = math.radians(90 - 180 * i / 60)
        r, z = pa * math.cos(th), pcz * math.sin(th)
        r -= 0.55 * (1 - float(ss(0.42, 0.85, abs(z))))
        prof_b.append((max(r, 0.0), z))
    prof_b[0] = (0.0, pcz); prof_b[-1] = (0.0, -pcz)
    pearl = revolve('MV2_Perla', prof_b, nth=96)
    pring_m = principled('M_MV2_PerlaLuz', srgb(COL['Light']), 0.5, emis=srgb(COL['Light']), emis_str=4.0)
    pearl.data.materials.append(pearl_m); pearl.data.materials.append(pring_m)
    for poly in pearl.data.polygons:
        if abs(poly.center.z) < 0.55 * MM:
            poly.material_index = 1
    frame_to(pearl, pc, fwd, x_hint=F['side'])
    # emisor: una gota de luz engarzada en la hendidura, en la nariz, alineada con la perla
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.9 * MM,
                                         location=nose - n_cap * (CAP_D * 0.55 * MM) - fwd * 0.4 * MM)
    emit = bpy.context.active_object; emit.name = 'MV2_Emisor'
    emit.scale = (1.0, 1.0, 0.75)
    for poly in emit.data.polygons:
        poly.use_smooth = True
    emit.data.materials.append(pring_m)
    REPORT['nose_mm'] = [round(x * 1000, 1) for x in nose]; REPORT['pearl_mm'] = [round(x * 1000, 1) for x in pc]

    world('#3F4451', '#9AA3BD', 0.16)
    ctr = Vector((0.004, 0.006, -0.024))
    lights = [area('KEY', ctr + Vector((-0.45, 0.35, 0.65)), 0.6, 18, (1.0, 0.975, 0.95), ctr),
              area('FILL', ctr + Vector((0.6, -0.35, 0.15)), 0.8, 4, (0.8, 0.86, 1.0), ctr),
              area('RIM', ctr + Vector((0.25, -0.65, 0.35)), 0.5, 14, (0.9, 0.93, 1.0), ctr)]
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.lens = 85
    REPORT['t_setup'] = round(time.time() - t_start, 1)

    def place_cam(dv, dist=0.5, target=None):
        dv = Vector(dv).normalized()
        tg = target if target is not None else ctr
        cam.location = tg + dv * dist
        cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()

    tapa, front, back, pie, cuello = pieces
    homes = {o.name: o.matrix_world.copy() for o in pieces + [pearl, emit]}

    def explode(on):
        n_fb = Vector(F['n_fb']); a = Vector(F['a'])
        offs = {'MV2_Tapa': n_cap * 0.032, 'MV2_CascaraAdelante': n_fb * 0.016 + a * 0.014,
                'MV2_CascaraAtras': -n_fb * 0.016 + a * 0.014, 'MV2_Pie': a * 0.040, 'MV2_Cuello': -a * 0.004 + n_cap * 0.010,
                'MV2_Perla': fwd * 0.012, 'MV2_Emisor': fwd * 0.006}
        for nm, M in homes.items():
            ob = bpy.data.objects[nm]
            ob.matrix_world = (Matrix.Translation(offs.get(nm, Vector()) if on else Vector()) @ M)
        if on:
            set_trigger(0)
            trig.matrix_world = Matrix.Translation(fwd * 0.020 - n_cap * 0.014) @ trig.matrix_world
        else:
            set_trigger(0)

    def set_light(hexc, strength_band=5.0, pearl_str=1.6):
        c = srgb(hexc)
        for m, s in ((mats['Light'], strength_band), (pring_m, 4.0)):
            bsdf(m).inputs['Emission Color'].default_value = (*c, 1); bsdf(m).inputs['Base Color'].default_value = (*c, 1)
            bsdf(m).inputs['Emission Strength'].default_value = s
        bsdf(pearl_m).inputs['Emission Color'].default_value = (*c, 1)
        bsdf(pearl_m).inputs['Emission Strength'].default_value = pearl_str
        wb = srgb('#F2F4FA')
        bsdf(pearl_m).inputs['Base Color'].default_value = (*[0.45 * w + 0.55 * x for w, x in zip(wb, c)], 1)
        bsdf(pring_m).inputs['Emission Strength'].default_value = 7.0

    views = {
        '1': ('vista_del_usuario', (-0.38, 0.72, 0.78), 0.6, (0.002, 0.0, -0.03)),
        '2': ('tres_cuartos', (-0.62, -0.55, 0.55), 0.46),
        '3': ('perfil', (1.0, 0.06, 0.12), 0.46),
        '4': ('frente', (0.12, -1.0, -0.22), 0.42),
        '5': ('sin_luz', (-0.38, 0.72, 0.78), 0.6, (0.002, 0.0, -0.03)),
        '6': ('despiece', (-0.75, -0.45, 0.5), 0.56, (0.002, 0.0, -0.022)),
        '7': ('dibujando', (-0.62, -0.55, 0.55), 0.46),
        '8': ('atras', (0.2, 1.0, -0.3), 0.46),
        '9': ('detalle_punta', (-0.62, -0.55, 0.45), 0.2, (0.006, -0.042, 0.004)),
        '10': ('detalle_gatillo', (0.15, -1.0, -0.3), 0.2, (0.010, -0.012, -0.030)),
        '11': ('abajo_cerca', (0.057, 0.069, -0.2), 0.2246, (0.008, -0.004, -0.03)),
    }
    set_trigger(0)
    for k in VIEWS:
        if k not in views:
            continue
        nm, dv, dist, *tg = views[k]
        explode(k == '6')
        set_trigger(14.0 if k == '7' else 0.0)
        if k == '6':
            set_trigger(0); explode(True)
        set_light(TERRACOTA if k == '7' else COL['Light'], pearl_str=1.4 if k == '7' else 1.1)
        place_cam(dv, dist, Vector(tg[0]) if tg else None)
        pre = 'mando_v2_' + ('familia_' if PALETTE == 'familia' else '')
        p = os.path.join(OUT, f'{pre}{k}_{nm}.png'); sc.render.filepath = p
        unlit = k == '5'
        if unlit:
            for L in lights:
                L.hide_render = True
            world('#3F4451', '#000000', 0.0)
            saved = {}
            for kk, m in list(mats.items()) + [('Pearl', pearl_m)]:
                b = bsdf(m)
                saved[kk] = (tuple(b.inputs['Emission Color'].default_value), b.inputs['Emission Strength'].default_value)
                base = COL.get(kk, '#E8EEFA')
                b.inputs['Emission Color'].default_value = (*srgb(base), 1)
                b.inputs['Emission Strength'].default_value = 1.0 if kk not in ('Light',) else 2.0
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
        if unlit:
            for L in lights:
                L.hide_render = False
            world('#3F4451', '#9AA3BD', 0.16)
            for kk, m in list(mats.items()) + [('Pearl', pearl_m)]:
                b = bsdf(m)
                b.inputs['Emission Color'].default_value = saved[kk][0]
                b.inputs['Emission Strength'].default_value = saved[kk][1]
    explode(False); set_trigger(0); set_light(COL['Light'])
    if os.environ.get('MV_ASSEMBLY'):
        # vista previa del armado (1,5 s) → pausa → desarmado (1,2 s), a 30 fps, con las curvas de mv_anim
        import mv_anim as MA
        cents = {}
        for ob in pieces:
            co = np.array([v.co[:] for v in ob.data.vertices]); cents[ob.name] = Vector(co.mean(0))
        SP = MA.specs(F, cents, piv, hax, nose, pc)
        allobs = {o.name: o for o in pieces + [trig, pearl, emit]}
        rest = {o.name: o.matrix_world.copy() for o in allobs.values()}
        set_light(COL['Light'], pearl_str=1.1)
        place_cam((-0.62, -0.55, 0.55), 0.5)
        fps = 30
        od = os.path.join(OUT, 'armado'); os.makedirs(od, exist_ok=True)

        def apply(t):
            for sp in SP:
                ob = allobs[sp['name']]
                ob.matrix_world = MA.delta(sp, t) @ rest[sp['name']]
            L = MA.luz(t)
            bsdf(pring_m).inputs['Emission Strength'].default_value = 7.0 * L
            bsdf(pearl_m).inputs['Emission Strength'].default_value = 1.1 * L

        seq = [k / fps for k in range(int(MA.D_ARMADO * fps) + 1)]
        seq += [MA.D_ARMADO] * int(0.8 * fps)
        seq += [MA.t_desarmado(k / fps) for k in range(1, int(MA.D_DESARMADO * fps) + 1)]
        seq += [0.0] * int(0.3 * fps)
        cache = {}
        for fi, t in enumerate(seq):
            key = round(t, 5)
            dst = os.path.join(od, f'a_{fi:03d}.png')
            if key in cache:
                import shutil; shutil.copyfile(cache[key], dst); continue
            apply(t)
            sc.render.filepath = dst
            bpy.ops.render.render(write_still=True)
            cache[key] = dst
        for nm, M in rest.items():
            allobs[nm].matrix_world = M
        set_light(COL['Light'])
        REPORT['assembly_frames'] = len(seq)
    if PRESS_FRAMES:
        # el gatillo al apretarlo (lo mismo que hará el hueso del gatillo en Unreal): entra 14° sobre su bisagra en 0,2 s,
        # se sostiene y vuelve en 0,25 s. La perla responde: crece un poco y su luz sube (el pincel "carga").
        fps = 30
        os.makedirs(os.path.join(OUT, 'gatillo'), exist_ok=True)
        place_cam((0.9, -0.32, -0.12), 0.3, Vector((0.010, -0.036, -0.004)))
        set_light(TERRACOTA, pearl_str=1.4)
        PM = homes['MV2_Perla']
        for fi in range(PRESS_FRAMES):
            t = fi / fps
            if t < 0.3:
                pv = 0.0
            elif t < 0.5:
                q = (t - 0.3) / 0.2; pv = 1 - (1 - q) ** 3
            elif t < 1.3:
                pv = 1.0
            elif t < 1.55:
                pv = 1 - float(ss(0, 1, (t - 1.3) / 0.25))
            else:
                pv = 0.0
            set_trigger(14.0 * pv)
            sc_ = 1.0 + 0.14 * pv
            pearl.matrix_world = PM @ Matrix.Diagonal((sc_, sc_, sc_, 1.0))
            bsdf(pearl_m).inputs['Emission Strength'].default_value = 1.4 + 2.0 * pv
            bsdf(pring_m).inputs['Emission Strength'].default_value = 7.0 + 10.0 * pv
            sc.render.filepath = os.path.join(OUT, 'gatillo', f'g_{fi:03d}.png')
            bpy.ops.render.render(write_still=True)
        pearl.matrix_world = PM; set_trigger(0); set_light(COL['Light'])
        REPORT['press_frames'] = PRESS_FRAMES
    REPORT['tris'] = {o.name: len(o.data.polygons) for o in pieces + [trig, pearl, emit]}
    if os.environ.get('MV_EXPORT'):
        # LISTO PARA IMPORTAR en Unreal (Quest 3): export_mando2.py → ParaImportar/MandoV2/
        import export_mando2
        export_mando2.run(globals())
        REPORT['ok'] = True
        raise SystemExit
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'MandoV2.blend' if PALETTE == 'blanco' else 'MandoV2_familia.blend'))
    REPORT['ok'] = True
except SystemExit:
    pass
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('MV2_REPORT ' + json.dumps(REPORT))
