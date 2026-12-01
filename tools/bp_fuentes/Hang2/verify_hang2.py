# verify_hang2.py — re-import the package in a clean Blender (cm) and render it from the player: the stone colored ONLY
# from its UV channels, the buttons placed with the transforms of piezas.json (Unreal axes -> Blender), the entrance
# at several frames (stone animation + the buttons' bloom by formula).
#   blender -b --factory-startup -P verify_hang2.py -- <ParaImportar/Hang2> <out dir>
import bpy, sys, os, math, json, struct, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
D, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
os.makedirs(OUT, exist_ok=True)
REP = {}


def fbx_unit(path):
    b = open(path, 'rb').read(); i = b.find(b'UnitScaleFactor')
    j = b.find(b'D', i + 15, i + 120)
    while j > 0:
        v = struct.unpack('<d', b[j + 1:j + 9])[0]
        if 1e-4 < abs(v) < 1e4:
            return v
        j = b.find(b'D', j + 1, i + 160)


def back(p, k):
    if p <= 0:
        return 0.0
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q * q


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01; sc.unit_settings.length_unit = 'CENTIMETERS'
    PJ = json.load(open(os.path.join(D, 'piezas.json'), encoding='utf-8'))
    REP['unit'] = fbx_unit(os.path.join(D, 'SK_Hang2_SC.fbx'))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'SK_Hang2_SC.fbx'), use_anim=True)
    new = [o for o in bpy.data.objects if o not in before]
    rig = [o for o in new if o.type == 'ARMATURE'][0]
    mesh = [o for o in new if o.type == 'MESH'][0]
    me = mesh.data
    names = [l.name for l in me.uv_layers]; REP['uv'] = names
    n = len(me.loops)
    U = []
    REP['n_uv'] = len(me.uv_layers)
    for k in range(0, 4):
        a = np.zeros(n * 2, np.float32); me.uv_layers[k].data.foreach_get('uv', a); U.append(a.reshape(-1, 2))
    C0 = np.stack([U[0][:, 0], 1 - U[0][:, 1], U[1][:, 0]], 1); BTN = np.round(1 - U[1][:, 1]).astype(int)
    C1 = np.stack([U[2][:, 0], 1 - U[2][:, 1], U[3][:, 0]], 1)
    ca = me.color_attributes.new('FromUV', 'FLOAT_COLOR', 'CORNER')
    me.color_attributes.active_color = ca

    def stone_colors(bl):
        w = np.array([bl[k] if 0 <= k < len(bl) else 1.0 for k in BTN])[:, None]
        c = C0 + (C1 - C0) * w
        ca.data.foreach_set('color', np.concatenate([c, np.ones((n, 1))], 1).astype(np.float32).ravel())
    bb = np.array([mesh.matrix_world @ Vector(v) for v in mesh.bound_box]); REP['box'] = [round(float(x), 2) for x in (bb.max(0) - bb.min(0))]
    REP['actions'] = [x.name for x in bpy.data.actions]
    # the buttons, placed (Unreal axes -> Blender: (x, -y, z))
    UB = lambda v: Vector((v[0], -v[1], v[2]))
    btns = []
    for bi in PJ['botones']:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(D, bi['asset'] + '.fbx'))
        ob = [o for o in bpy.data.objects if o not in before and o.type == 'MESH'][0]
        ob.rotation_mode = 'QUATERNION'
        Z = UB(bi['eje_Z']).normalized(); X = UB(bi['eje_X']).normalized(); Y = Z.cross(X)
        C = UB(bi['centro_esfera_cm'])
        Mt = Matrix(((X.x, Y.x, Z.x, C.x), (X.y, Y.y, Z.y, C.y), (X.z, Y.z, Z.z, C.z), (0, 0, 0, 1)))
        ob.matrix_world = Mt
        col = bi['color_reposo']
        m2 = ob.data
        c2 = m2.color_attributes.new('FromUV', 'FLOAT_COLOR', 'POINT')
        c2.data.foreach_set('color', np.tile(np.array([*col, 1], np.float32), len(m2.vertices)))
        m2.color_attributes.active_color = c2
        btns.append((ob, bi, Mt))
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'VERTEX'
    sc.display.shading.show_backface_culling = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    if sc.world is None:
        sc.world = bpy.data.worlds.new('W')
    sc.world.color = (0.012, 0.013, 0.016)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(38); cam.data.clip_start = 0.5; cam.data.clip_end = 1000
    tgt = Vector((0, 0, 8))

    def shot(name, pos):
        cam.location = Vector(pos); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True)
    act = [x for x in bpy.data.actions if 'Armado' in x.name and 'Desarmado' not in x.name][0]
    rig.animation_data_create(); rig.animation_data.action = act
    fps = 60

    def at_time(t):
        sc.frame_set(min(int(round(t * fps)), int(act.frame_range[1])))
        bl = []
        for ob, bi, Mt in btns:
            w = bi['brote_s']; p = min(1, max(0, (t - w[0]) / (w[1] - w[0])))
            s = max(back(p, 1.6), 1e-4)
            ob.matrix_world = Mt @ Matrix.Scale(s, 4)
            bl.append(min(1.0, p * 3))
        stone_colors(bl)
    player = (0, -58.5, 82.9)
    for t in (0.3, 0.6, 0.9, 1.5, 1.9, 3.0):
        at_time(t); shot(f'v_entrada_{t:.1f}', player)
    at_time(3.0)
    shot('v_lado', (0, -95, 14))
    shot('v_34', (-55, -60, 45))
    REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
print('REPORT', json.dumps(REP, ensure_ascii=False)[:2000])
