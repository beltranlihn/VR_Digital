# gen_polvo_mesh.py - E6: arma SM_ElegPolvo_SC en Blender (segundo plano) desde out/polvo/polvo.npz y la exporta a FBX.
#   blender --background --factory-startup --python gen_polvo_mesh.py -- <polvo.npz> <out.fbx> <NOMBRE>
# Misma convencion que gen_eleg_mesh.py: metros, V escrita como 1 - v (el importador de Unreal la invierte).
import os
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, NOMBRE = argv[0], argv[1], argv[2]
d = np.load(SRC)
pos = d["pos"]; nv = len(pos); nq = nv // 4
base = np.arange(nq) * 4
tris = np.concatenate([np.stack([base, base + 1, base + 2], 1), np.stack([base, base + 2, base + 3], 1)], 0)
nt = len(tris)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new(NOMBRE)
me.vertices.add(nv)
me.vertices.foreach_set("co", pos.astype(np.float32).ravel())
me.loops.add(nt * 3)
me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
me.polygons.add(nt)
me.polygons.foreach_set("loop_start", (np.arange(nt) * 3).astype(np.int32))
me.polygons.foreach_set("loop_total", np.full(nt, 3, dtype=np.int32))
me.update(calc_edges=True)
me.validate(clean_customdata=False)
lv = np.zeros(len(me.loops), dtype=np.int32)
me.loops.foreach_get("vertex_index", lv)
for nm in ("UV0", "UV1", "UV2", "UV3", "UV4", "UV5", "UV6"):
    a = d[nm]
    lay = me.uv_layers.new(name=nm)
    lay.data.foreach_set("uv", np.stack([a[lv, 0], 1.0 - a[lv, 1]], 1).astype(np.float32).ravel())
me.update()
ob = bpy.data.objects.new(NOMBRE, me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
os.makedirs(os.path.dirname(DST), exist_ok=True)
bpy.ops.export_scene.fbx(filepath=DST, use_selection=True, apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE',
                         object_types={'MESH'}, mesh_smooth_type='FACE', use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False,
                         path_mode='STRIP', colors_type='NONE', use_tspace=False)
print("LISTO %s verts=%d tris=%d uv=%d -> %s" % (NOMBRE, nv, nt, len(me.uv_layers), DST))
