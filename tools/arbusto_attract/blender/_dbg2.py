import bpy, numpy as np, sys
mode = sys.argv[-1]
bpy.ops.mesh.primitive_grid_add(x_subdivisions=20, y_subdivisions=20, size=0.4)
ob = bpy.context.active_object
mod = ob.modifiers.new('Cloth','CLOTH'); s = mod.settings
s.gravity = (0,0,0)
if mode in ('anim', 'animdyn'):
    s.shrink_min = 0.0; s.keyframe_insert('shrink_min', frame=1)
    s.shrink_min = -0.5; s.keyframe_insert('shrink_min', frame=20)
    if mode == 'animdyn':
        s.use_dynamic_mesh = True
if mode == 'pin':
    s.shrink_min = -0.5
    g = ob.vertex_groups.new(name='pin'); g.add([0, 1, 2], 1.0, 'REPLACE'); s.vertex_group_mass = 'pin'
sc = bpy.context.scene
for f in range(1, 41):
    sc.frame_set(f)
    if f in (1, 10, 20, 40):
        dg = bpy.context.evaluated_depsgraph_get(); m = ob.evaluated_get(dg).to_mesh()
        co = np.array([v.co[:] for v in m.vertices]); print(mode, 'frame', f, np.round(np.ptp(co, axis=0), 3), 'shrink', round(s.shrink_min, 3))
