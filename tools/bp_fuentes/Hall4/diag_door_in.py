# diag_door_in.py — the door seen from INSIDE (front, top, sides, bottom): the ring around the door must land on the
# bench's seat joint, nothing of the black exterior may show (counted like diag_ext.py).
#   blender -b --factory-startup -P diag_door_in.py -- <Hall4 dir> <out dir> <tag>
import bpy, sys, os, math, json, traceback
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
DH, OUT, TAG = os.path.abspath(argv[0]), os.path.abspath(argv[1]), argv[2]
os.makedirs(OUT, exist_ok=True)
REP = {}
B = lambda p: (p[0] * 100, -p[2] * 100, p[1] * 100)


def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_custom_normals=True)
    return [o for o in bpy.data.objects if o not in before and o.type == 'MESH']


def uv_to_color(ob):
    me = ob.data
    L1 = [l for l in me.uv_layers if l.name == 'Color_RG'][0]; L2 = [l for l in me.uv_layers if l.name.startswith('Color_B')][0]
    n = len(me.loops)
    a = np.zeros(n * 2, np.float32); L1.data.foreach_get('uv', a); a = a.reshape(-1, 2)
    b = np.zeros(n * 2, np.float32); L2.data.foreach_get('uv', b); b = b.reshape(-1, 2)
    col = np.stack([a[:, 0], 1 - a[:, 1], b[:, 0], np.ones(n)], 1).astype(np.float32)
    ca = me.color_attributes.new('FromUV', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.clip(col, 0, 8).ravel())
    me.color_attributes.active_color = ca


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01
    sala = imp(os.path.join(DH, 'SM_Hall4_Sala_SC.fbx'))[0]
    ext = imp(os.path.join(DH, 'SM_Hall4_Exterior_SC.fbx'))[0]
    leaf = imp(os.path.join(DH, 'SM_Hall4_Hoja_SC.fbx'))[0]
    for ob in (sala, ext, leaf):
        uv_to_color(ob)
    leaf.location = Vector(B([0, 1.8, 9.35 + 0.6]))
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'VERTEX'
    sc.display.shading.show_backface_culling = True
    sc.display_settings.display_device = 'sRGB'; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
    sc.display.render_aa = '8'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('W')
    sc.world.color = (1.0, 0.0, 0.6)
    sc.display.shading.background_type = 'WORLD'
    sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = 1; cam.data.clip_end = 20000
    R = 9.35
    views = []
    views.append(('in_frente', [0.0, 1.7, R - 4.5], [0.0, 1.8, R], 44))
    views.append(('in_arriba', [0.4, 1.9, R - 2.2], [0.0, 3.2, R - 0.05], 36))
    views.append(('in_izq', [1.6, 1.6, R - 2.4], [-1.45, 1.8, R - 0.1], 34))
    views.append(('in_der', [-1.6, 1.6, R - 2.4], [1.45, 1.8, R - 0.1], 34))
    views.append(('in_abajo', [0.6, 1.2, R - 2.0], [0.0, 0.45, R - 0.1], 36))
    def render(name):
        sc.render.filepath = os.path.join(OUT, name + '.png')
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath)
        px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[..., :3]
        bpy.data.images.remove(im)
        return px

    res = {}
    for name, pos, tgt, fov in views:
        cam.data.angle = math.radians(fov)
        cam.location = Vector(B(pos)); d = Vector(B(tgt)) - cam.location
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        ext.hide_render = False
        A = render(TAG + '_' + name)
        ext.hide_render = True
        Bn = render(TAG + '_' + name + '_noext')
        diff = np.abs(A - Bn).max(-1) > 0.02
        mag = (A[..., 0] > 0.9) & (A[..., 1] < 0.1) & (A[..., 2] > 0.5)
        res[name] = dict(ext_visible=int(diff.sum()), magenta=int(mag.sum()))
        if not diff.any():
            os.remove(os.path.join(OUT, TAG + '_' + name + '_noext.png'))
    REP['views'] = res
    REP['ext_visible_total'] = int(sum(v['ext_visible'] for v in res.values()))
    REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
print('REPORT', json.dumps(REP)[:6000])
