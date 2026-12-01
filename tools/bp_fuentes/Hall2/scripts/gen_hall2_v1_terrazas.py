# gen_hall2.py — PROPUESTA 2026-11-22: el Hall rehecho, minimal y surreal (pedido de Beltrán + carpeta Desktop/Ref).
#
# AFUERA (todo negro, invisible): solo una FACHADA en píldora (el boceto de Beltrán: un "switch"), de grafito con un labio
# claro y una línea de luz finísima. A la izquierda la PUERTA circular de vidrio esmerilado que deja ver el interior
# iluminado; a la derecha el título SOUL CHARGER CENTER. La puerta corre ENTERA hacia la derecha y se esconde detrás del
# título (como la perilla del switch). Una sola entrada.
# ADENTRO: espacio concéntrico blanco (cilindro de 14 m que se curva sin aristas en una bóveda) con óculo y haz de luz;
# tres terrazas en la bóveda esconden luz en sus labios (anillos de luz); al centro un DISCO que flota sin apoyo sobre un
# estanque de luz tenue: ahí habla Alma. Surcos concéntricos finos en el piso; cinco segmentos alrededor del estanque (las
# cinco etapas, como las baldosas de hoy).
#
# Uso: blender --background --factory-startup --python gen_hall2.py -- <dir> <muestras> <vistas>   env HL_RES (1600x1000)
import bpy, bmesh, os, sys, json, math, time, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5', '6', '7', '8']
RES = tuple(int(x) for x in os.environ.get('HL_RES', '1600x1000').split('x'))
REPORT = {}
FONT_DIR = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts')

# ---- medidas (m). Piso interior en z = 0; el centro del hall en el origen; la entrada mira a −Y.
R_IN, T = 7.0, 0.30                 # radio interior y espesor
WALL_TOP, WALL_LEAN = 3.8, 0.12     # el muro sube hasta 3,8 m y se inclina 12 cm hacia adentro
APEX, OCULUS_R = 7.4, 1.30          # cima interior de la bóveda y radio del óculo
TERR = (4.6, 3.4, 2.3)              # radios de las terrazas de la bóveda (cada una sube TERR_H y esconde luz)
TERR_H = 0.20
POOL_R, POOL_D = 2.6, 0.22          # estanque central (radio, hondo)
DISC_R, DISC_T, DISC_Z = 1.55, 0.14, 0.42   # disco flotante
FLOOR_RINGS = (3.7, 4.9, 6.0)
STAGE_R = (2.6, 3.7)                # anillo de los cinco segmentos
DOOR_R, DOOR_ZC = 1.60, 1.95        # vano de la puerta (Ø 3,2) y su centro
FAC_Y, FAC_T = -8.2, 0.60           # cara de atrás de la fachada y su espesor (frente en FAC_Y − FAC_T)
PILL_R, PILL_X1 = 1.90, 3.70        # píldora: radio de los extremos; centro del extremo derecho (el izquierdo en x 0)
LEAF_T, LEAF_OPEN = 0.04, 3.70      # hoja de vidrio y su recorrido hasta esconderse
NCOL = 256

COL = {'Interior': '#F5F3EF', 'Piso': '#ECE9E3', 'Surco': '#4A4744', 'Negro': '#000000', 'Grafito': '#3A3B3F',
       'Labio': '#D9D5CD', 'LuzCalida': '#FFF7EE', 'LuzAlma': '#A9C1FF', 'Cielo': '#F3F6FF'}


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob


def mat_diffuse(name, hexc, rough=0.75, sss=0.0, emis=None, emis_str=0.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*srgb(hexc), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.25
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = 0.01
    if emis:
        b.inputs['Emission Color'].default_value = (*srgb(emis), 1); b.inputs['Emission Strength'].default_value = emis_str
    return m


def mat_emit(name, hexc, strength):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(hexc), 1); em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


def mat_black(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0, 0, 0, 1); em.inputs['Strength'].default_value = 0.0
    nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


def mat_frosted(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*srgb('#F4F1EC'), 1)
    b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['IOR'].default_value = 1.45
    b.inputs['Emission Color'].default_value = (*srgb(COL['LuzCalida']), 1); b.inputs['Emission Strength'].default_value = 0.6
    return m


