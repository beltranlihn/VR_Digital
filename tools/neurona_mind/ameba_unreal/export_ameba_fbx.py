# export_ameba_fbx.py — the amoeba's BASE meshes for Unreal (the WPO puts every vertex on the skin; these positions only
# give the editor a sane shape and the bounds).
#   blender -b --factory-startup --python tools/neurona_mind/ameba_unreal/export_ameba_fbx.py -- <dir with mesh_attr.f32> <out dir>
# SM_Ameba_SC          27,544 verts / 54,816 tris = buildMesh() of web/neurona-lab/neuron.js (5 body icos L4, 7 tubes 16 x 40,
#                      7 tip icos L4/L3). UV0 = (attr.x, attr.y) · UV1 = (attr.z, piece) · UV2 = (0, FLIP SENTINEL 0.25).
#                      Sphere pieces: attr.xyz = unit direction. Tube pieces: attr.x = u along the arm, (y, z) = (cos, sin).
# SM_AmebaMotes_SC     2,000 quads (the lab's contour particles, same random picks): per quad corner
#                      UV0 / UV1 = the source vertex's attr (as above) · UV2 = (seed, 0.25) · UV3 = (corner x, corner y) in -1..1.
# Frame: the base shapes are written in Unreal numbers and pre-mirrored in Y for the standard FBX conversion (see the clearing's
# exporter): winding is outward for the FINAL shape (the WPO keeps the orientation of the base pieces).
import bpy, sys, os, json
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = argv[0], argv[1]
os.makedirs(DST, exist_ok=True)
attr = np.fromfile(os.path.join(SRC, 'mesh_attr.f32'), np.float32).reshape(-1, 4).astype(np.float64)
idx = np.fromfile(os.path.join(SRC, 'mesh_idx.u32'), np.uint32).reshape(-1, 3).astype(np.int64)
NB = 5
piece = np.round(attr[:, 3]).astype(int)
is_tube = (piece >= NB) & (((piece - NB) % 2) == 0)
# base shape (Unreal numbers, metres) + outward reference normal
B = np.zeros((len(attr), 3)); Nr = np.zeros((len(attr), 3))
d = attr[:, :3] / np.maximum(np.linalg.norm(attr[:, :3], axis=1), 1e-9)[:, None]
B[~is_tube] = d[~is_tube] * 0.30; Nr[~is_tube] = d[~is_tube]
t = is_tube
B[t] = np.column_stack([-0.30 + 0.60 * attr[t, 0], 0.08 * attr[t, 1], 0.08 * attr[t, 2]])
Nr[t] = np.column_stack([np.zeros(t.sum()), attr[t, 1], attr[t, 2]])


def build(name, P, N, tri, uvs, mat):
    """P, N in UNREAL numbers; written pre-mirrored; triangles oriented with the (mirrored) reference normal."""
    P = P * np.array([1.0, -1.0, 1.0]); N = N * np.array([1.0, -1.0, 1.0])
    e1 = P[tri[:, 1]] - P[tri[:, 0]]; e2 = P[tri[:, 2]] - P[tri[:, 0]]
    gn = np.cross(e1, e2)
    flip = (gn * (N[tri[:, 0]] + N[tri[:, 1]] + N[tri[:, 2]])).sum(1) < 0
    tri = tri.copy(); tri[flip] = tri[flip][:, [0, 2, 1]]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel())
    me.loops.add(len(tri) * 3); me.loops.foreach_set('vertex_index', tri.astype(np.int32).ravel())
    me.polygons.add(len(tri))
    me.polygons.foreach_set('loop_start', (np.arange(len(tri)) * 3).astype(np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(tri), 3, np.int32))
    me.update(calc_edges=True); me.validate(verbose=False)
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    Nn = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    me.normals_split_custom_set_from_vertices(Nn.astype(np.float32).tolist())
    li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    for k, (a, b) in enumerate(uvs):
        uv = me.uv_layers.new(name=f'UV{k}')
        uv.data.foreach_set('uv', np.column_stack([a[li], b[li]]).astype(np.float32).ravel())
    me.materials.append(bpy.data.materials.new(mat))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob, int(flip.sum())


