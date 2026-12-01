# base_study.py — la BASE central del Hall, a partir de la foto de Beltrán (plato con disco inclinado).
# Lectura de la foto: losa ovalada con canto vertical parejo; un DISCO plano ovalado, INCLINADO en diagonal (alto a la
# izquierda/atrás, bajo a la derecha), corrido hacia atrás (atrás casi al ras del borde); entre los dos, una superficie que
# GIRA ("espiral paramétrico entre dos formas orgánicas"): a la izquierda el borde es plano y bajo y el disco queda alto
# (acantilado con hondonada en sombra); adelante una rampa ancha; a la derecha el borde CRECE y queda más alto que el disco
# (cuchara cóncava honda); atrás al ras.
# Unidades: radio del plato = 1 (se escala en el Hall). Uso: blender -b -P base_study.py -- <dir> <muestras> [json params]
import bpy, bmesh, os, sys, json, math, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; SAMPLES = int(argv[1]) if len(argv) > 1 else 64
P = dict(
    ax=1.0, by=0.93,            # óvalo del plato
    band=0.034,                 # canto vertical del plato
    lip_l=0.000, lip_r=0.060,   # cuánto sube la cresta del borde sobre el canto: izquierda (plana) → derecha (crece)
    dcx=-0.03, dcy=0.17,        # centro del disco (corrido atrás)
    dra=0.57, drb=0.50,         # radios del disco
    dz=0.070, gx=-0.040, gy=0.030,   # altura del disco en su centro e inclinación (alto a la izquierda y atrás)
    step_l=0.030,               # acantilado del disco sobre la hondonada (máximo a la izquierda-adelante)
    dip_r=0.050, dip_f=0.012, dip_l=0.020,   # hondura del valle: derecha (cuchara), adelante, izquierda
    lipw=0.055,                 # ancho del labio exterior redondeado
)
if len(argv) > 2:
    P.update(json.loads(argv[2]))
R = {}


def sm(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


KEYS = {   # parámetros del corte en 4 direcciones del plato; entre ellas se interpola de forma periódica (la "espiral")
    #           z cresta, q cresta, z valle, q valle, escalón
    'derecha':  (0.215, 0.30, 0.020, 0.10, 0.000),
    'adelante': (0.100, 0.60, 0.045, 0.22, 0.015),
    'izquierda': (None, 0.66, 0.012, 0.36, 0.085),
    'atras':    (None, 0.60, None, 0.30, 0.000),
}
KEY_TH = {'derecha': 0.40, 'adelante': -math.pi / 2, 'izquierda': math.pi, 'atras': math.pi / 2 + 0.25}


def keyw(th, kappa=2.2):
    w = {k: math.exp(kappa * math.cos(th - t)) for k, t in KEY_TH.items()}
    sw = sum(w.values()); return {k: v / sw for k, v in w.items()}


def cosi(a, b, t):
    return a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, t))))