# ------------------------------------------------------------------ geometría
def fillet(p0, p1, p2, r, n=8):
    """Puntos del redondeo de radio r en la esquina p1 (entre p0 y p2), en (r, z)."""
    p0, p1, p2 = np.array(p0, float), np.array(p1, float), np.array(p2, float)
    a = p0 - p1; b = p2 - p1
    la, lb = np.linalg.norm(a), np.linalg.norm(b)
    a /= la; b /= lb
    ang = math.acos(max(-1, min(1, float(a @ b))))
    d = r / math.tan(ang / 2)
    t0 = p1 + a * d; t1 = p1 + b * d
    bis = (a + b); bis /= np.linalg.norm(bis)
    c = p1 + bis * (r / math.sin(ang / 2))
    a0 = math.atan2(*(t0 - c)[::-1]); a1 = math.atan2(*(t1 - c)[::-1])
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    return [tuple(c + r * np.array([math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)])) for k in range(n + 1)]


def shell_profile():
    """Perfil (r, z, material) del interior → óculo → exterior, cerrado por abajo. mat: 0 interior 1 piso 2 luz 3 negro 4 estanque."""
    P = []
    # estanque (fondo levemente luminoso) y su borde redondeado
    for r in np.linspace(0, POOL_R - 0.25, 10):
        P.append((r, -POOL_D, 4))
    for q in fillet((POOL_R - 0.6, -POOL_D), (POOL_R, -POOL_D), (POOL_R, 0.3), 0.18, 6)[1:]:
        P.append((*q, 1))
    for q in fillet((POOL_R, -POOL_D), (POOL_R, 0.0), (POOL_R + 0.6, 0.0), 0.08, 4)[1:]:
        P.append((*q, 1))
    for r in np.linspace(POOL_R + 0.1, R_IN - 1.2, 14)[1:]:
        P.append((r, 0.0, 1))
    # cove piso → muro (cuarto de elipse) y muro levemente inclinado
    for k in range(1, 13):
        a = math.radians(-90 + 90 * k / 12)
        P.append((R_IN - 1.2 + 1.2 * math.cos(a), 1.2 + 1.2 * math.sin(a), 0))
    for z in np.linspace(1.2, WALL_TOP, 10)[1:]:
        P.append((R_IN - WALL_LEAN * (z - 1.2) / (WALL_TOP - 1.2), z, 0))
    # CORNISA: un estante fino hacia adentro; arriba, escondida tras su labio, la luz que baña la bóveda (Turrell)
    rw = R_IN - WALL_LEAN
    for (dr, dz) in ((-0.03, -0.012), (-0.10, -0.02), (-0.26, -0.02), (-0.30, 0.02), (-0.30, 0.20), (-0.27, 0.23),
                     (-0.22, 0.20), (-0.20, 0.10), (-0.05, 0.10), (-0.01, 0.14), (0.0, 0.30)):
        P.append((rw + dr, WALL_TOP + dz, 0))
    # bóveda: elipse desde el muro a la cima, con terrazas (escalones que suben TERR_H y esconden luz)
    r0 = rw
    def zd(r):
        u = min(1.0, r / r0)
        return WALL_TOP + 0.30 + (APEX - WALL_TOP - 0.30 - TERR_H * len(TERR)) * math.sqrt(max(0.0, 1 - u ** 2.2))
    rs = list(np.linspace(r0, OCULUS_R, 60))[1:]
    step = 0
    prev = None
    for r in rs[1:]:
        nst = sum(1 for t in TERR if r < t)
        if nst > step:
            rt = TERR[nst - 1]
            zlow = zd(rt) + TERR_H * step
            P.append((rt + 0.10, zlow - 0.02, 0)); P.append((rt + 0.03, zlow, 0))          # labio de abajo
            P.append((rt - 0.02, zlow + 0.02, 2)); P.append((rt - 0.06, zlow + TERR_H * 0.85, 2))  # cara del escalón: luz
            P.append((rt - 0.10, zlow + TERR_H, 0))
            step = nst
        P.append((r, zd(r) + TERR_H * step, 0))
    # labio del óculo (semicírculo) y exterior negro
    ztop = P[-1][1]
    for k in range(1, 9):                                   # labio semicircular hacia el eje
        a = math.radians(-90 - 180 * k / 8)
        P.append((OCULUS_R + (T / 2) * math.cos(a), ztop + T / 2 + (T / 2) * math.sin(a), 0 if k < 5 else 3))
    zo = ztop + T
    for r in np.linspace(OCULUS_R, R_IN + T, 30)[1:]:
        u = min(1.0, r / (R_IN + T))
        P.append((r, WALL_TOP + 0.3 + (zo - WALL_TOP - 0.3) * math.sqrt(max(0.0, 1 - u ** 2.4)), 3))
    for z in np.linspace(WALL_TOP + 0.3, -0.30, 8)[1:]:
        P.append((R_IN + T, z, 3))
    for r in np.linspace(R_IN + T, 0, 6)[1:]:
        P.append((r, -0.30 - 0.0 if r > 0.01 else -0.30, 3))
    return P