def export(ob, fp):
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={'MESH'}, global_scale=1.0, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', use_tspace=False,
                             colors_type='NONE', bake_anim=False, add_leaf_bones=False)


rep = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
n = len(attr)
ob, nf = build('SM_Ameba_SC', B, Nr, idx, [(attr[:, 0], attr[:, 1]), (attr[:, 2], attr[:, 3]), (np.zeros(n), np.full(n, 0.25))], 'M_Ameba_SC')
export(ob, os.path.join(DST, 'SM_Ameba_SC.fbx'))
rep['SM_Ameba_SC'] = dict(verts=n, tris=len(idx), flipped_for_outward=nf)

# ---- contour particles: the lab's LCG picks (seedR = 12345), the first 2000 of PMAX 4000
NP = 2000
seed = [12345]
def rr():
    seed[0] = (seed[0] * 1664525 + 1013904223) % 4294967296
    return seed[0] / 4294967296
CORN = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
src, sd = [], []
for i in range(4000):
    v = int(rr() * n); s = rr()
    src.append(v); sd.append(s)
src = np.array(src[:NP]); sd = np.array(sd[:NP])
q = np.repeat(np.arange(NP), 4); c = np.tile(np.arange(4), NP)
cx = np.array([CORN[k][0] for k in c], float); cy = np.array([CORN[k][1] for k in c], float)
A = attr[src[q]]
Pq = B[src[q]] + np.column_stack([np.zeros(len(q)), cx * 0.01, cy * 0.01])
Nq = np.tile([[1.0, 0.0, 0.0]], (len(q), 1))
tri = np.concatenate([np.column_stack([4 * np.arange(NP), 4 * np.arange(NP) + 1, 4 * np.arange(NP) + 2]),
                      np.column_stack([4 * np.arange(NP), 4 * np.arange(NP) + 2, 4 * np.arange(NP) + 3])])
bpy.ops.wm.read_factory_settings(use_empty=True)
ob, _ = build('SM_AmebaMotes_SC', Pq, Nq, tri, [(A[:, 0], A[:, 1]), (A[:, 2], A[:, 3]), (sd[q], np.full(len(q), 0.25)), (cx, cy)], 'M_AmebaMotes_SC')
export(ob, os.path.join(DST, 'SM_AmebaMotes_SC.fbx'))
rep['SM_AmebaMotes_SC'] = dict(verts=len(q), tris=len(tri), quads=NP)

# ---- verification: re-import each FBX, check counts and that every UV comes back
for name, uvref in (('SM_Ameba_SC', [attr[:, 0], attr[:, 1], attr[:, 2], attr[:, 3]]),):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(DST, name + '.fbx'))
    ob = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]; me = ob.data
    li = np.zeros(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', li)
    uv = {}
    for L in me.uv_layers:
        a = np.zeros(len(me.loops) * 2); L.data.foreach_get('uv', a); uv[L.name] = a.reshape(-1, 2)
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    err = max(float(np.abs(uv['UV0'][:, 0] - uvref[0][li]).max()), float(np.abs(uv['UV0'][:, 1] - uvref[1][li]).max()),
              float(np.abs(uv['UV1'][:, 0] - uvref[2][li]).max()), float(np.abs(uv['UV1'][:, 1] - uvref[3][li]).max()))
    rep[name].update(reimport_verts=len(me.vertices), reimport_tris=len(me.polygons), uv_err=err,
                     sentinel=float(uv['UV2'][:, 1].mean()), dims_m=[round(float(x), 3) for x in co.max(0) - co.min(0)])
json.dump(rep, open(os.path.join(DST, 'ameba.json'), 'w'), indent=1)
print('REPORT', json.dumps(rep))
