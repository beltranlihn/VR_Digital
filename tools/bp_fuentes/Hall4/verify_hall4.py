# verify_hall3.py — the test of the package: the FBX files RE-IMPORTED in a clean Blender (scene in cm), their unit
# header, their sizes, and renders whose color comes ONLY from the UV channels (exactly what the Unreal material reads).
#   blender -b --factory-startup -P verify_hall3.py -- <ParaImportar/Hall4> <ParaImportar/Portal3> <out dir>
import bpy, sys, os, math, json, struct, traceback
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
DH, DP, OUT = [os.path.abspath(a) for a in argv[:3]]
EX = json.load(open(argv[3], encoding='utf-8')); PL = EX['place']; EF = EX['entFrame']; PH = EX['P']
B = lambda p: (p[0] * 100, -p[2] * 100, p[1] * 100)          # lab m -> Blender cm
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
    for d, nm in [(DH, 'SM_Hall4_Exterior_SC'), (DH, 'SM_Hall4_Sala_SC'), (DH, 'SK_Hall4_Base_SC'), (DH, 'SM_Hall4_Entrada_SC'), (DH, 'SM_Hall4_SueloLuz_SC'),
                  (DH, 'SM_Hall4_Hoja_SC'), (DH, 'SM_Hall4_Haz_SC'), (DP, 'SK_Portal3_SC')]:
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
    for o in objs['SM_Hall4_Hoja_SC']:
        o.location = B([0, PH['doorY'], PH['roomR'] + 0.6])
    for o in objs['SM_Hall4_Haz_SC']:
        o.hide_render = True                                   # the beam is a soft volume in Unreal (its own material)
    rig = [o for o in objs['SK_Portal3_SC'] if o.type == 'ARMATURE'][0]
    hold = bpy.data.objects.new('PortalPlace', None); sc.collection.objects.link(hold); hold.location = B(PL['portal'])
    for o in objs['SK_Portal3_SC']:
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
    brig = [o for o in objs['SK_Hall4_Base_SC'] if o.type == 'ARMATURE'][0]
    brig.animation_data_create()
    rig.animation_data_create()
    arm = [a for a in bpy.data.actions if 'A_Portal3_Armado' in a.name]
    loop = [a for a in bpy.data.actions if 'Bucle' in a.name]
    seat, pp = PL['seat'], PL['portal']
    if arm:
        rig.animation_data.action = arm[0]; rig.animation_data.action_slot = rig.animation_data.action_suitable_slots[0] if hasattr(rig.animation_data, 'action_suitable_slots') and rig.animation_data.action_suitable_slots else None
    if loop:
        brig.animation_data.action = loop[0]
        try:
            if brig.animation_data.action_suitable_slots: brig.animation_data.action_slot = brig.animation_data.action_suitable_slots[0]
        except Exception:
            pass
    def at(f_portal, f_base):
        if arm: sc.frame_set(f_portal)
    end = int(arm[0].frame_range[1]) if arm else 0
    sc.frame_set(end if end else 0)
    REP['frames'] = dict(portal=end, loop=int(loop[0].frame_range[1]) if loop else None)
    shot('v_sentado', B(seat), B([pp[0], pp[1], pp[2]]))
    shot('v_general', B([4.6, 2.8, 4.4]), B([0, 0.6, 0]))
    shot('v_puerta', B([1.6, 1.4, PH['roomR'] - 3.0]), B([0, PH['doorY'] - 0.6, PH['roomR']]))
    shot('v_base', B([1.9, 1.2, 1.9]), B([0, 0.1, 0]))
    zF = EF['zF']
    shot('v_afuera_34', B([EF['L'] + 3.2, 1.25, zF + 5.6]), B([EF['L'] * 0.25, EF['cy'], zF - 0.2]))
    for fr in (0.15, 0.35, 0.6):
        if arm:
            sc.frame_set(int(end * fr))
            shot('v_portal_%02d' % int(fr * 100), B([0.6, 1.75, pp[2] + 3.0]), B(pp))
    if loop:
        n_ = int(loop[0].frame_range[1])
        sc.frame_set(end); 
        for fr in (0.0, 0.33):
            sc.frame_set(int(n_ * fr))
            shot('v_base_bucle_%02d' % int(fr * 100), B([1.9, 1.2, 1.9]), B([0, 0.1, 0]))
    REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
print('REPORT', json.dumps(REP, ensure_ascii=False)[:3000])