def revolve(name, prof, ncol, mats):
    verts, faces, fm = [], [], []
    idx = []
    for (r, z, m) in prof:
        if r < 1e-6:
            idx.append([len(verts)]); verts.append((0.0, 0.0, z))
        else:
            row = []
            for j in range(ncol):
                th = 2 * math.pi * j / ncol
                row.append(len(verts)); verts.append((r * math.cos(th), r * math.sin(th), z))
            idx.append(row)
    for i in range(len(prof) - 1):
        A, Bm = idx[i], idx[i + 1]; m = prof[i + 1][2] if prof[i][2] != prof[i + 1][2] and prof[i + 1][2] == 2 else prof[i][2]
        if prof[i][2] == 2 and prof[i + 1][2] == 2:
            m = 2
        for j in range(ncol):
            jn = (j + 1) % ncol
            if len(A) == 1 and len(Bm) > 1:
                faces.append((A[0], Bm[j], Bm[jn]))
            elif len(A) > 1 and len(Bm) == 1:
                faces.append((A[j], Bm[0], A[jn]))
            elif len(A) > 1:
                faces.append((A[j], A[jn], Bm[jn], Bm[j]))
            else:
                continue
            fm.append(m)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    me.polygons.foreach_set('material_index', np.array(fm, dtype=np.int32))
    for p in me.polygons:
        p.use_smooth = True
    for mm in mats:
        me.materials.append(mm)
    return link(bpy.data.objects.new(name, me))


def boolean(ob, cutter, op='DIFFERENCE'):
    md = ob.modifiers.new('b', 'BOOLEAN'); md.operation = op; md.object = cutter; md.solver = 'EXACT'
    bpy.context.view_layer.objects.active = ob
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = me; bpy.data.meshes.remove(old)
    cutter.hide_render = True; cutter.hide_viewport = True


def cylinder_y(name, r, y0, y1, zc, x=0.0, n=128, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=cap, radius=r, segments=n)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
    f = [f for f in bm.faces]
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:] if cap else bm.edges[:])
    vs = [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=vs, vec=(0, y1 - y0, 0))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y0, zc))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


def tube(name, pts, r, n=16, closed=True):
    """Barrido de un círculo de radio r a lo largo de una polilínea 3D."""
    P = np.array(pts, float); N = len(P)
    T_ = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
    ref = np.array([0, 1.0, 0]) if abs(T_[0] @ [0, 1, 0]) < 0.9 else np.array([1.0, 0, 0])
    verts = []
    for i in range(N):
        u = np.cross(T_[i], ref); u /= np.linalg.norm(u); v = np.cross(T_[i], u)
        for k in range(n):
            a = 2 * math.pi * k / n
            verts.append(tuple(P[i] + r * (math.cos(a) * u + math.sin(a) * v)))
    faces = []
    for i in range(N if closed else N - 1):
        i2 = (i + 1) % N
        for k in range(n):
            k2 = (k + 1) % n
            faces.append((i * n + k, i * n + k2, i2 * n + k2, i2 * n + k))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