def build(nth=400, nu=48):
    ca = np.array((P['dcx'], P['dcy']))
    T_ = np.linspace(0, 2 * np.pi, 8192, endpoint=False)
    ox = P['ax'] * np.cos(T_); oy = P['by'] * np.sin(T_) * (1 + 0.04 * np.cos(T_))
    ang = np.arctan2(oy - ca[1], ox - ca[0]); dist = np.hypot(ox - ca[0], oy - ca[1])
    o = np.argsort(ang); ang, dist = ang[o], dist[o]
    ZE = P['band']                                              # el canto exterior: delgado y PAREJO

    def disc_r(phi):
        c, s = math.cos(phi), math.sin(phi)
        return 1.0 / math.sqrt((c / P['dra']) ** 2 + (s / P['drb']) ** 2)

    def disc_z(x, y):
        return P['dz'] + P['gx'] * (x - ca[0]) + P['gy'] * (y - ca[1])

    rows = []
    for j in range(nth):
        phi = -np.pi + 2 * np.pi * j / nth
        c, s = math.cos(phi), math.sin(phi)
        rd = disc_r(phi); Ro = float(np.interp(phi, ang, dist, period=2 * np.pi))
        th = math.atan2(ca[1] + Ro * s, ca[0] + Ro * c)
        w = keyw(th)
        xd, yd = ca[0] + rd * c, ca[1] + rd * s
        zd_edge = disc_z(xd, yd)
        step = sum(w[k] * KEYS[k][4] for k in w)
        z_in = zd_edge - 0.006 - step
        # cresta y valle (None = "al ras": se toma la recta entre el disco y el canto)
        zc = sum(w[k] * (KEYS[k][0] if KEYS[k][0] is not None else (ZE if k == 'izquierda' else max(ZE, z_in * 0.6 + ZE * 0.4))) for k in w)
        qc = sum(w[k] * KEYS[k][1] for k in w)
        zv = sum(w[k] * (KEYS[k][2] if KEYS[k][2] is not None else (z_in + zc) / 2) for k in w)
        qv = sum(w[k] * KEYS[k][3] for k in w)
        zv = min(zv, z_in, zc)
        pts = []
        for q in np.linspace(0, 1, 12):                           # el disco plano (inclinado)
            rr = (rd - 0.006) * q
            pts.append((ca[0] + rr * c, ca[1] + rr * s, disc_z(ca[0] + rr * c, ca[1] + rr * s)))
        for a_ in np.linspace(90, 0, 4)[1:]:                     # canto del disco (radio 6 mm)
            ra = math.radians(a_); rr = rd - 0.006 + 0.006 * math.cos(ra)
            pts.append((ca[0] + rr * c, ca[1] + rr * s, zd_edge - 0.006 + 0.006 * math.sin(ra)))
        r_out = Ro - P['lipw']; span = max(0.03, r_out - rd)
        for q in np.linspace(0, 1, nu)[1:]:                       # disco → valle → cresta → pendiente → canto
            if q <= qv:
                z = cosi(z_in, zv, q / qv)
            elif q <= qc:
                z = cosi(zv, zc, (q - qv) / (qc - qv))
            else:
                z = cosi(zc, ZE, (q - qc) / (1 - qc))
            rr = rd + span * q
            pts.append((ca[0] + rr * c, ca[1] + rr * s, z))
        for a_ in np.linspace(90, 0, 7)[1:]:                     # labio exterior redondeado (cuarto de círculo)
            ra = math.radians(a_)
            rr = r_out + P['lipw'] * math.cos(ra)
            pts.append((ca[0] + rr * c, ca[1] + rr * s, ZE - P['lipw'] * 0.45 + P['lipw'] * 0.45 * math.sin(ra)))
        zb = pts[-1][2]
        for zz in np.linspace(zb, 0.004, 4)[1:]:                 # canto vertical hasta el piso
            pts.append((ca[0] + Ro * c, ca[1] + Ro * s, zz))
        pts.append((ca[0] + (Ro - 0.01) * c, ca[1] + (Ro - 0.01) * s, 0.0))
        rows.append(pts)
    nr = len(rows[0])
    verts = [v for row in rows for v in row]
    faces = []
    for j in range(nth):
        j2 = (j + 1) % nth
        for i in range(nr - 1):
            faces.append((j * nr + i, j2 * nr + i, j2 * nr + i + 1, j * nr + i + 1))
    cb = len(verts); verts.append((ca[0], ca[1], 0.0))
    for j in range(nth):
        j2 = (j + 1) % nth
        faces.append((j * nr + nr - 1, j2 * nr + nr - 1, cb))
    me = bpy.data.meshes.new('Base'); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new('Base', me); bpy.context.scene.collection.objects.link(ob)
    return ob


def look_at(ob, t):
    ob.rotation_euler = (Vector(t) - ob.location).to_track_quat('-Z', 'Y').to_euler()


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException:
        pass
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 750, 484
    sc.view_settings.view_transform = 'AgX'
    ob = build()
    m = bpy.data.materials.new('M'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.40, 0.37, 0.34, 1); b.inputs['Roughness'].default_value = 0.9
    ob.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -0.0005))
    fl = bpy.context.active_object
    fm = bpy.data.materials.new('F'); fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.16, 0.08, 1)
    fl.data.materials.append(fm)
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.18, 0.18, 0.18, 1)
    L = bpy.data.lights.new('K', 'AREA'); L.size = 2.0; L.energy = 420
    lk = bpy.data.objects.new('K', L); sc.collection.objects.link(lk); lk.location = (1.9, 2.2, 2.6); look_at(lk, (0, 0, 0))
    L2 = bpy.data.lights.new('F2', 'AREA'); L2.size = 4.0; L2.energy = 45
    l2 = bpy.data.objects.new('F2', L2); sc.collection.objects.link(l2); l2.location = (-1.5, -2.0, 1.5); look_at(l2, (0, 0, 0))
    cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
    views = {'foto': ((0.0, -3.35, 1.30), (0.0, 0.05, 0.0), 55), 'arriba': ((0.0, 0.0, 4.2), (0.0, 0.0, 0.0), 50),
             'derecha': ((3.2, -0.6, 0.9), (0.0, 0.0, 0.03), 55), 'izquierda': ((-3.2, -0.6, 0.9), (0.0, 0.0, 0.03), 55)}
    for k, (loc, tg, lens) in views.items():
        cam.location = Vector(loc); look_at(cam, tg); cd.lens = lens
        if k == 'arriba':
            cam.rotation_euler = (0, 0, 0)
        sc.render.filepath = os.path.join(OUT, f'base_{k}.png'); bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'base_study.blend'))
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('BS_REPORT ' + json.dumps(R))
