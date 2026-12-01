# export_claro_fbx.py — the Mind "Clearing" layers (claro_*.bin from gen_scape.py) -> one FBX per layer for Unreal.
# Blender 5.2 headless:
#   blender -b --factory-startup --python tools/tunel_mind_v2/export_claro_fbx.py -- <bins dir> <out dir>
# What it does, per layer:
#   - the lab frame IS Unreal's frame in metres (head at the origin, +X ahead, Z up, +Y to the RIGHT: the lab camera is
#     left-handed, right = up x forward). The standard Blender -> Unreal FBX conversion (Apply Unit, FBX Units Scale,
#     default axes) turns metres into centimetres and mirrors Y (Unreal Y = -Blender Y). So the mesh is written into
#     Blender with Y NEGATED (positions and normals; the winding is re-derived below): after the import, Unreal coordinates
#     = lab coordinates x 100, and the room looks exactly as in the lab.
#   - WINDING: every triangle is oriented so that its geometric normal agrees with the baked (outward) normal: a one-sided
#     material in Unreal sees the outside of the masses.
#   - custom normals = the baked field normals (Unreal: Import Normals).
#   - data in UV channels (canonical) + the same RGBA as vertex colour (preview only):
#       UV0 = (shadow between masses, contact occlusion)   UV1 = (thinness, swell mask)
#       UV2 = (swell radius m, wavelength m)               UV3 = (phase 0..1, concavity)
#       UV4 = (stalk height 0..1, FLIP SENTINEL 0.25)     -> the shader reads UV4.y: ~0.25 = V as written, ~0.75 = V flipped
import bpy, sys, os, json, struct
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = argv[0], argv[1]
os.makedirs(DST, exist_ok=True)
LAYERS = ['near', 'nearback', 'floor', 'mid', 'drops', 'far', 'shell']
NAMES = dict(near='Near', nearback='NearBack', floor='Floor', mid='Mid', drops='Drops', far='Far', shell='Shell')
dt = np.dtype([('pos', '<f4', 3), ('nrm', '<i2', 4), ('col', 'u1', 4), ('ext', '<f4', 3), ('aux', 'u1', 4)])


def read_layer(fam):
    b = open(os.path.join(SRC, f'claro_{fam}.bin'), 'rb').read()
    assert b[:4] == b'CLRO'
    hl = struct.unpack('<I', b[4:8])[0]
    head = json.loads(b[8:8 + hl])
    off = 8 + hl
    vt = np.frombuffer(b, dt, head['n'], off)
    tri = np.frombuffer(b, '<u4', head['ntri'] * 3, off + head['n'] * 40).reshape(-1, 3).astype(np.int64)
    return head, vt, tri


report = {}
for fam in LAYERS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0
    head, vt, tri = read_layer(fam)
    P = vt['pos'].astype(np.float64)
    N = vt['nrm'][:, :3].astype(np.float64) / 32767.0
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    P[:, 1] *= -1.0; N[:, 1] *= -1.0          # pre-mirror (see the header)
    stalk = np.clip(vt['nrm'][:, 3].astype(np.float64) / 32767.0, 0, 1)
    col = vt['col'].astype(np.float64) / 255.0
    ext = vt['ext'].astype(np.float64)
    conc = vt['aux'][:, 0].astype(np.float64) / 255.0
    # ---- winding against the baked normal
    e1 = P[tri[:, 1]] - P[tri[:, 0]]; e2 = P[tri[:, 2]] - P[tri[:, 0]]
    gn = np.cross(e1, e2)
    nav = N[tri[:, 0]] + N[tri[:, 1]] + N[tri[:, 2]]
    agree = (gn * nav).sum(1)
    flip = agree < 0
    tri = tri.copy(); tri[flip] = tri[flip][:, [0, 2, 1]]
    # outward check: from the seat, the faces we see should face the seat (sample: the 20 % of vertices nearest the axis view)
    toward_seat = float(((-P) * N).sum(1).__gt__(0).mean())
    # ---- mesh
    nm = f'SM_MindClaro_{NAMES[fam]}_SC'
    me = bpy.data.meshes.new(nm)
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel())
    me.loops.add(len(tri) * 3); me.loops.foreach_set('vertex_index', tri.astype(np.int32).ravel())
    me.polygons.add(len(tri))
    me.polygons.foreach_set('loop_start', (np.arange(len(tri)) * 3).astype(np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(tri), 3, np.int32))
    me.update(calc_edges=True)
    me.validate(verbose=False)
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.normals_split_custom_set_from_vertices(N.astype(np.float32).tolist())
    li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    chans = [(col[:, 0], col[:, 1]), (col[:, 2], col[:, 3]), (ext[:, 0], ext[:, 1]),
             (np.mod(ext[:, 2], 1.0), conc), (stalk, np.full(len(P), 0.25))]
    for k, (a, b) in enumerate(chans):
        uv = me.uv_layers.new(name=f'UV{k}')
        uv.data.foreach_set('uv', np.column_stack([a[li], b[li]]).astype(np.float32).ravel())
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT')
    ca.data.foreach_set('color_srgb', col.astype(np.float32).ravel())
    mat = bpy.data.materials.new('M_MindClaro_SC'); me.materials.append(mat)
    ob = bpy.data.objects.new(nm, me); sc.collection.objects.link(ob)
    for o in sc.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    fp = os.path.join(DST, nm + '.fbx')
    bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={'MESH'}, global_scale=1.0,
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE',
                             use_tspace=False, use_mesh_modifiers=True, colors_type='SRGB', bake_anim=False,
                             add_leaf_bones=False, path_mode='AUTO')
    report[fam] = dict(file=os.path.basename(fp), verts=int(len(P)), tris=int(len(tri)), flipped=int(flip.sum()),
                       toward_seat=round(toward_seat, 3), bmin=[round(float(x), 2) for x in P.min(0)],
                       bmax=[round(float(x), 2) for x in P.max(0)], phase_max=float(ext[:, 2].max()),
                       swellR=[round(float(ext[:, 0].min()), 3), round(float(ext[:, 0].max()), 3)],
                       lam=round(float(ext[:, 1].mean()), 2), mb=round(os.path.getsize(fp) / 1e6, 2))
    print('LAYER', json.dumps(report[fam]))

tot = dict(verts=sum(r['verts'] for r in report.values()), tris=sum(r['tris'] for r in report.values()))
report['_total'] = tot
json.dump(report, open(os.path.join(DST, 'capas.json'), 'w'), indent=1)
print('TOTAL', json.dumps(tot))
