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
R_IN, T = 8.0, 0.35                 # 🟢 Beltrán: la puerta toma el ancho del MURO (sin pasillo) → la cúpula es una cáscara
                                    # delgada que envuelve el Hall: interior de 16 m, muro de 35 cm
WALL_TOP, WALL_LEAN = 3.8, 0.12     # el muro sube hasta 3,8 m y se inclina 12 cm hacia adentro
# 🟢 Beltrán (11-22): "lo encuentro super pobre": el interior como sus refes (cúpula continua con un ÓCULO GRANDE de
# borde grueso que se ilumina, marcas de encofrado, filas de puntitos, círculo en el piso) y la BASE central orgánica
# (el plato con el disco interior corrido)
APEX, OCULUS_R = 6.5, 2.5           # donde la bóveda llega al óculo, y el radio del óculo (Ø 5 m)
RIM_H = 1.0                         # el aro del óculo: pared vertical de 1 m que la luz de arriba enciende
LINES = os.environ.get('HL_LINES', '0') == '1'     # opción B: meridianos finos + anillos en el piso (la estructura)
N_MERID, FLOOR_RINGS2 = 24, (3.2, 5.6)
TERR = ()                           # (v1 tenía 3 terrazas con luz: interior más minimal, sin ellas)
TERR_H = 0.20
POOL_R, POOL_D = 2.6, 0.22          # estanque central (radio, hondo)
DISC_R, DISC_T, DISC_Z = 1.55, 0.14, 0.42   # disco flotante
FLOOR_RINGS = (3.7, 4.9, 6.0)
STAGE_R = (2.6, 3.7)                # anillo de los cinco segmentos
DOOR_R, DOOR_ZC = 1.60, 1.95        # vano de la puerta (Ø 3,2) y su centro
# 🟢 Beltrán (11-22, maqueta SketchUp): la entrada es una CÁPSULA que sale del edificio con profundidad, larga (~3:1),
# baja, con la puerta en el eje del edificio; el edificio es una cúpula negra baja y ancha. El interior: MÁS MINIMAL.
FAC_Y, FAC_T = -8.12, 0.53          # la cápsula se apoya contra el muro: 53 cm de canto (frente en −8,65); el paso = ~65 cm
PILL_R, PILL_X1 = 1.90, 7.60        # cápsula: radio de los extremos; centro del extremo derecho (11,4 × 3,8 m)
R_DOME, DOME_EXP = 9.0, 2.5         # cúpula negra exterior: radio en planta y forma (superelipse)
LEAF_T, LEAF_OPEN = 0.04, 3.70      # hoja de vidrio y su recorrido hasta esconderse
NCOL = 256

COL = {'Interior': '#F5F3EF', 'Piso': '#ECE9E3', 'Surco': '#4A4744', 'Negro': '#000000', 'Grafito': '#3A3B3F',
       'Labio': '#B9B6B0', 'LuzCalida': '#FFF7EE', 'LuzAlma': '#A9C1FF', 'Cielo': '#F3F6FF'}


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob


def mat_diffuse(name, hexc, rough=0.75, sss=0.0, emis=None, emis_str=0.0, ao=0.0, ao_dist=1.2):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*srgb(hexc), 1); b.inputs['Roughness'].default_value = rough
    if ao:
        nt = m.node_tree
        aon = nt.nodes.new('ShaderNodeAmbientOcclusion'); aon.samples = 16; aon.inputs['Distance'].default_value = ao_dist
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1.0 - ao; mr.inputs['To Max'].default_value = 1.0
        nt.links.new(aon.outputs['AO'], mr.inputs['Value'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs['A'].default_value = (*srgb(hexc), 1)
        nt.links.new(mr.outputs['Result'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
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


def interior_curve(collar=True):
    """Piso → cove (R 1) → UNA superelipse (n 3,2) del muro al óculo → (collar) aro vertical del óculo. [(r, z, mat)]
    mat: 0 interior · 1 piso · 5 aro del óculo."""
    P = []
    RC = 1.0
    for r in np.linspace(0, R_IN - RC, 18):
        P.append((r, 0.0, 1))
    for k in range(1, 11):
        a = math.radians(-90 + 90 * k / 10)
        P.append((R_IN - RC + RC * math.cos(a), RC + RC * math.sin(a), 0))
    n_, b_ = 3.2, APEX - RC
    tend = math.acos((OCULUS_R / R_IN) ** (n_ / 2))
    for t in np.linspace(0, tend, 80)[1:]:
        P.append((R_IN * math.cos(t) ** (2 / n_), RC + b_ * math.sin(t) ** (2 / n_), 0))
    if collar:
        # redondeo (R 0,22) donde la bóveda se encuentra con el aro: nada de cantos vivos
        last = P.pop()
        fl = fillet(P[-3][:2], (OCULUS_R, APEX), (OCULUS_R, APEX + RIM_H), 0.22, 10)
        while P and P[-1][0] < fl[0][0] + 0.005:
            P.pop()
        for q in fl:
            P.append((q[0], q[1], 0))
        for h in np.linspace(fl[-1][1] - APEX, RIM_H, 8)[1:]:
            P.append((OCULUS_R, APEX + h, 5))
    return P


def shell_profile():
    """Interior → labio del óculo → EXTERIOR = el interior desplazado T por su normal (cáscara delgada, negra) → fondo."""
    P = interior_curve()
    ztop = P[-1][1]
    for k in range(1, 9):                                   # labio del aro, arriba (hacia afuera)
        a = math.radians(180 - 180 * k / 8)
        P.append((OCULUS_R + T / 2 + (T / 2) * math.cos(a), ztop + (T / 2) * math.sin(a), 5 if k < 3 else 3))
    W = np.array([(r, z) for (r, z, m) in interior_curve(False)[17:]])     # del arranque del cove hasta el óculo
    tg = np.gradient(W, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    nrm = np.stack([tg[:, 1], -tg[:, 0]], 1)                           # hacia afuera del cuarto
    E = W + nrm * T
    P.append((OCULUS_R + T, E[-1][1] + 0.05, 3))                   # el aro por fuera, hasta la cáscara
    for (r, z) in E[::-1][1:]:
        P.append((max(r, OCULUS_R + T), z, 3))
    P.append((E[0][0], -0.35, 3))
    for r in np.linspace(E[0][0], 0, 8)[1:]:
        P.append((r, -0.35, 3))
    return P


def revolve(name, prof, ncol, mats, half=False):
    verts, faces, fm = [], [], []
    idx = []
    nv = ncol + 1 if half else ncol
    for (r, z, m) in prof:
        if r < 1e-6:
            idx.append([len(verts)]); verts.append((0.0, 0.0, z))
        else:
            row = []
            for j in range(nv):
                th = (math.pi * j / ncol) if half else (2 * math.pi * j / ncol)
                row.append(len(verts)); verts.append((r * math.cos(th), r * math.sin(th), z))
            idx.append(row)
    for i in range(len(prof) - 1):
        A, Bm = idx[i], idx[i + 1]; m = prof[i + 1][2] if prof[i][2] != prof[i + 1][2] and prof[i + 1][2] == 2 else prof[i][2]
        if prof[i][2] == 2 and prof[i + 1][2] == 2:
            m = 2
        for j in range(ncol):
            jn = (j + 1) if half else (j + 1) % ncol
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
    # marco estable: las curvas son planas -> u = normal del plano (constante), v = T x u (sin NaN ni torsión)
    _, _, vt = np.linalg.svd(P - P.mean(0))
    nrm = vt[2] / np.linalg.norm(vt[2])
    verts = []
    for i in range(N):
        u = nrm; v = np.cross(T_[i], u); v /= np.linalg.norm(v) + 1e-12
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


BASE_OFF = 0.40                     # el disco va corrido hacia atrás (lejos de la puerta)…
BASE_OFF_X = -0.20                  # …y un poco a la izquierda, como en la foto de Beltrán


def build_base(nth=320):
    """La base = el plato de la foto de Beltrán: contorno OVALADO con canto exterior grueso redondeado arriba; el borde
    BAJA hacia adentro como un cuenco hasta un valle hondo y suave; de ahí sube el DISCO PLANO con un canto definido.
    El disco va corrido atrás-izquierda: atrás casi toca el borde, adelante el borde queda ancho."""
    ca = Vector((BASE_OFF_X, BASE_OFF))
    A_, B_ = 2.25, 1.75                                     # semiejes del óvalo (4,5 × 3,5 m)
    T_ = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
    ox = A_ * np.cos(T_); oy = B_ * np.sin(T_) * (1 + 0.05 * np.cos(T_))
    ang = np.arctan2(oy - ca.y, ox - ca.x); dist = np.hypot(ox - ca.x, oy - ca.y)
    o = np.argsort(ang); ang, dist = ang[o], dist[o]
    RD = 1.15                                               # radio del disco (Ø 2,3 m)
    ZD, ZV, ZL = 0.40, 0.10, 0.30                           # disco · fondo del valle · cresta del canto
    rows = []
    for j in range(nth):
        th = -np.pi + 2 * np.pi * j / nth
        Ro = float(np.interp(th, ang, dist, period=2 * np.pi))
        Wv = max(0.16, Ro - RD)                             # lo que queda entre el disco y el borde
        wf = min(0.30, 0.45 * Wv)                           # filete cóncavo al pie del disco
        wl = min(0.14, 0.30 * Wv)                           # canto exterior
        pts = []
        for rho in np.linspace(0, RD - 0.03, 10):           # disco plano
            pts.append((rho, ZD))
        for a_ in np.linspace(90, 0, 5)[1:]:                # canto del disco (radio 3 cm)
            r_ = math.radians(a_)
            pts.append((RD - 0.03 + 0.03 * math.cos(r_), ZD - 0.03 + 0.03 * math.sin(r_)))
        zf = ZV + 0.55 * (ZD - ZV)                          # pared corta del disco y filete cóncavo hasta el valle
        pts.append((RD, zf))
        for q in np.linspace(0, 1, 10)[1:]:
            a_ = math.radians(180 + 90 * q)
            pts.append((RD + wf + wf * math.cos(a_), zf + (zf - ZV) * math.sin(a_)))
        e_valle = RD + wf; e_cresta = max(e_valle + 0.02, Ro - wl)
        for q in np.linspace(0, 1, 12)[1:]:                 # el borde sube como cuenco hasta la cresta
            pts.append((e_valle + (e_cresta - e_valle) * q, ZV + (ZL - ZV) * (0.5 - 0.5 * math.cos(math.pi * q))))
        rl = Ro - e_cresta                                  # canto grueso: cuarto de círculo arriba y banda casi vertical
        for a_ in np.linspace(90, 0, 7)[1:]:
            r_ = math.radians(a_)
            pts.append((e_cresta + rl * math.cos(r_), ZL - rl + rl * math.sin(r_)))
        pts.append((Ro, 0.05)); pts.append((Ro - 0.03, 0.01))
        rows.append([(ca.x + rho * math.cos(th), ca.y + rho * math.sin(th), z) for (rho, z) in pts])
    nr = len(rows[0])
    verts = [v for j in range(nth) for v in rows[j]]
    faces = []
    for j in range(nth):
        j2 = (j + 1) % nth
        for i in range(nr - 1):
            faces.append((j * nr + i, j2 * nr + i, j2 * nr + i + 1, j * nr + i + 1))
    c_bot = len(verts); verts.append((ca.x, ca.y, 0.01))
    for j in range(nth):
        j2 = (j + 1) % nth
        faces.append((j * nr + nr - 1, j2 * nr + nr - 1, c_bot))
    me = bpy.data.meshes.new('H2_Base'); me.from_pydata(verts, [], faces); me.update()
    bmx = bmesh.new(); bmx.from_mesh(me); bmesh.ops.remove_doubles(bmx, verts=bmx.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces[:]); bmx.to_mesh(me); bmx.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    return link(bpy.data.objects.new('H2_Base', me))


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
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -0.2
    for lk in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try:
            sc.view_settings.look = lk; break
        except BaseException:
            pass
    M = {
        'Interior': mat_diffuse('M_H2_Interior', COL['Interior'], 0.8, sss=0.03, ao=0.45, ao_dist=1.6),
        'Piso': mat_diffuse('M_H2_Piso', COL['Piso'], 0.32, ao=0.55, ao_dist=1.4),
        'Aro': mat_diffuse('M_H2_Aro', '#FBFAF8', 0.6, emis='#FFFFFF', emis_str=0.35, ao=0.35, ao_dist=0.8),
        'Base': mat_diffuse('M_H2_Base', '#F2F0EB', 0.6, sss=0.05, ao=0.6, ao_dist=0.7),
        'Encofrado': mat_diffuse('M_H2_Encofrado', '#DCD7CF', 0.85),
        'Punto': mat_diffuse('M_H2_Punto', '#8F8A83', 0.8),
        'Luz': mat_emit('M_H2_LuzTerraza', COL['LuzCalida'], 22.0),
        'LuzCornisa': mat_emit('M_H2_LuzCornisa', COL['LuzCalida'], 160.0),
        'Negro': mat_black('M_H2_Negro'),
        'Estanque': mat_diffuse('M_H2_Estanque', '#E3E8F6', 0.6, emis=COL['LuzAlma'], emis_str=0.35),
        'Surco': mat_diffuse('M_H2_Surco', COL['Surco'], 0.9),
        'Grafito': mat_diffuse('M_H2_Grafito', '#4A4B50', 0.6),
        'Labio': mat_diffuse('M_H2_Labio', COL['Labio'], 0.55),
        'LineaLuz': mat_emit('M_H2_LineaLuz', COL['LuzCalida'], 8.0),
        'Titulo': mat_diffuse('M_H2_Titulo', '#3A3A3C', 0.8),
        'Frente': mat_diffuse('M_H2_Frente', '#ECE9E3', 0.62, sss=0.02),
        'Banda': mat_diffuse('M_H2_Banda', '#8E8C88', 0.7),
        'Vidrio': mat_frosted('M_H2_Vidrio'),
        'Disco': mat_diffuse('M_H2_Disco', '#F4F2EE', 0.6, sss=0.05),
        'LuzAlma': mat_emit('M_H2_LuzAlma', COL['LuzAlma'], 5.0),
        'Cielo': mat_emit('M_H2_Cielo', COL['Cielo'], 22.0),
    }
    # cáscara
    shell = revolve('H2_Cascara', shell_profile(), NCOL, [M['Interior'], M['Piso'], M['Luz'], M['Negro'], M['Estanque'], M['Aro']])
    # vano de la puerta (booleano exacto sobre la cáscara cerrada) + túnel blanco hasta la fachada
    cut = cylinder_y('__vano', DOOR_R, FAC_Y - FAC_T - 0.2, -R_IN + 1.0, DOOR_ZC)   # atraviesa la cúpula negra y el muro
    boolean(shell, cut)
    from mathutils.bvhtree import BVHTree
    _dg = bpy.context.evaluated_depsgraph_get(); _bvh = BVHTree.FromObject(shell, _dg)
    lip = []
    for k in range(160):
        a_ = 2 * math.pi * k / 160
        x_, z_ = (DOOR_R + 0.03) * math.cos(a_), DOOR_ZC + (DOOR_R + 0.03) * math.sin(a_)
        hit = _bvh.ray_cast(Vector((x_, -5.0, z_)), Vector((0, -1, 0)), 6.0)
        if hit[0] is not None:
            lip.append(tuple(hit[0] + hit[1] * 0.01))
    if len(lip) > 40:
        tube('H2_LabioPuertaInt', lip, 0.07, 16).data.materials.append(M['Interior'])
    REPORT['labio_puerta'] = len(lip)
    tun = cylinder_y('H2_Tunel', DOOR_R - 0.003, FAC_Y - FAC_T + 0.01, -R_IN + 0.02, DOOR_ZC, cap=False)   # el paso: solo el ancho del muro
    tun.data.materials.append(M['Interior'])
    for p in tun.data.polygons:
        p.flip()
    # canto redondeado del vano por dentro (aro claro) y por fuera, en la fachada
    # fachada: losa en píldora de grafito con el vano, labio claro y línea de luz
    yf = FAC_Y - FAC_T
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pill_outline(yf)]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, FAC_T, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('H2_Fachada'); bm.to_mesh(me); bm.free()
    fac = link(bpy.data.objects.new('H2_Fachada', me))
    for mm in (M['Frente'], M['Banda'], M['Negro']):
        fac.data.materials.append(mm)
    cut2 = cylinder_y('__vano2', DOOR_R, yf - 0.3, FAC_Y + 0.3, DOOR_ZC)
    boolean(fac, cut2)
    mi = [0 if p.normal.y < -0.9 else (2 if p.normal.y > 0.9 else 1) for p in fac.data.polygons]
    fac.data.polygons.foreach_set('material_index', np.array(mi, dtype=np.int32))
    for p in fac.data.polygons:
        p.use_smooth = abs(p.normal.y) < 0.9
    tube('H2_LabioFachada', pill_outline(yf, inset=0.035), 0.045, 18).data.materials.append(M['Labio'])
    tube('H2_AroVano', ring_xz(0.0, DOOR_ZC, yf, DOOR_R + 0.035), 0.045, 18).data.materials.append(M['Labio'])
    # hoja de vidrio esmerilado (corre hacia +X dentro de la losa)
    leaf = cylinder_y('H2_Hoja', DOOR_R + 0.08, yf + 0.30, yf + 0.30 + LEAF_T, DOOR_ZC)
    leaf.data.materials.append(M['Vidrio'])
    # título
    text_mesh('H2_Titulo', 'SOUL CHARGER\nCENTER', 'microgrammanormal.ttf', 0.48, 1.1, 2.35, yf - 0.006, DOOR_ZC, M['Titulo'])
    # BASE central orgánica (la ref del plato): contorno de huevo suave, borde ancho que sube a una cresta y cae en un canto
    # grueso; adentro un valle y el DISCO INTERIOR CORRIDO hacia atrás (el borde queda asimétrico, más ancho adelante)
    base = build_base()
    base.data.materials.append(M['Base'])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.34, location=(BASE_OFF_X, BASE_OFF, 1.75))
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
    # marcas de encofrado: anillos finos cada ~0,55 m por la bóveda (dibujan la curva, como en la ref).
    # 🟢 Beltrán: "las líneas me gustan, probablemente sean líneas de luz que se animen" → cada anillo es una línea de luz
    LIGHT_LINES = []
    IC = interior_curve(False)
    D = np.array([(r, z) for (r, z, m) in IC[20:]])
    sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    tgd = np.gradient(D, axis=0); tgd /= np.linalg.norm(tgd, axis=1, keepdims=True)
    nin = np.stack([-tgd[:, 1], tgd[:, 0]], 1)
    for i, sv in enumerate(np.arange(0.6, sl[-1] - 0.3, 0.55)):
        r_ = float(np.interp(sv, sl, D[:, 0])); z_ = float(np.interp(sv, sl, D[:, 1]))
        nx_ = float(np.interp(sv, sl, nin[:, 0])); nz_ = float(np.interp(sv, sl, nin[:, 1]))
        rr = r_ + nx_ * 0.002; zz = z_ + nz_ * 0.002
        lmat = mat_emit(f'M_H2_LineaLuz{i}', '#E6ECFF', 1.4)
        LIGHT_LINES.append(lmat)
        tube(f'H2_Encofrado{i}', [(rr * math.cos(2 * math.pi * k / 384), rr * math.sin(2 * math.pi * k / 384), zz) for k in range(384)], 0.005, 6).data.materials.append(lmat)
    # filas de puntitos (los pasantes del encofrado): abajo, a media bóveda y en el aro
    def dots(name, r_, z_, step):
        n = int(2 * math.pi * r_ / step)
        bm = bmesh.new()
        for k in range(n):
            th = 2 * math.pi * (k + 0.5) / n
            if math.sin(th) < -0.97 and z_ < 4.0:
                continue
            m = Matrix.Translation((r_ * math.cos(th), r_ * math.sin(th), z_))
            bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=0.016, matrix=m)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        link(bpy.data.objects.new(name, me)).data.materials.append(M['Punto'])
    for zt in (1.7, 4.4):
        sv = float(np.interp(zt, D[:, 1], sl)); r_ = float(np.interp(sv, sl, D[:, 0])) - 0.01
        dots(f'H2_Puntos{zt}', r_, zt, 0.42)
    dots('H2_PuntosAro', OCULUS_R - 0.012, APEX + RIM_H * 0.55, 0.38)
    annulus('H2_CirculoPiso', 5.2 - 0.008, 5.2 + 0.008, 0.002).data.materials.append(M['Encofrado'])
    if LINES:
        lm = mat_diffuse('M_H2_Linea', '#A39E96', 0.85)
        IC = interior_curve()
        prof_pts = [(r, z) for (r, z, m) in IC[14:]]                     # desde el piso, por el cove, hasta el óculo
        tg = np.gradient(np.array(prof_pts), axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
        nn = np.stack([-tg[:, 1], tg[:, 0]], 1)                         # hacia adentro del cuarto
        for k in range(N_MERID):
            th = 2 * math.pi * (k + 0.5) / N_MERID
            pts = [((r + nx * 0.004) * math.cos(th), (r + nx * 0.004) * math.sin(th), z + nz * 0.004)
                   for (r, z), (nx, nz) in zip(prof_pts, nn)]
            if abs(math.sin(th) + 1) < 0.02:
                continue
            tube(f'H2_Meridiano{k}', pts, 0.006, 6, closed=False).data.materials.append(lm)
        for i, r in enumerate(FLOOR_RINGS2):
            annulus(f'H2_AnilloPiso{i}', r - 0.006, r + 0.006, 0.003).data.materials.append(lm)
    # relleno: una esfera de luz que no se ve (en Unreal la luz va horneada en el material unlit, como el hall de hoy)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=5.0, location=(0, 0, 3.2))
    fill = bpy.context.active_object; fill.name = 'H2_RellenoInvisible'
    fill.data.materials.append(mat_emit('M_H2_Relleno', '#FFF9F2', 0.06))
    fill.visible_camera = False; fill.visible_shadow = False; fill.visible_glossy = False; fill.visible_transmission = False
    # cielo del óculo y haz
    zroof = APEX + RIM_H - 0.06                    # el cielo va DENTRO del aro: desde afuera lo tapa la pared negra
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=OCULUS_R + 0.01, fill_type='NGON', location=(0, 0, zroof))
    sky = bpy.context.active_object; sky.name = 'H2_Cielo'; sky.data.materials.append(M['Cielo'])
    sky.rotation_euler = (math.radians(180), 0, 0)
    bpy.ops.object.light_add(type='SPOT', location=(0, 0, zroof - 0.05))
    spot = bpy.context.active_object; spot.data.energy = 18000; spot.data.spot_size = math.radians(40); spot.data.spot_blend = 0.6
    spot.data.color = srgb('#FFF6EA'); spot.data.shadow_soft_size = 0.6
    bpy.ops.mesh.primitive_cone_add(vertices=128, radius1=2.1, radius2=OCULUS_R * 0.97, depth=APEX + RIM_H - 0.4, end_fill_type='NOTHING', location=(0, 0, (APEX + RIM_H + 0.4) / 2))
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
    al2 = nt.nodes.new('ShaderNodeMath'); al2.operation = 'MULTIPLY'; al2.inputs[1].default_value = 0.13; nt.links.new(al.outputs[0], al2.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#FFF8EE'), 1); em.inputs['Strength'].default_value = 2.2
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(al2.outputs[0], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    beam.visible_shadow = False
    beam.data.materials.append(vm)
    # suelo negro de afuera y una luz frontal tenue (solo la fachada la recibe: el edificio es negro)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.31))
    gnd = bpy.context.active_object; gnd.name = 'H2_SueloNegro'; gnd.data.materials.append(M['Negro'])
    L = bpy.data.lights.new('FRENTE', 'AREA'); L.shape = 'DISK'; L.size = 8.0; L.energy = 5200; L.color = srgb('#E8ECF5')
    lf = link(bpy.data.objects.new('FRENTE', L)); lf.location = (2.5, -26.0, 6.5); look_at(lf, (3.8, FAC_Y - FAC_T, DOOR_ZC))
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
        '1': ('afuera_lejos', 0.0, lambda: cam_at((0.0, -33.0, EYE), (2.6, -8.65, DOOR_ZC + 1.2), 30)),
        '2': ('afuera_cerca', 0.0, lambda: cam_at((0.0, -18.0, EYE), (2.9, -8.65, DOOR_ZC + 0.4), 26)),
        '3': ('puerta_abriendose', 0.55, lambda: cam_at((0.0, -16.5, EYE), (2.4, -8.65, DOOR_ZC + 0.2), 26)),
        '4': ('umbral', 1.0, lambda: cam_at((0.0, -11.2, EYE), (0.0, 0.0, 1.6), 24)),
        '5': ('adentro', 1.0, lambda: cam_at((0.0, -5.6, EYE), (0.0, 0.3, 2.3), 17)),
        '6': ('mirando_arriba', 1.0, lambda: cam_at((0.0, -4.5, EYE), (0.0, 0.8, 6.8), 15)),
        '7': ('hacia_la_puerta', 1.0, lambda: cam_at((0.8, 4.5, EYE), (0.0, -8.0, 2.0), 19)),
        '11': ('contrapicado', 1.0, lambda: cam_at((3.0, -5.2, 1.1), (-0.5, 1.8, 5.6), 15)),
        '12': ('base', 1.0, lambda: cam_at((0.9, -4.6, 2.2), (0.0, 0.2, 0.15), 30)),
        '8': ('corte_seccion', 1.0, None),
        '9': ('corte_axonometrica', 1.0, None),
        '10': ('volumen', 0.0, lambda: cam_at((-16.0, -30.0, 7.5), (2.2, -4.0, 2.6), 30)),
    }
    for k in VIEWS:
        if k not in views:
            continue
        nm, op, setup = views[k]
        door(op)
        cutobj = None
        if k in ('8', '9'):
            # corte: se quita la mitad de adelante de la cáscara (solo para entender el espacio)
            half = revolve('H2_MediaCascara', shell_profile(), NCOL, [M['Interior'], M['Piso'], M['Luz'], M['Negro'], M['Estanque'], M['Aro']], half=True)
            shell.hide_render = True; tun.hide_render = True
            box = half
            cut_targets = []
            for o in sc.objects:
                if o.name.startswith(('H2_Fachada', 'H2_Labio', 'H2_LineaLuz', 'H2_AroVano', 'H2_Hoja', 'H2_Titulo')):
                    o.hide_render = True
            if k == '8':
                cam.location = Vector((0.0, -40.0, 3.9)); cam.rotation_euler = (math.radians(90), 0, 0)
                cd.type = 'ORTHO'; cd.ortho_scale = 21.0
            else:
                cam_at((8.5, -10.0, 8.0), (0.0, 1.2, 2.2), 24)
        else:
            setup()
        if k == '10':
            w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#C9CDD3'), 1)
            gnd.data.materials[0] = mat_diffuse('M_H2_SueloMaqueta', '#B8B9B6', 0.9)
        sc.render.filepath = os.path.join(OUT, f'hall2_{"B_" if LINES else ""}{k}_{nm}.png')
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
        w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
        gnd.data.materials[0] = M['Negro']
        if k in ('8', '9'):
            cd.type = 'PERSP'
            bpy.data.objects.remove(box, do_unlink=True)
            shell.hide_render = False; tun.hide_render = False
            for o in sc.objects:
                if o.name.startswith(('H2_Fachada', 'H2_Labio', 'H2_LineaLuz', 'H2_AroVano', 'H2_Hoja', 'H2_Titulo')):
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
                y = -33.0 + 16.0 * sm_(t / 3.0) * 0.999
            elif t < 5.2:
                y = -17.0
            else:
                y = -17.0 + (17.0 - 5.0) * sm_((t - 5.2) / 5.8)
            door(sm_((t - 3.0) / 2.0))
            for i_, lm_ in enumerate(LIGHT_LINES):
                wv = sum(math.exp(-((t - t0_ - 0.09 * i_) / 0.22) ** 2) for t0_ in (6.2, 8.6))
                next(n for n in lm_.node_tree.nodes if n.type == 'EMISSION').inputs['Strength'].default_value = 1.0 + 6.0 * wv
            tgt_z = DOOR_ZC + 0.3 if y < -9.0 else 1.6 + 0.2 * sm_((y + 9.0) / 4.0)
            tx = 2.6 * (1 - sm_((t - 3.6) / 2.2))
            cam_at((0.0, y, EYE), (tx, y + 10.0, tgt_z), 24)
            sc.render.filepath = os.path.join(od, f'w_{fi:04d}.png'); bpy.ops.render.render(write_still=True)
        REPORT['walk_frames'] = nfr // step + 1
    door(0.0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'Hall2.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('H2_REPORT ' + json.dumps(REPORT))
