# gen_eleg_sectores.py - E9: arma en Blender (segundo plano) cada sector de out/e9/sector_<k>.npz y lo exporta a FBX.
#   blender --background --factory-startup --python gen_eleg_sectores.py -- <dir_npz> <dir_fbx> <prefijo> k1 k2 ...
# Mismos canales y convenciones que gen_eleg_mesh.py (UV0-UV6, V invertida para el importador FBX, metros -> cm).
import os
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, PRE = argv[0], argv[1], argv[2]
for k in argv[3:]:
    d = np.load(os.path.join(SRC, "sector_%s.npz" % k))
    pos, nrm, tris = d["pos"], d["nrm"], d["tris"]
    nv, nt = len(pos), len(tris)
    nombre = "%s%s_SC" % (PRE, k.upper())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new(nombre)
    me.vertices.add(nv)
    me.vertices.foreach_set("co", pos.astype(np.float32).ravel())
    me.loops.add(nt * 3)
    me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
    me.polygons.add(nt)
    me.polygons.foreach_set("loop_start", (np.arange(nt) * 3).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(nt, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    me.shade_smooth()
    lv = np.zeros(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", lv)
    for i in range(7):
        nm = "UV%d" % i
        u, v = d[nm + "_u"], d[nm + "_v"]
        uv = me.uv_layers.new(name=nm)
        uv.data.foreach_set("uv", np.stack([u[lv], 1.0 - v[lv]], 1).astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices([tuple(x) for x in nrm])
    me.update()
    pn = np.zeros(nt * 3, dtype=np.float32)
    me.polygons.foreach_get("normal", pn)
    up = (pn.reshape(-1, 3)[:, 2] > 0).mean()
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    out = os.path.join(DST, nombre + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=out, use_selection=True, apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE',
        object_types={'MESH'}, mesh_smooth_type='FACE', use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False,
        path_mode='STRIP', colors_type='NONE', use_tspace=False,
    )
    print("LISTO %s verts=%d tris=%d caras_arriba=%.4f -> %s" % (nombre, nv, nt, up, out))