def pill_outline(y, inset=0.0, n=128):
    """Contorno de la píldora en el plano XZ (a la altura de la puerta), antihorario visto de frente."""
    r = PILL_R - inset; pts = []
    for a in np.linspace(-90, 90, n // 2):
        t = math.radians(a); pts.append((PILL_X1 + r * math.cos(t), y, DOOR_ZC + r * math.sin(t)))
    for a in np.linspace(90, 270, n // 2):
        t = math.radians(a); pts.append((r * math.cos(t), y, DOOR_ZC + r * math.sin(t)))
    return pts


def ring_xz(cx, cz, y, r, n=128):
    return [(cx + r * math.cos(2 * math.pi * k / n), y, cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def annulus(name, r0, r1, z, n=256, a0=0.0, a1=2 * math.pi):
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    verts, faces = [], []
    m = n if full else n + 1
    for k in range(m):
        a = a0 + (a1 - a0) * k / n
        verts += [(r0 * math.cos(a), r0 * math.sin(a), z), (r1 * math.cos(a), r1 * math.sin(a), z)]
    for k in range(n):
        k2 = (k + 1) % m if full else k + 1
        faces.append((2 * k, 2 * k + 1, 2 * k2 + 1, 2 * k2))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    return link(bpy.data.objects.new(name, me))


def text_mesh(name, body, font, size, spacing, x, y, z, mat):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.space_character = spacing
    cu.space_line = 1.15; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(os.path.join(FONT_DIR, font), check_existing=True)
    ob = link(bpy.data.objects.new(name, cu))
    ob.location = (x, y, z); ob.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(mat)
    return ob


# ------------------------------------------------------------------ escena
def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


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
    sc.cycles.max_bounces = 8; sc.cycles.volume_step_rate = 4.0
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 0.35
    M = {
        'Interior': mat_diffuse('M_H2_Interior', COL['Interior'], 0.8, sss=0.03),
        'Piso': mat_diffuse('M_H2_Piso', COL['Piso'], 0.7),
        'Luz': mat_emit('M_H2_LuzTerraza', COL['LuzCalida'], 22.0),
        'LuzCornisa': mat_emit('M_H2_LuzCornisa', COL['LuzCalida'], 160.0),
        'Negro': mat_black('M_H2_Negro'),
        'Estanque': mat_diffuse('M_H2_Estanque', '#E3E8F6', 0.6, emis=COL['LuzAlma'], emis_str=0.35),
        'Surco': mat_diffuse('M_H2_Surco', COL['Surco'], 0.9),
        'Grafito': mat_diffuse('M_H2_Grafito', '#4A4B50', 0.6),
        'Labio': mat_diffuse('M_H2_Labio', COL['Labio'], 0.55),
        'LineaLuz': mat_emit('M_H2_LineaLuz', COL['LuzCalida'], 8.0),
        'Titulo': mat_emit('M_H2_Titulo', '#F4F2EE', 2.2),
        'Vidrio': mat_frosted('M_H2_Vidrio'),
        'Disco': mat_diffuse('M_H2_Disco', '#F4F2EE', 0.6, sss=0.05),
        'LuzAlma': mat_emit('M_H2_LuzAlma', COL['LuzAlma'], 5.0),
        'Cielo': mat_emit('M_H2_Cielo', COL['Cielo'], 40.0),
    }
    # cáscara
    shell = revolve('H2_Cascara', shell_profile(), NCOL, [M['Interior'], M['Piso'], M['Luz'], M['Negro'], M['Estanque']])
    # vano de la puerta (booleano exacto sobre la cáscara cerrada) + túnel blanco hasta la fachada
    cut = cylinder_y('__vano', DOOR_R, FAC_Y - 0.2, -R_IN + 1.0, DOOR_ZC)
    boolean(shell, cut)
    tun = cylinder_y('H2_Tunel', DOOR_R, FAC_Y + 0.01, -R_IN + 0.35, DOOR_ZC, cap=False)
    tun.data.materials.append(M['Interior'])
    for p in tun.data.polygons:
        p.flip()
    # canto redondeado del vano por dentro (aro claro) y por fuera, en la fachada
    rw = R_IN - WALL_LEAN
    tube('H2_LuzCornisa', [((rw - 0.12) * math.cos(2 * math.pi * k / 256), (rw - 0.12) * math.sin(2 * math.pi * k / 256), WALL_TOP + 0.14) for k in range(256)], 0.025, 8).data.materials.append(M['LuzCornisa'])
    # fachada: losa en píldora de grafito con el vano, labio claro y línea de luz
    yf = FAC_Y - FAC_T
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pill_outline(yf)]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, FAC_T, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('H2_Fachada'); bm.to_mesh(me); bm.free()
    fac = link(bpy.data.objects.new('H2_Fachada', me)); fac.data.materials.append(M['Grafito'])
    cut2 = cylinder_y('__vano2', DOOR_R, yf - 0.3, FAC_Y + 0.3, DOOR_ZC)
    boolean(fac, cut2)
    tube('H2_LabioFachada', pill_outline(yf, inset=0.045), 0.05, 18).data.materials.append(M['Labio'])
    tube('H2_LineaLuz', pill_outline(yf - 0.012, inset=0.13), 0.007, 8).data.materials.append(M['LineaLuz'])
    tube('H2_AroVano', ring_xz(0.0, DOOR_ZC, yf, DOOR_R + 0.04), 0.05, 18).data.materials.append(M['Labio'])
    # hoja de vidrio esmerilado (corre hacia +X dentro de la losa)
    leaf = cylinder_y('H2_Hoja', DOOR_R + 0.08, FAC_Y - FAC_T / 2 - LEAF_T / 2, FAC_Y - FAC_T / 2 + LEAF_T / 2, DOOR_ZC)
    leaf.data.materials.append(M['Vidrio'])
    # título
    text_mesh('H2_Titulo', 'SOUL CHARGER\nCENTER', 'microgrammanormal.ttf', 0.25, 1.1, 2.0, yf - 0.006, DOOR_ZC, M['Titulo'])
    # disco flotante con su luz por debajo, y Alma (marcador)
    bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=DISC_R, depth=DISC_T, location=(0, 0, DISC_Z))
    disc = bpy.context.active_object; disc.name = 'H2_Disco'
    bv = disc.modifiers.new('bv', 'BEVEL'); bv.width = 0.05; bv.segments = 6
    for p in disc.data.polygons:
        p.use_smooth = True
    disc.data.materials.append(M['Disco'])
    tube('H2_LuzDisco', [(DISC_R * 0.93 * math.cos(2 * math.pi * k / 192), DISC_R * 0.93 * math.sin(2 * math.pi * k / 192), DISC_Z - DISC_T / 2 - 0.006) for k in range(192)], 0.012, 8).data.materials.append(M['LuzAlma'])
    annulus('H2_PlatoDisco', DISC_R * 0.35, DISC_R * 0.37, DISC_Z + DISC_T / 2 + 0.002).data.materials.append(M['Surco'])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.34, location=(0, 0, 1.55))
    alma = bpy.context.active_object; alma.name = 'H2_AlmaMarcador'
    am = bpy.data.materials.new('M_H2_Alma')
    if am.node_tree is None:
        am.use_nodes = True
    ab = next(n for n in am.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    ab.inputs['Base Color'].default_value = (*srgb('#C9D6FF'), 1); ab.inputs['Transmission Weight'].default_value = 0.85
    ab.inputs['Roughness'].default_value = 0.3; ab.inputs['Emission Color'].default_value = (*srgb(COL['LuzAlma']), 1)
    ab.inputs['Emission Strength'].default_value = 1.2
    for p in alma.data.polygons:
        p.use_smooth = True
    alma.data.materials.append(am)
    # surcos del piso y los cinco segmentos
    for i, r in enumerate(FLOOR_RINGS):
        annulus(f'H2_Surco{i}', r - 0.008, r + 0.008, 0.003).data.materials.append(M['Surco'])
    for k in range(5):
        a = math.radians(-90 + 36 + 72 * k)
        p0 = (STAGE_R[0] * math.cos(a), STAGE_R[0] * math.sin(a)); p1 = (STAGE_R[1] * math.cos(a), STAGE_R[1] * math.sin(a))
        me = bpy.data.meshes.new(f'H2_Junta{k}')
        nx, ny = -math.sin(a) * 0.008, math.cos(a) * 0.008
        me.from_pydata([(p0[0] - nx, p0[1] - ny, 0.003), (p1[0] - nx, p1[1] - ny, 0.003), (p1[0] + nx, p1[1] + ny, 0.003), (p0[0] + nx, p0[1] + ny, 0.003)], [], [(0, 1, 2, 3)])
        link(bpy.data.objects.new(f'H2_Junta{k}', me)).data.materials.append(M['Surco'])
    # cielo del óculo y haz
    zroof = max(p[1] for p in shell_profile()) + 0.02
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=OCULUS_R + 0.25, fill_type='NGON', location=(0, 0, zroof))
    sky = bpy.context.active_object; sky.name = 'H2_Cielo'; sky.data.materials.append(M['Cielo'])
    sky.rotation_euler = (math.radians(180), 0, 0)
    bpy.ops.object.light_add(type='SPOT', location=(0, 0, zroof - 0.05))
    spot = bpy.context.active_object; spot.data.energy = 140000; spot.data.spot_size = math.radians(25); spot.data.spot_blend = 0.6
    spot.data.color = srgb('#FFF6EA'); spot.data.shadow_soft_size = 0.6
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=1.75, radius2=OCULUS_R * 0.98, depth=APEX - 0.3, end_fill_type='NOTHING', location=(0, 0, (APEX + 0.3) / 2 + 0.15))
    beam = bpy.context.active_object; beam.name = 'H2_Haz'
    # haz FALSO (como el de Unreal): emisión transparente, fuerte en el centro de la silueta y arriba; bordes suaves
    vm = bpy.data.materials.new('M_H2_Haz')
    if vm.node_tree is None:
        vm.use_nodes = True
    nt = vm.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs['Facing'], pw.inputs[0])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(pw.outputs[0], inv.inputs[1])
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    vg = nt.nodes.new('ShaderNodeMapRange'); vg.inputs['From Min'].default_value = 0.0; vg.inputs['From Max'].default_value = 1.0
    vg.inputs['To Min'].default_value = 0.25; vg.inputs['To Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], vg.inputs['Value'])
    al = nt.nodes.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; nt.links.new(inv.outputs[0], al.inputs[0]); nt.links.new(vg.outputs['Result'], al.inputs[1])
    al2 = nt.nodes.new('ShaderNodeMath'); al2.operation = 'MULTIPLY'; al2.inputs[1].default_value = 0.22; nt.links.new(al.outputs[0], al2.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#FFF8EE'), 1); em.inputs['Strength'].default_value = 2.2
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(al2.outputs[0], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    beam.visible_shadow = False
    beam.data.materials.append(vm)
    # suelo negro de afuera y una luz frontal tenue (solo la fachada la recibe: el edificio es negro)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.31))
    gnd = bpy.context.active_object; gnd.name = 'H2_SueloNegro'; gnd.data.materials.append(M['Negro'])
    L = bpy.data.lights.new('FRENTE', 'AREA'); L.shape = 'DISK'; L.size = 6.0; L.energy = 2600; L.color = srgb('#E8ECF5')
    lf = link(bpy.data.objects.new('FRENTE', L)); lf.location = (1.8, -17.0, 5.5); look_at(lf, (1.8, FAC_Y, DOOR_ZC))
    # cuenta de triángulos
    dg = bpy.context.evaluated_depsgraph_get()
    REPORT['tris'] = {o.name: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons) for o in sc.objects if o.type == 'MESH' and not o.hide_render}
    w = bpy.data.worlds.new('W'); sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    cd = bpy.data.cameras.new('CAM'); cam = link(bpy.data.objects.new('CAM', cd)); sc.camera = cam
    EYE = 1.30

    def cam_at(loc, target, lens):
        cam.location = Vector(loc); look_at(cam, target); cd.lens = lens

    def door(open_frac):
        leaf.location = (LEAF_OPEN * open_frac, 0, 0)

    views = {
        '1': ('afuera_lejos', 0.0, lambda: cam_at((0.9, -24.0, EYE), (0.9, FAC_Y, DOOR_ZC - 0.2), 32)),
        '2': ('afuera_cerca', 0.0, lambda: cam_at((0.6, -14.0, EYE), (1.0, FAC_Y, DOOR_ZC - 0.1), 30)),
        '3': ('puerta_abriendose', 0.55, lambda: cam_at((0.3, -13.0, EYE), (0.9, FAC_Y, DOOR_ZC - 0.1), 30)),
        '4': ('umbral', 1.0, lambda: cam_at((0.0, -10.6, EYE), (0.0, 0.0, 1.35), 26)),
        '5': ('adentro', 1.0, lambda: cam_at((0.0, -4.3, EYE), (0.0, 0.0, 1.6), 20)),
        '6': ('mirando_arriba', 1.0, lambda: cam_at((0.0, -3.8, EYE), (0.0, 0.4, 6.5), 16)),
        '7': ('hacia_la_puerta', 1.0, lambda: cam_at((0.6, 3.2, EYE), (0.0, -7.0, 1.8), 20)),
        '8': ('corte_seccion', 1.0, None),
        '9': ('corte_axonometrica', 1.0, None),
    }
    for k in VIEWS:
        if k not in views:
            continue
        nm, op, setup = views[k]
        door(op)
        cutobj = None
        if k in ('8', '9'):
            # corte: se quita la mitad de adelante de la cáscara (solo para entender el espacio)
            box = bpy.data.objects.new('__corte', bpy.data.meshes.new('__c')); link(box)
            bmc = bmesh.new(); bmesh.ops.create_cube(bmc, size=1.0); bmc.to_mesh(box.data); bmc.free()
            box.scale = (30, 9.0, 20); box.location = (0, -4.5 - 0.0, 5)
            cut_targets = [o for o in sc.objects if o.type == 'MESH' and o.name.startswith(('H2_Cascara', 'H2_Tunel', 'H2_LuzCornisa', 'H2_Surco', 'H2_Junta'))]
            for o in cut_targets:
                md = o.modifiers.new('corte', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = box; md.solver = 'FLOAT'
            box.hide_render = True
            for o in sc.objects:
                if o.name.startswith(('H2_Fachada', 'H2_Labio', 'H2_LineaLuz', 'H2_AroVano', 'H2_Hoja', 'H2_Titulo', 'H2_AroVanoInt')):
                    o.hide_render = True
            if k == '8':
                cam.location = Vector((0.0, -30.0, 3.9)); cam.rotation_euler = (math.radians(90), 0, 0)
                cd.type = 'ORTHO'; cd.ortho_scale = 17.5
            else:
                cam_at((8.5, -10.0, 8.0), (0.0, 1.2, 2.2), 24)
        else:
            setup()
        sc.render.filepath = os.path.join(OUT, f'hall2_{k}_{nm}.png')
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
        if k in ('8', '9'):
            cd.type = 'PERSP'
            for o in cut_targets:
                o.modifiers.clear()
            for o in sc.objects:
                if o.name.startswith(('H2_Fachada', 'H2_Labio', 'H2_LineaLuz', 'H2_AroVano', 'H2_Hoja', 'H2_Titulo', 'H2_AroVanoInt')):
                    o.hide_render = False
    if os.environ.get('HL_WALK'):
        # recorrido: acercarse en el negro → la puerta corre como el switch → entrar hasta quedar frente a Alma (24 fps)
        od = os.path.join(OUT, 'recorrido'); os.makedirs(od, exist_ok=True)
        fps, dur = 24, 11.0
        def sm_(x):
            x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
        nfr = int(dur * fps)
        step = int(os.environ.get('HL_WALK_STEP', '1'))
        for fi in range(0, nfr + 1, step):
            t = fi / fps
            if t < 3.0:
                y = -26.0 + 12.0 * sm_(t / 3.0) * 0.999
            elif t < 5.2:
                y = -14.0
            else:
                y = -14.0 + (14.0 - 4.3) * sm_((t - 5.2) / 5.8)
            door(sm_((t - 3.0) / 2.0))
            tgt_z = DOOR_ZC - 0.15 if y < -9.0 else 1.45 + 0.2 * sm_((y + 9.0) / 4.0)
            tx = 0.9 * (1 - sm_((t - 4.0) / 2.0))
            cam_at((0.0, y, EYE), (tx, y + 10.0, tgt_z), 24)
            sc.render.filepath = os.path.join(od, f'w_{fi:04d}.png'); bpy.ops.render.render(write_still=True)
        REPORT['walk_frames'] = nfr // step + 1
    door(0.0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'Hall2.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('H2_REPORT ' + json.dumps(REPORT))
