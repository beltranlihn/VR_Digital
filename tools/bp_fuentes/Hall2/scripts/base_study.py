# base_study.py — estudio de la BASE central del Hall contra la foto de Beltrán (plato con disco inclinado).
# La geometría vive en base_param.py (la misma que usa gen_hall2.py); acá solo se renderiza para comparar con la foto.
# Uso: blender -b -P base_study.py -- <dir> <muestras> [json params]
#   params de geometría (ver base_param.DEFAULT) + "keys": {"180": {"dv": 0.05}} + los de render de abajo.
import bpy, bmesh, os, sys, json, math, traceback
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base_param

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; SAMPLES = int(argv[1]) if len(argv) > 1 else 64
P = dict(
    roll=0.0,                   # giro de la cámara "foto"
    shift_y=0.021,              # encuadre de la cámara "foto" para calzar con la foto
    lens=42.5,
    key=(2.4, 2.0, 1.7), key_e=800, key_size=1.6, world=0.025,   # luz desde atrás a la derecha, como en la foto
    look='AgX - Medium High Contrast',
    floor=(0.22, 0.08, 0.025),  # piso de la comparación (madera de la foto); para mostrar: gris oscuro neutro
    turn=0,                     # >0: además, una vuelta de cámara de N cuadros en <dir>/turn/
    keys=None,
)
if len(argv) > 2:
    P.update(json.loads(argv[2]))
R = {}


def build(nth=400, nu=48):
    verts, faces, info = base_param.base_geometry(P, P.get('keys'), nth, nu)
    R['info'] = info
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
