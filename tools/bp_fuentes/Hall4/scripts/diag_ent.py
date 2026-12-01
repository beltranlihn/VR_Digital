# diag_ent.py — close-ups of SM_Hall4_Entrada_SC (re-imported, one-sided, flat UV colors) from Beltrán's viewpoints:
# the door ring's top-left, the rim near the door end, the front. Black world (like Unreal's void).
#   blender -b --factory-startup -P diag_ent.py -- <Hall4 dir> <out dir> <tag> [W H]
import bpy, sys, os, math, json, traceback
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
DH, OUT, TAG = os.path.abspath(argv[0]), os.path.abspath(argv[1]), argv[2]
RW, RH = (int(argv[3]), int(argv[4])) if len(argv) > 4 else (1400, 1000)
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
    obs = []
    for f in ('SM_Hall4_Entrada_SC', 'SM_Hall4_Exterior_SC', 'SM_Hall4_SueloLuz_SC'):
        p = os.path.join(DH, f + '.fbx')
        if os.path.exists(p):
            obs += imp(p)
    for ob in obs:
        uv_to_color(ob)
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'VERTEX'
    sc.display.shading.show_backface_culling = True
    sc.display_settings.display_device = 'sRGB'; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = RW, RH
    sc.display.render_aa = '8'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('W')
    sc.world.color = (0.0, 0.0, 0.0)
    sc.display.shading.background_type = 'WORLD'
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = 1; cam.data.clip_end = 20000
    zF, cy, Rp, L = 10.22, 1.8, 1.62, 8.0

    def shot(name, pos, tgt, fov):
        cam.data.angle = math.radians(fov)
        cam.location = Vector(B(pos)); d = Vector(B(tgt)) - cam.location
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, TAG + '_' + name + '.png')
        bpy.ops.render.render(write_still=True)
    a = math.radians(125)
    shot('aro_arriba_izq', [0.6, 1.3, zF + 2.2], [Rp * math.cos(a), cy + Rp * math.sin(a), zF], 34)
    shot('canto_arriba', [-1.2, cy + Rp + 1.0, zF + 1.4], [0.3, cy + Rp, zF - 0.05], 36)
    shot('frente', [0.0, cy, zF + 6.5], [0.0, cy, zF], 32)
    shot('canto_abajo', [1.0, 0.6, zF + 1.6], [-0.6, cy - Rp * 0.9, zF - 0.05], 36)
    shot('lado_izq', [-3.0, 1.6, zF + 2.0], [-Rp, cy, zF - 0.3], 30)
    shot('general', [L * 0.35, 1.65, zF + 9], [L * 0.42, cy, zF], 45)
    REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
print('REPORT', json.dumps(REP)[:3000])
