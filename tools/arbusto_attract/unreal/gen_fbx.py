# gen_fbx.py - the rest mesh of a bush form (final key) to FBX for Unreal, in Blender (background).
#   blender -b --factory-startup --python gen_fbx.py -- <form>_mesh.npz <out.fbx> <NAME>
# Channels in UV (full precision, no sRGB doubt): UV0 = (ao, rim) · UV1 = VAT texel of key 0.
# Unreal's FBX import flips V, so 1 - v is written (as gen_eleg_mesh.py). Metres -> cm by apply_unit_scale.
import sys, os
import numpy as np
import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
d = np.load(argv[0]); DST = argv[1]; NAME = argv[2]
pos = d['pos'].astype(np.float32); tris = d['tris'].astype(np.int32); nrm = d['nrm'].astype(np.float64)
nv = len(pos); nt = len(tris)

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new(NAME)
me.vertices.add(nv)
me.vertices.foreach_set('co', pos.ravel())
me.loops.add(nt * 3)
me.loops.foreach_set('vertex_index', tris.ravel())
me.polygons.add(nt)
me.polygons.foreach_set('loop_start', (np.arange(nt) * 3).astype(np.int32))
me.polygons.foreach_set('loop_total', np.full(nt, 3, np.int32))
me.update(calc_edges=True)
me.validate(clean_customdata=False)
me.shade_smooth()
lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
for nm in ('UV0', 'UV1'):
    a = d[nm.lower()]
    uv = me.uv_layers.new(name=nm)
    uv.data.foreach_set('uv', np.stack([a[lv, 0], 1.0 - a[lv, 1]], 1).astype(np.float32).ravel())
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
me.normals_split_custom_set_from_vertices([tuple(x) for x in nrm])
me.update()
ob = bpy.data.objects.new(NAME, me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
os.makedirs(os.path.dirname(DST), exist_ok=True)
bpy.ops.export_scene.fbx(
    filepath=DST, use_selection=True, apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'}, mesh_smooth_type='FACE', use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False,
    path_mode='STRIP', colors_type='NONE', use_tspace=False)
print('LISTO %s verts=%d tris=%d uv=%d -> %s' % (NAME, len(me.vertices), len(me.polygons), len(me.uv_layers), DST))
