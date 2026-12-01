import bpy, sys, os, json, math, traceback
import numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
NEW, OLD, OUT = argv[0], argv[1], argv[2]
R = {}
def imp(f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f)
    return [o for o in bpy.data.objects if o not in before and o.type == 'MESH'][0]
def arr(me, name):
    L = me.uv_layers[name]; a = np.zeros(len(me.loops) * 2, np.float32); L.data.foreach_get('uv', a); return a.reshape(-1, 2)
try:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01
    a = imp(NEW); b = imp(OLD)
    ma, mb = a.data, b.data
    R['slots_new'] = [m.name for m in ma.materials]; R['slots_old'] = [m.name for m in mb.materials]
    R['verts'] = [len(ma.vertices), len(mb.vertices)]; R['loops'] = [len(ma.loops), len(mb.loops)]
    pa = np.array([v.co[:] for v in ma.vertices]); pb = np.array([v.co[:] for v in mb.vertices])
    R['pos_maxdiff_cm'] = float(np.abs(pa - pb).max()) if pa.shape == pb.shape else 'shape differs'
    for ch in ('Color_RG', 'Color_B_Extra'):
        R[ch + '_maxdiff'] = float(np.abs(arr(ma, ch) - arr(mb, ch)).max())
    mi = np.zeros(len(ma.polygons), np.int32); ma.polygons.foreach_get('material_index', mi)
    R['faces_slot'] = [int((mi == 0).sum()), int((mi == 1).sum())]
    # UV0 of the letters, as Unreal will read it (V flipped on import)
    uv = arr(ma, 'UV0'); lv = np.zeros(len(ma.loops), np.int32); ma.loops.foreach_get('vertex_index', lv)
    ls = np.zeros(len(ma.loops), bool)
    for p in ma.polygons:
        if p.material_index == 1: ls[p.loop_start:p.loop_start + p.loop_total] = True
    U = uv[ls, 0]; Vue = 1 - uv[ls, 1]; P = pa[lv[ls]]
    # two lines: split by height (Blender Z = up)
    z = P[:, 2]; zc = 0.5 * (z.min() + z.max())
    for nm, m in (('line1_top', z > zc), ('line2_bottom', z <= zc)):
        uu, vv, xx, zz = U[m], Vue[m], P[m, 0], z[m]
        R[nm] = dict(U=[round(float(uu.min()), 3), round(float(uu.max()), 3)], V=[round(float(vv.min()), 3), round(float(vv.max()), 3)],
                     U_at_left_x=round(float(uu[np.argmin(xx)]), 3), U_at_right_x=round(float(uu[np.argmax(xx)]), 3),
                     V_at_top=round(float(vv[np.argmax(zz)]), 3), V_at_bottom=round(float(vv[np.argmin(zz)]), 3))
    # UV0 of the capsule unchanged?
    R['UV0_capsule_maxdiff'] = float(np.abs(uv[~ls] - arr(mb, 'UV0')[~ls]).max())
    # render: the letters coloured by U (red→blue across each line), the capsule grey
    bpy.data.objects.remove(b, do_unlink=True)
    col = np.zeros((len(ma.loops), 4), np.float32); col[:, :3] = 0.55; col[:, 3] = 1
    col[ls, 0] = U; col[ls, 1] = 0.15 + 0.7 * Vue; col[ls, 2] = 1 - U
    ca = ma.color_attributes.new('C', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', col.ravel()); ma.color_attributes.active_color = ca
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'VERTEX'
    sc.display.shading.show_backface_culling = True; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 500
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_start = 1; cam.data.clip_end = 20000; cam.data.sensor_fit = 'HORIZONTAL'
    bb = [a.matrix_world @ Vector(c) for c in a.bound_box]; cx = sum(v.x for v in bb) / 8; cz = sum(v.z for v in bb) / 8
    yF = min(v.y for v in bb)
    cam.location = Vector((cx + 150, yF - 900, cz)); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.angle = math.radians(62)
    sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('REPORT', json.dumps(R))
