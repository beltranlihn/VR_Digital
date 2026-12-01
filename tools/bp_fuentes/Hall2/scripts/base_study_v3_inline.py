# base_study.py — la BASE central del Hall, a partir de la foto de Beltrán (plato con disco inclinado).
# Lectura de la foto MEDIDA con grilla (2026-11-22, v3):
#  · el disco está CENTRADO en el plato (no corrido): parecía corrido por la perspectiva y su altura;
#  · el disco está INCLINADO hacia quien mira: bajo adelante (~0,12), alto atrás (~0,19) → "en diagonal";
#  · el canto del plato es grueso (~0,085 del radio) y parejo;
#  · alrededor del disco, dos huecos opuestos como un yin-yang ("espiral paramétrico entre dos formas orgánicas"):
#      izquierda/adelante-izquierda: el borde es una repisa PLANA y baja; bajo el canto vivo del disco cae un hueco hondo;
#      derecha/atrás-derecha: el borde CRECE hasta una cresta a la altura del disco, con una cuchara cóncava entre los dos;
#      adelante-derecha y atrás-izquierda: transiciones suaves.
# Unidades: radio del plato = 1 (se escala en el Hall). Uso: blender -b -P base_study.py -- <dir> <muestras> [json params]
import bpy, bmesh, os, sys, json, math, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; SAMPLES = int(argv[1]) if len(argv) > 1 else 64
P = dict(
    ax=1.0, by=0.93,            # óvalo del plato
    band=0.085,                 # canto vertical del plato (grueso y parejo)
    lipw=0.014,                 # radio del redondeo arriba del canto exterior (chico: el canto se lee recto)
    dcx=-0.015, dcy=-0.02,      # centro del disco: centrado
    dra=0.567, drb=0.565,       # radios del disco
    dz=0.150, gx=-0.100, gy=0.020,   # inclinado: alto a la izquierda, bajo a la derecha (opuesto al borde)   # altura del disco en su centro e inclinación (bajo adelante, alto atrás)
    kappa=4.0,                  # qué tan localizadas son las 6 direcciones (más = transiciones más cortas)
    roll=0.0,                   # giro de la cámara "foto" (la foto está un poco girada)
    shift_y=0.021,              # encuadre de la cámara "foto" para calzar con la foto
    lens=42.5,
    key=(2.4, 2.0, 1.7), key_e=800, key_size=1.6, world=0.025,   # luz desde atrás a la derecha, como en la foto
    look='AgX - Medium High Contrast',
    floor=(0.22, 0.08, 0.025),  # piso de la comparación (madera de la foto); para mostrar: gris oscuro neutro
    turn=0,                     # >0: además, una vuelta de cámara de N cuadros en <dir>/turn/
    keys=None,                  # (opcional) reemplaza valores de KEYS: {"180": {"dv": 0.05}, ...}
)
if len(argv) > 2:
    P.update(json.loads(argv[2]))
R = {}


