# TK-56: reimporta cada SM_MindClaroRep_*_SC.fbx en un Blender limpio (escena en cm) y mide: unidad del FBX, caja en cm,
# triangulos, canales UV y que UV2.y (longitud de onda) divide al periodo.
import bpy, sys, os, glob, json, struct
import numpy as np
D = os.path.abspath(sys.argv[sys.argv.index('--') + 1]); PER = 24.0
def unit(p):
    b = open(p, 'rb').read(); i = b.find(b'UnitScaleFactor'); j = b.find(b'D', i + 15, i + 75)
    return struct.unpack('<d', b[j + 1:j + 9])[0]
out = {}
for f in sorted(glob.glob(os.path.join(D, 'SM_MindClaroRep_*_SC.fbx'))):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length = 0.01
    bpy.ops.import_scene.fbx(filepath=f)
    o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
    me = o.data; me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); M = np.array(o.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; co *= bpy.context.scene.unit_settings.scale_length * 100.0
    uv2 = np.empty(len(me.loops) * 2); me.uv_layers['UV2'].data.foreach_get('uv', uv2); lam = np.unique(np.round(uv2[1::2], 3))
    out[os.path.basename(f)] = dict(unit=unit(f), tris=len(me.loop_triangles), verts=len(me.vertices), uv=[u.name for u in me.uv_layers],
                                    bmin_cm=[round(float(x)) for x in co.min(0)], bmax_cm=[round(float(x)) for x in co.max(0)],
                                    lam_m=lam.tolist(), lam_divides=bool(all(abs(PER / l - round(PER / l)) < 1e-3 for l in lam)),
                                    custom_normals=me.has_custom_normals, mb=round(os.path.getsize(f) / 1e6, 2))
out['_total_tris'] = sum(v['tris'] for v in out.values() if isinstance(v, dict))
json.dump(out, open(os.path.join(D, 'verificacion.json'), 'w'), indent=1)
print('VER', json.dumps(out))
