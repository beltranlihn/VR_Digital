# verify_claro_fbx.py — re-import every SM_MindClaro_*.fbx in an empty Blender and check it against the source bins:
# counts, bounds (scale round trip), normals, winding against the normals, the UV data and the flip sentinel.
#   blender -b --factory-startup --python tools/tunel_mind_v2/verify_claro_fbx.py -- <bins dir> <fbx dir>
import bpy, sys, os, json, struct, glob
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = argv[0], argv[1]
FAM = dict(Near='near', NearBack='nearback', Floor='floor', Mid='mid', Drops='drops', Far='far', Shell='shell')
dt = np.dtype([('pos', '<f4', 3), ('nrm', '<i2', 4), ('col', 'u1', 4), ('ext', '<f4', 3), ('aux', 'u1', 4)])
out = {}
for fp in sorted(glob.glob(os.path.join(DST, 'SM_MindClaro_*_SC.fbx'))):
    key = os.path.basename(fp)[len('SM_MindClaro_'):-len('_SC.fbx')]
    fam = FAM[key]
    b = open(os.path.join(SRC, f'claro_{fam}.bin'), 'rb').read()
    hl = struct.unpack('<I', b[4:8])[0]; head = json.loads(b[8:8 + hl])
    vt = np.frombuffer(b, dt, head['n'], 8 + hl)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fp)
    ob = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
    me = ob.data
    M = np.array(ob.matrix_world)
    n = len(me.vertices)
    co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    co = co @ M[:3, :3].T + M[:3, 3]
    nt = len(me.polygons)
    li = np.zeros(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', li)
    tri = li.reshape(-1, 3)
    ln = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', ln) if hasattr(me, 'corner_normals') else None
    ln = ln.reshape(-1, 3) @ M[:3, :3].T; ln /= np.maximum(np.linalg.norm(ln, axis=1), 1e-12)[:, None]
    e1 = co[tri[:, 1]] - co[tri[:, 0]]; e2 = co[tri[:, 2]] - co[tri[:, 0]]
    gn = np.cross(e1, e2)
    lnt = ln.reshape(-1, 3, 3).sum(1)
    wind_ok = float(((gn * lnt).sum(1) > 0).mean())
    # match vertices to the source by position (the importer keeps the order, but check)
    P = vt['pos'].astype(np.float64) * np.array([1.0, -1.0, 1.0])     # the exporter writes Y negated into Blender
    same_order = n == len(P) and float(np.abs(co - P).max()) < 1e-3
    N0 = vt['nrm'][:, :3].astype(np.float64) / 32767.0; N0 /= np.linalg.norm(N0, axis=1)[:, None]
    N0[:, 1] *= -1.0
    ndot = (ln * N0[li]).sum(1) if same_order else np.zeros(1)
    uvs = {}
    for k, uv in enumerate(me.uv_layers):
        a = np.zeros(len(me.loops) * 2); uv.data.foreach_get('uv', a); uvs[uv.name] = a.reshape(-1, 2)
    col = vt['col'].astype(np.float64) / 255.0
    uv_err = float(np.abs(uvs['UV0'][:, 0] - col[li, 0]).max()) if same_order else -1
    out[key] = dict(verts=n, tris=nt, same_order=same_order, max_pos_err_m=float(np.abs(co - P).max()) if n == len(P) else -1,
                    winding_agrees=round(wind_ok, 5), normal_dot_p01=round(float(np.percentile(ndot, 1)), 4),
                    uv_layers=list(uvs), sentinel=round(float(uvs['UV4'][:, 1].mean()), 4), uv0_err=uv_err,
                    dims_m=[round(float(x), 2) for x in (co.max(0) - co.min(0))], scale=[round(float(x), 4) for x in ob.scale])
    print('CHECK', key, json.dumps(out[key]))
json.dump(out, open(os.path.join(DST, 'verificacion.json'), 'w'), indent=1)