def sm(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


# El corte en 6 direcciones del plato (ángulo desde el centro, 0 = derecha, 90 = atrás, 180 = izquierda, 270 = adelante).
# Entre ellas se interpola de forma periódica: eso es la "espiral".
#   zc = altura de la cresta del borde · qc = dónde está (0 = canto del disco, 1 = labio exterior)
#   dv = hondura del valle bajo lo más bajo entre disco y cresta · qv = dónde está
#   step = caída vertical bajo el canto del disco · rnd = radio del canto del disco · pw = qué tan a pique cae del disco
KEYS = {
    0:   dict(zc=0.190, qc=0.50, dv=0.050, qv=0.12, step=0.000, rnd=0.040, pw=1.6),   # derecha: cresta alta + cuchara
    60:  dict(zc=0.180, qc=0.50, dv=0.050, qv=0.14, step=0.002, rnd=0.030, pw=1.6),   # atrás-derecha: cuchara
    120: dict(zc=0.120, qc=0.50, dv=0.000, qv=0.25, step=0.020, rnd=0.006, pw=2.0),   # atrás-izquierda: el disco sobre el borde
    180: dict(zc=0.090, qc=0.90, dv=0.070, qv=0.30, step=0.030, rnd=0.004, pw=2.4),   # izquierda: repisa baja + hueco largo
    240: dict(zc=0.088, qc=0.92, dv=0.055, qv=0.30, step=0.022, rnd=0.005, pw=2.4),   # adelante-izquierda: hueco
    300: dict(zc=0.088, qc=0.90, dv=0.000, qv=0.30, step=0.000, rnd=0.025, pw=2.0),   # adelante-derecha: suave, sin surco
}
if P.get('keys'):
    for k_, v_ in P['keys'].items():
        KEYS[int(k_)].update(v_)


def keyw(th):
    w = {k: math.exp(P['kappa'] * math.cos(th - math.radians(k))) for k in KEYS}
    sw = sum(w.values()); return {k: v / sw for k, v in w.items()}


def blend(w, name):
    return sum(w[k] * KEYS[k][name] for k in w)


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
    U = np.linspace(0, 1, nu)[1:] ** 1.6                          # más densidad junto al disco (allí cae a pique)
    for j in range(nth):
        phi = -np.pi + 2 * np.pi * j / nth
        c, s = math.cos(phi), math.sin(phi)
        rd = disc_r(phi); Ro = float(np.interp(phi, ang, dist, period=2 * np.pi))
        th = math.atan2(ca[1] + Ro * s, ca[0] + Ro * c)
        w = keyw(th)
        K = {n: blend(w, n) for n in ('zc', 'qc', 'dv', 'qv', 'step', 'rnd', 'pw')}
        xd, yd = ca[0] + rd * c, ca[1] + rd * s
        zd_edge = disc_z(xd, yd)
        rnd = K['rnd']
        z_in = zd_edge - rnd - K['step']
        zc = K['zc']
        zv = min(z_in, zc) - K['dv']
        qv, qc = K['qv'], max(K['qc'], K['qv'] + 0.05)
        pts = []
        for q in np.linspace(0, 1, 12):                           # el disco plano (inclinado)
            rr = (rd - rnd) * q
            pts.append((ca[0] + rr * c, ca[1] + rr * s, disc_z(ca[0] + rr * c, ca[1] + rr * s)))
        for a_ in np.linspace(90, 0, 5)[1:]:                     # canto del disco (cuarto de círculo)
            ra = math.radians(a_); rr = rd - rnd + rnd * math.cos(ra)
            pts.append((ca[0] + rr * c, ca[1] + rr * s, zd_edge - rnd + rnd * math.sin(ra)))
        r_out = Ro - P['lipw']; span = max(0.03, r_out - rd)
        for q in U:                                               # disco → valle → cresta → pendiente → labio
            if q <= qv:
                t = q / qv; z = zv + (z_in - zv) * (1 - t) ** K['pw']   # cae a pique y se aplana (cóncavo)
            elif q <= qc:
                z = cosi(zv, zc, (q - qv) / (qc - qv))
            else:
                z = cosi(zc, ZE, (q - qc) / (1 - qc))
            rr = rd + span * q
            pts.append((ca[0] + rr * c, ca[1] + rr * s, z))
        for a_ in np.linspace(90, 0, 7)[1:]:                     # labio exterior redondeado (cuarto de círculo)
            ra = math.radians(a_)
            rr = r_out + P['lipw'] * math.cos(ra)
            pts.append((ca[0] + rr * c, ca[1] + rr * s, ZE - P['lipw'] + P['lipw'] * math.sin(ra)))  # (sigue el canto recto)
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
    try:
        sc.view_settings.look = P['look']
    except BaseException:
        pass
    ob = build()
    m = bpy.data.materials.new('M'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.40, 0.37, 0.34, 1); b.inputs['Roughness'].default_value = 0.9
    ob.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -0.0005))
    fl = bpy.context.active_object
    fm = bpy.data.materials.new('F'); fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*P['floor'], 1)
    fl.data.materials.append(fm)
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (P['world'],) * 3 + (1,)
    L = bpy.data.lights.new('K', 'AREA'); L.size = P['key_size']; L.energy = P['key_e']   # como en la foto: luz desde la derecha
    lk = bpy.data.objects.new('K', L); sc.collection.objects.link(lk); lk.location = tuple(P['key']); look_at(lk, (0, 0, 0))
    L2 = bpy.data.lights.new('F2', 'AREA'); L2.size = 4.0; L2.energy = 45
    l2 = bpy.data.objects.new('F2', L2); sc.collection.objects.link(l2); l2.location = (-1.5, -2.0, 1.5); look_at(l2, (0, 0, 0))
    cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
    views = {'foto': ((0.0, -3.32, 1.375), (0.0, 0.0, 0.0), P['lens']), 'arriba': ((0.0, 0.0, 4.2), (0.0, 0.0, 0.0), 50),
             'derecha': ((3.2, -0.6, 0.9), (0.0, 0.0, 0.03), 55), 'izquierda': ((-3.2, -0.6, 0.9), (0.0, 0.0, 0.03), 55)}
    for k, (loc, tg, lens) in views.items():
        cam.location = Vector(loc); look_at(cam, tg); cd.lens = lens
        cd.shift_y = P['shift_y'] if k == 'foto' else 0.0
        if k == 'arriba':
            cam.rotation_euler = (0, 0, 0)
        if k == 'foto' and P['roll']:
            cam.rotation_euler.rotate_axis('Z', math.radians(P['roll']))
        sc.render.filepath = os.path.join(OUT, f'base_{k}.png'); bpy.ops.render.render(write_still=True)
    if P['turn']:
        cd.lens = 50; cd.shift_y = 0.0
        sc.cycles.samples = min(SAMPLES, 48)
        for f in range(P['turn']):
            a_ = -math.pi / 2 + 2 * math.pi * f / P['turn']
            cam.location = Vector((3.5 * math.cos(a_), 3.5 * math.sin(a_), 1.55)); look_at(cam, (0, 0, 0.02))
            sc.render.filepath = os.path.join(OUT, 'turn', f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'base_study.blend'))
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('BS_REPORT ' + json.dumps(R))
