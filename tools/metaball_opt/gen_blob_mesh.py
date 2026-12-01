# gen_blob_mesh.py - SM_BreathBlobMesh_SC: 6 icoesferas (nivel 5, 10.242 vertices c/u) en UNA malla, radio 0,5 m (= 50 u locales).
# UV0.x = UV1.x = indice de gota (0..5). El VS usa d = normalize(LocalPosition) e Idx = UV1.x.
# Paso 1 (python):   python gen_blob_mesh.py npz <out.npz> [nivel=5]
# Paso 2 (Blender):  blender --background --factory-startup --python gen_blob_mesh.py -- <in.npz> <out.fbx> [NOMBRE] [keep|flip]
import sys, os
import numpy as np
if len(sys.argv) > 1 and sys.argv[1] == 'npz':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from mb_mesh import icosphere
    lvl = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    v, f = icosphere(lvl)
    P = np.concatenate([v * 0.5 for _ in range(6)]); F = np.concatenate([f + i * len(v) for i in range(6)])
    I = np.repeat(np.arange(6, dtype=np.float32), len(v))
    np.savez(sys.argv[2], pos=P, tris=F, idx=I)
    print('npz', P.shape, F.shape)
    sys.exit(0)
import bpy
argv = sys.argv[sys.argv.index("--") + 1:]
d = np.load(argv[0]); DST = argv[1]; NOMBRE = argv[2] if len(argv) > 2 else 'SM_BreathBlobMesh_SC'
pos = d['pos']; tris = d['tris']; idx = d['idx']; nv = len(pos); nt = len(tris)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new(NOMBRE)
me.vertices.add(nv); me.vertices.foreach_set("co", pos.astype(np.float32).ravel())
# GIRO: la v1 (SM_BreathBlobMesh_SC) invirtio los triangulos ([:, ::-1]) y en Unreal quedo con las caras HACIA ADENTRO: con
# material de dos caras no importa, con una sola cara (Opt) se ve el interior. 'keep' (4o argumento) = giro correcto para Unreal.
GIRO = argv[3] if len(argv) > 3 else 'flip'
tt = tris if GIRO == 'keep' else tris[:, ::-1]
me.loops.add(nt * 3); me.loops.foreach_set("vertex_index", tt.astype(np.int32).ravel())
me.polygons.add(nt)
me.polygons.foreach_set("loop_start", (np.arange(nt) * 3).astype(np.int32))
me.polygons.foreach_set("loop_total", np.full(nt, 3, dtype=np.int32))
me.update(calc_edges=True); me.validate(clean_customdata=False)
lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get("vertex_index", lv)
for nm in ("UV0", "UV1"):
    lay = me.uv_layers.new(name=nm)
    lay.data.foreach_set("uv", np.stack([idx[lv], np.ones(len(lv))], 1).astype(np.float32).ravel())
me.update()
ob = bpy.data.objects.new(NOMBRE, me); bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.export_scene.fbx(filepath=DST, use_selection=True, apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE',
                         object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, path_mode='STRIP',
                         colors_type='NONE', use_tspace=False)
print("LISTO", nv, nt, DST)
