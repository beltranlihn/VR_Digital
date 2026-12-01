import bpy, numpy as np, sys
bpy.ops.mesh.primitive_grid_add(x_subdivisions=20, y_subdivisions=20, size=0.4)
ob = bpy.context.active_object
mod = ob.modifiers.new('Cloth','CLOTH'); s = mod.settings
s.gravity = (0,0,0)
mode = sys.argv[-1]
if mode == 'const':
    s.shrink_min = -0.5
elif mode == 'grav':
    s.gravity = (0,0,-9.8)
elif mode.startswith('vg'):
    w = 1.0 if mode.endswith('1') else 0.0
    g = ob.vertex_groups.new(name='grow'); g.add(list(range(len(ob.data.vertices))), w, 'REPLACE')
    s.vertex_group_shrink = 'grow'; s.shrink_min = -0.5; s.shrink_max = 0.0
sc = bpy.context.scene
def ext(f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = ob.evaluated_get(dg).to_mesh()
    co = np.array([v.co[:] for v in m.vertices]); return np.ptp(co, axis=0)
for f in (1, 10, 30):
    print(mode, 'frame', f, ext(f))
