"""bake_low.py - Blender 5.2 headless: high-res final bush -> decimated low-poly (silhouette kept) + baked maps.

Run: blender -b --factory-startup --python bake_low.py -- <labdata_dir> <name> [ratio=0.2] [res=1024]
Reads the lab export (<name>_lod0_pos.bin = 32 keys, the last is the final shape; _idx.bin; _attr.bin = ao, rr),
builds the high mesh with a colour attribute (ao, rr), makes the low mesh with a Decimate (collapse), Smart UV,
bakes (selected-to-active, Cycles CPU):
  - NORMAL in OBJECT space  -> <name>_baked_nrm.png   (no tangents needed; rotated per instance in the shader)
  - EMIT of the (ao, rr)    -> <name>_baked_maps.png  (R = AO, G = distance to the rim of each sheet)
and writes the low mesh per unique (vertex, uv): <name>_baked_pos.bin (f32x3), _uv.bin (f32x2), _idx.bin (u32).
Factory startup, nothing saved to any .blend.
"""
import sys, os, json, math
import numpy as np
import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
D, NAME = os.path.abspath(argv[0]), argv[1]
opt = dict(kv.split('=') for kv in argv[2:])
RATIO = float(opt.get('ratio', 0.2)); RES = int(opt.get('res', 1024)); TAG = opt.get('tag', 'baked')
meta = json.load(open(os.path.join(D, NAME + '.json')))
L0 = meta['lods'][0]; nv = L0['verts']; nk = meta['nk']
pos = np.fromfile(os.path.join(D, f'{NAME}_lod0_pos.bin'), np.float32).reshape(nk, nv, 3)[-1]
idx = np.fromfile(os.path.join(D, f'{NAME}_lod0_idx.bin'), np.uint32).reshape(-1, 3)
attr = np.fromfile(os.path.join(D, f'{NAME}_lod0_attr.bin'), np.float32).reshape(nv, 2)

# ---- high
mh = bpy.data.meshes.new('BushHigh'); mh.from_pydata(pos.tolist(), [], idx.tolist()); mh.update()
ca = mh.color_attributes.new('maps', 'FLOAT_COLOR', 'POINT')
col = np.zeros((nv, 4), np.float32); col[:, 0] = attr[:, 0]; col[:, 1] = attr[:, 1]; col[:, 3] = 1
ca.data.foreach_set('color', col.ravel())
for p in mh.polygons:
    p.use_smooth = True
UVMODE = opt.get('uv', 'smart'); NR = int(opt.get('nr', 18)); NT = int(opt.get('nt', 64))
if UVMODE == 'grid':
    # each sheet of the sim is a polar grid (rho x theta): lay it out as a disc in its own tile -> ONE island per
    # sheet, no seams at all (not even where theta wraps), so the decimated mesh does not duplicate vertices
    S = nv // (NR * NT); cols = int(math.ceil(math.sqrt(S))); tile = 1.0 / cols
    i = np.arange(nv); s = i // (NR * NT); c = i % NT; rho = attr[:, 1]; th = 2 * np.pi * c / NT
    uvv = np.stack([((s % cols) + 0.5 + 0.47 * rho * np.cos(th)) * tile,
                    ((s // cols) + 0.5 + 0.47 * rho * np.sin(th)) * tile], 1).astype(np.float32)
    uvl = mh.uv_layers.new(name='UVMap')
    lv = np.empty(len(mh.loops), np.int32); mh.loops.foreach_get('vertex_index', lv)
    uvl.data.foreach_set('uv', uvv[lv].ravel())
    print('UV grid', S, 'sheets in', cols, 'x', cols, flush=True)
hi = bpy.data.objects.new('BushHigh', mh); bpy.context.scene.collection.objects.link(hi)

# ---- low: decimate (collapse) evaluated into a new mesh
lo = hi.copy(); lo.data = mh.copy(); lo.name = 'BushLow'; bpy.context.scene.collection.objects.link(lo)
dm = lo.modifiers.new('Dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = RATIO; dm.use_collapse_triangulate = True
dg = bpy.context.evaluated_depsgraph_get()
ml = bpy.data.meshes.new_from_object(lo.evaluated_get(dg))
lo.modifiers.clear(); lo.data = ml
for p in ml.polygons:
    p.use_smooth = True
print('LOW', len(ml.vertices), 'verts', len(ml.polygons), 'faces', flush=True)

# ---- UV
for o in bpy.context.scene.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
if UVMODE != 'grid':
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')

# ---- materials
def img(name):
    im = bpy.data.images.new(name, RES, RES, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color'
    return im
im_n = img(NAME + '_nrm'); im_m = img(NAME + '_maps')
mt_lo = bpy.data.materials.new('LowMat'); mt_lo.use_nodes = True
nt = mt_lo.node_tree; tex = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = tex
lo.data.materials.append(mt_lo)
mt_hi = bpy.data.materials.new('HighMat'); mt_hi.use_nodes = True
nh = mt_hi.node_tree; [nh.nodes.remove(n) for n in list(nh.nodes)]
attrn = nh.nodes.new('ShaderNodeVertexColor'); attrn.layer_name = 'maps'
em = nh.nodes.new('ShaderNodeEmission'); out = nh.nodes.new('ShaderNodeOutputMaterial')
nh.links.new(attrn.outputs['Color'], em.inputs['Color']); nh.links.new(em.outputs['Emission'], out.inputs['Surface'])
hi.data.materials.append(mt_hi)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
sc.render.bake.margin = 8
hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo

def bake(kind, image, **kw):
    tex.image = image
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.003, max_ray_distance=0.01,
                        margin=8, **kw)
    # raw pixels (no colour management, unlike save_render); converted to PNG outside Blender
    px = np.empty(RES * RES * 4, np.float32); image.pixels.foreach_get(px)
    np.save(os.path.join(D, f'{NAME}_{TAG}_{"nrm" if image is im_n else "maps"}.npy'), px.reshape(RES, RES, 4))
    print('BAKED', kind, flush=True)

bake('NORMAL', im_n, normal_space='OBJECT')
bake('EMIT', im_m)

# ---- export low per (vertex, uv)
me = lo.data; uvl = me.uv_layers.active.data
keymap = {}; P = []; UV = []; I = []
for poly in me.polygons:
    tri = []
    for li in poly.loop_indices:
        vi = me.loops[li].vertex_index; uv = uvl[li].uv
        key = (vi, round(uv[0], 6), round(uv[1], 6))
        if key not in keymap:
            keymap[key] = len(P); P.append(me.vertices[vi].co[:]); UV.append((uv[0], 1.0 - uv[1]))
        tri.append(keymap[key])
    for k in range(1, len(tri) - 1):
        I.append((tri[0], tri[k], tri[k + 1]))
np.array(P, np.float32).tofile(os.path.join(D, f'{NAME}_{TAG}_pos.bin'))
np.array(UV, np.float32).tofile(os.path.join(D, f'{NAME}_{TAG}_uv.bin'))
np.array(I, np.uint32).tofile(os.path.join(D, f'{NAME}_{TAG}_idx.bin'))
json.dump(dict(verts=len(P), tris=len(I), res=RES, ratio=RATIO), open(os.path.join(D, f'{NAME}_{TAG}.json'), 'w'))
print('DONE', len(P), 'verts', len(I), 'tris', flush=True)
