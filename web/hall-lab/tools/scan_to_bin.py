# scan_to_bin.py — the hand-scan platform (ParaImportar/PlataformaEscaneo/SM_ScanPlat_SC.fbx) for the Hall Lab: one
# float32 record per triangle corner (lab meters: x, y up, z toward the person · normal · uv0 · d (cm) · zone).
#   blender -b --factory-startup -P scan_to_bin.py -- <SM_ScanPlat_SC.fbx> <out.bin>
import bpy, sys, json, struct, traceback
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01
    bpy.ops.import_scene.fbx(filepath=SRC)
    ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    M = ob.matrix_world
    Mn = M.to_3x3().inverted().transposed()
    uvs = [l.data for l in me.uv_layers]
    cn = me.corner_normals
    rec = []
    lo = [1e9] * 3; hi = [-1e9] * 3
    for t in me.loop_triangles:
        for li in t.loops:
            v = M @ me.vertices[me.loops[li].vertex_index].co
            n = (Mn @ cn[li].vector).normalized()
            p = (v.x / 100, v.z / 100, -v.y / 100)               # Blender cm (x, -Y, Z of Unreal) -> lab m (x, y up, z to the person)
            nn = (n.x, n.z, -n.y)
            u0 = uvs[0][li].uv if len(uvs) > 0 else (0, 0)
            d = uvs[1][li].uv[0] if len(uvs) > 1 else 0
            z = uvs[2][li].uv[0] if len(uvs) > 2 else 0
            rec.append((*p, *nn, u0[0], u0[1], d, z))
            for k in range(3): lo[k] = min(lo[k], p[k]); hi[k] = max(hi[k], p[k])
    with open(OUT, 'wb') as f:
        for r in rec: f.write(struct.pack('<10f', *r))
    print('REPORT', json.dumps({'corners': len(rec), 'uv': [l.name for l in me.uv_layers], 'box_m': [round(hi[k] - lo[k], 4) for k in range(3)], 'lo': lo, 'hi': hi}))
except BaseException:
    print('REPORT', json.dumps({'error': traceback.format_exc()}))
