# verify_hall3.py — the test of the package: the FBX files RE-IMPORTED in a clean Blender (scene in cm), their unit
# header, their sizes, and renders whose color comes ONLY from the UV channels (exactly what the Unreal material reads).
#   blender -b --factory-startup -P verify_hall3.py -- <ParaImportar/Hall3> <ParaImportar/Portal2> <out dir>
import bpy, sys, os, math, json, struct, traceback
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
DH, DP, OUT = [os.path.abspath(a) for a in argv[:3]]
os.makedirs(OUT, exist_ok=True)
REP = {}


def fbx_unit(path):
    b = open(path, 'rb').read()
    i = b.find(b'UnitScaleFactor')
    if i < 0:
        return None
    j = b.find(b'D', i + 15, i + 120)
    while j > 0:
        try:
            v = struct.unpack('<d', b[j + 1:j + 9])[0]
            if 1e-4 < abs(v) < 1e4:
                return v
        except Exception:
            pass
        j = b.find(b'D', j + 1, i + 160)
    return None


def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_custom_normals=True, use_anim=True)
    return [o for o in bpy.data.objects if o not in before]


def uv_to_color(ob):
    """the color the Unreal material reads: R = UV1.x, G = 1 - UV1.y(blender), B = UV2.x"""
    me = ob.data
    names = [l.name for l in me.uv_layers]
    L1 = [l for l in me.uv_layers if l.name == 'Color_RG'][0]; L2 = [l for l in me.uv_layers if l.name.startswith('Color_B')][0]
    if names.index(L1.name) != 1 or names.index(L2.name) != 2:
        REP.setdefault('channel_order_error', []).append(ob.name)
    n = len(me.loops)
    a = np.zeros(n * 2, np.float32); L1.data.foreach_get('uv', a); a = a.reshape(-1, 2)
    b = np.zeros(n * 2, np.float32); L2.data.foreach_get('uv', b); b = b.reshape(-1, 2)
    col = np.stack([a[:, 0], 1 - a[:, 1], b[:, 0], np.ones(n)], 1).astype(np.float32)
    ca = me.color_attributes.new('FromUV', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', np.clip(col, 0, 8).ravel())
    me.color_attributes.active_color = ca
    return names


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01; sc.unit_settings.length_unit = 'CENTIMETERS'
    objs = {}
    for d, nm in [(DH, 'SM_Hall3_Exterior_SC'), (DH, 'SM_Hall3_Sala_SC'), (DH, 'SM_Hall3_Base_SC'), (DH, 'SM_Hall3_Entrada_SC'), (DH, 'SM_Hall3_SueloLuz_SC'),
                  (DH, 'SM_Hall3_Hoja_SC'), (DP, 'SK_Portal2_SC')]:
        path = os.path.join(d, nm + '.fbx')
        REP.setdefault('fbx_unit_cm', {})[nm] = fbx_unit(path)
        new = imp(path)
        meshes = [o for o in new if o.type == 'MESH']
        for m in meshes:
            REP.setdefault('uv_layers', {})[nm] = uv_to_color(m)
            bb = np.array([m.matrix_world @ Vector(v) for v in m.bound_box])
            REP.setdefault('box_units', {})[nm] = [round(float(x), 1) for x in (bb.max(0) - bb.min(0))]
        objs[nm] = new
    # the leaf at its place, the portal at its place (as the LEEME says)
    for o in objs['SM_Hall3_Hoja_SC']:
        o.location = (0, -810, 210)
    rig = [o for o in objs['SK_Portal2_SC'] if o.type == 'ARMATURE'][0]
    hold = bpy.data.objects.new('PortalPlace', None); sc.collection.objects.link(hold); hold.location = (0, 440, 145)
    for o in objs['SK_Portal2_SC']:
        if o.parent is None:
            o.parent = hold                                    # the armature's own action keys its object transform
    acts = sorted([a.name for a in bpy.data.actions])
    REP['actions'] = acts
    # render setup: flat vertex color = unlit
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'VERTEX'
    sc.display.shading.show_backface_culling = True                 # like Unreal (one-sided)
    sc.display_settings.display_device = 'sRGB'; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    if sc.world is None:
        sc.world = bpy.data.worlds.new('W')
    sc.world.color = (0.0018, 0.0021, 0.003)
    sc.display.shading.background_type = 'WORLD'
    sc.render.film_transparent = False
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens_unit = 'FOV'; cam.data.angle = math.radians(80) * 1.6 / math.hypot(1.6, 1.0) * 1.0
    cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(80)
    cam.data.clip_start = 2; cam.data.clip_end = 20000

    def shot(name, pos, tgt):
        cam.location = Vector(pos)
        d = Vector(tgt) - Vector(pos)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, name + '.png')
        bpy.ops.render.render(write_still=True)
    # the portal assembled (last frame of the assembly)
    rig.animation_data_create()
    arm = [a for a in bpy.data.actions if 'Armado' in a.name and 'Desarmado' not in a.name]
    if arm:
        rig.animation_data.action = arm[0]
        fr = arm[0].frame_range
        sc.frame_set(int(fr[1]))
    shot('v_sentado', (0, -260, 120), (0, 440, 145))
    shot('v_general', (430, -430, 300), (-50, 200, 60))
    shot('v_arriba', (0, -260, 120), (0, -200, 900))
    shot('v_afuera', (-160, -1560, 160), (324, -840, 200))
    shot('v_afuera_34', (1040, -1400, 125), (180, -820, 210))
    shot('v_portal', (60, 120, 160), (0, 440, 145))
    shot('v_umbral', (0, -1080, 155), (0, 0, 150))
    if arm:
        sc.frame_set(int(arm[0].frame_range[1] * 0.45))
        shot('v_portal_armandose', (60, 120, 160), (0, 440, 145))
    REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
print('REPORT', json.dumps(REP, ensure_ascii=False)[:3000])
