# export_quest.py — the Quest amoeba's assets for Unreal (Blender headless, --factory-startup):
#   blender -b --factory-startup --python export_quest.py -- <quest dir> <out dir>
# T_AmebaAttr_SC.exr / T_AmebaAttrLite_SC.exr   256 x 128 RGBA float32, the bake's data (layout.py: vertices, motes, seeds,
#                                               sentinel). Written top row first as Unreal reads it; re-read and compared.
# SM_AmebaQ_SC.fbx (27,544 v) / SM_AmebaQLite_SC.fbx (8,136 v)   UV0 = (texel x, texel y) of the vertex's slot · UV1 = (0, 0.25)
# SM_AmebaQMotes_SC.fbx (2,000 quads, ONE for both)               UV0 = texel of the mote's slot · UV1 = (seed, 0.25) · UV2 = corner
# The positions are only a base shape for the editor and the bounds (the WPO puts everything on the baked skin).
import bpy, sys, os, json
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
Q, DST = os.path.abspath(argv[0]), os.path.abspath(argv[1])
os.makedirs(DST, exist_ok=True)
AW, AH, NM, NB, MB = 256, 128, 2000, 5, 28672


def slot_to_texel(s):
    s = np.asarray(s, np.int64); t, w = s // 64, s % 64
    return ((t // (AH // 8)) * 8 + w % 8).astype(np.float64), ((t % (AH // 8)) * 8 + w // 8).astype(np.float64)   # = layout.py


def base_shape(attr):
    piece = np.round(attr[:, 3]).astype(int)
    tube = (piece >= NB) & (((piece - NB) % 2) == 0)
    B = np.zeros((len(attr), 3)); Nr = np.zeros((len(attr), 3))
    d = attr[:, :3] / np.maximum(np.linalg.norm(attr[:, :3], axis=1), 1e-9)[:, None]
    B[~tube] = d[~tube] * 0.30; Nr[~tube] = d[~tube]
    B[tube] = np.column_stack([-0.30 + 0.60 * attr[tube, 0], 0.08 * attr[tube, 1], 0.08 * attr[tube, 2]])
    Nr[tube] = np.column_stack([np.zeros(tube.sum()), attr[tube, 1], attr[tube, 2]])
    return B, Nr


def build(name, P, N, tri, uvs, mat):
    """P, N in UNREAL numbers (metres, x100 by the FBX unit scale); written pre-mirrored in Y like the other exporters."""
    P = P * np.array([1.0, -1.0, 1.0]); N = N * np.array([1.0, -1.0, 1.0])
    e1 = P[tri[:, 1]] - P[tri[:, 0]]; e2 = P[tri[:, 2]] - P[tri[:, 0]]
    flip = (np.cross(e1, e2) * (N[tri[:, 0]] + N[tri[:, 1]] + N[tri[:, 2]])).sum(1) < 0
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
    return ob


def export(ob, fp):
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={'MESH'}, global_scale=1.0, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', use_tspace=False,
                             colors_type='NONE', bake_anim=False, add_leaf_bones=False)


def reimport_uv(fp, n_uv):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fp)
    ob = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]; me = ob.data
    li = np.zeros(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', li)
    out = {}
    for L in me.uv_layers:
        a = np.zeros(len(me.loops) * 2); L.data.foreach_get('uv', a); out[L.name] = a.reshape(-1, 2)
    return len(me.vertices), len(me.polygons), li, out


def write_exr(tex, fp):
    img = bpy.data.images.new(os.path.basename(fp), AW, AH, alpha=True, float_buffer=True, is_data=True)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(tex[::-1].astype(np.float32).ravel())          # Blender rows go bottom-up; the EXR top row = tex row 0
    sc = bpy.context.scene
    sc.render.image_settings.file_format = 'OPEN_EXR'
    sc.render.image_settings.color_depth = '32'
    sc.render.image_settings.exr_codec = 'ZIP'
    sc.render.image_settings.color_mode = 'RGBA'
    img.filepath_raw = fp; img.file_format = 'OPEN_EXR'
    img.save_render(fp, scene=sc)
    # read back and compare
    bpy.data.images.remove(img)
    im2 = bpy.data.images.load(fp); im2.colorspace_settings.name = 'Non-Color'
    px = np.zeros(AW * AH * 4, np.float32); im2.pixels.foreach_get(px)
    back = px.reshape(AH, AW, 4)[::-1]
    return float(np.abs(back - tex).max())


rep = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
for key, d, name, tname in (('full', os.path.join(Q, '..'), 'SM_AmebaQ_SC', 'T_AmebaAttr_SC'),
                            ('lite', os.path.join(Q, 'lite'), 'SM_AmebaQLite_SC', 'T_AmebaAttrLite_SC')):
    attr = np.fromfile(os.path.join(d, 'mesh_attr.f32'), np.float32).reshape(-1, 4).astype(np.float64)
    idx = np.fromfile(os.path.join(d, 'mesh_idx.u32'), np.uint32).reshape(-1, 3).astype(np.int64)
    tex = np.fromfile(os.path.join(d, 'layout_attr.f32'), np.float32).reshape(AH, AW, 4)
    vslot = np.fromfile(os.path.join(d, 'layout_vslot.u32'), np.uint32).astype(np.int64)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    err = write_exr(tex, os.path.join(DST, tname + '.exr'))
    n = len(attr); B, Nr = base_shape(attr); tx, ty = slot_to_texel(vslot)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob = build(name, B, Nr, idx, [(tx, ty), (np.zeros(n), np.full(n, 0.25))], 'M_AmebaQ_SC')
    fp = os.path.join(DST, name + '.fbx'); export(ob, fp)
    nv, nt, li, uv = reimport_uv(fp, 2)
    # the importer may reorder vertices: compare per loop against the texel of the vertex it points to (same positions -> same slot)
    rep[name] = dict(verts=n, tris=len(idx), reimport_verts=nv, reimport_tris=nt, exr=tname + '.exr', exr_readback_err=err,
                     uv0_is_integer=bool(np.all(np.abs(uv['UV0'] - np.round(uv['UV0'])) < 1e-6)),
                     uv0_range=[float(uv['UV0'].min()), float(uv['UV0'].max())], sentinel=float(uv['UV1'][:, 1].mean()),
                     NV_in_sentinel=int(tex[AH - 1, AW - 1, 1] * 256 + tex[AH - 1, AW - 1, 2]))
    if key == 'full': attr_full, B_full = attr, B

# ---- the motes (one mesh for both): the lab's LCG picks over the FULL mesh for the base positions only
lm = np.fromfile(os.path.join(Q, '..', 'layout_motes.f32'), np.float32).reshape(-1, 3)
mslot, sd, src = lm[:, 0].astype(np.int64), lm[:, 1].astype(np.float64), lm[:, 2].astype(np.int64)
assert (mslot == MB + np.arange(NM)).all()
q = np.repeat(np.arange(NM), 4); c = np.tile(np.arange(4), NM)
CORN = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
cx = np.array([CORN[k][0] for k in c], float); cy = np.array([CORN[k][1] for k in c], float)
Pq = B_full[src[q]] + np.column_stack([np.zeros(len(q)), cx * 0.01, cy * 0.01])
Nq = np.tile([[1.0, 0.0, 0.0]], (len(q), 1))
tri = np.concatenate([np.column_stack([4 * np.arange(NM), 4 * np.arange(NM) + 1, 4 * np.arange(NM) + 2]),
                      np.column_stack([4 * np.arange(NM), 4 * np.arange(NM) + 2, 4 * np.arange(NM) + 3])])
mx, my = slot_to_texel(mslot)
bpy.ops.wm.read_factory_settings(use_empty=True)
ob = build('SM_AmebaQMotes_SC', Pq, Nq, tri, [(mx[q], my[q]), (sd[q], np.full(len(q), 0.25)), (cx, cy)], 'M_AmebaQMotes_SC')
fp = os.path.join(DST, 'SM_AmebaQMotes_SC.fbx'); export(ob, fp)
nv, nt, li, uv = reimport_uv(fp, 3)
rep['SM_AmebaQMotes_SC'] = dict(quads=NM, verts=len(q), reimport_verts=nv, reimport_tris=nt,
                                uv0_is_integer=bool(np.all(np.abs(uv['UV0'] - np.round(uv['UV0'])) < 1e-6)),
                                seeds_exact_f16=bool(np.all(np.abs(uv['UV1'][:, 0].astype(np.float16).astype(np.float64) - uv['UV1'][:, 0]) < 1e-7)))
json.dump(rep, open(os.path.join(DST, 'ameba_quest.json'), 'w'), indent=1)
print('REPORT', json.dumps(rep))
