# Cuenta, por FBX, triangulos y "vertices de render" (combinaciones unicas de posicion + normal + todos los UV por esquina):
# es lo que Unreal deberia dar con Recompute Tangents/Normals apagados.
import bpy, sys, json
import numpy as np
out = {}
for f in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    o = [x for x in bpy.data.objects if x.type == 'MESH'][0]; me = o.data
    me.calc_loop_triangles()
    n = len(me.loops)
    vi = np.empty(n, np.int64); me.loops.foreach_get('vertex_index', vi)
    nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr)
    cols = [vi[:, None].astype(np.float64), np.round(nr.reshape(-1, 3), 4)]
    for uv in me.uv_layers:
        a = np.empty(n * 2, np.float32); uv.data.foreach_get('uv', a); cols.append(a.reshape(-1, 2).astype(np.float64))
    key = np.concatenate(cols, 1)
    u = np.unique(key, axis=0)
    out[__import__('os').path.basename(f)] = dict(tris=len(me.loop_triangles), verts=len(me.vertices), render_verts=int(len(u)))
print('CV', json.dumps(out))
