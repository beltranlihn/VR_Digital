import bpy, os, sys, json, math, traceback
import numpy as np
from mathutils import Vector, Euler
R = {}
try:
    argv = sys.argv[sys.argv.index('--') + 1:]
    D, OUT = argv[0], argv[1]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    obs = {}
    for nm in ['qc_cage_body_R_fit', 'qc_cage_trigger_R_fit']:
        bpy.ops.wm.obj_import(filepath=os.path.join(D, nm + '.obj'), forward_axis='Y', up_axis='Z')
        ob = bpy.context.selected_objects[0]
        m = ob.modifiers.new('sub', 'SUBSURF'); m.levels = 3; m.render_levels = 3
        for p in ob.data.polygons: p.use_smooth = True
        obs[nm] = ob
    dg = bpy.context.evaluated_depsgraph_get()
    for nm, ob in obs.items():
        me = ob.evaluated_get(dg).to_mesh()
        co = np.array([v.co[:] for v in me.vertices])
        R[nm] = dict(n=len(co), mn=co.min(0).round(4).tolist(), mx=co.max(0).round(4).tolist())
    # compare with final limit mesh
    fin = np.array([list(map(float, l.split()[1:4])) for l in open(os.path.join(D, 'qc_body_R_final.obj')) if l.startswith('v ')])
    me = obs['qc_cage_body_R_fit'].evaluated_get(dg).to_mesh()
    co = np.array([v.co[:] for v in me.vertices])
    from mathutils.kdtree import KDTree
    kd = KDTree(len(co))
    for i, c in enumerate(co): kd.insert(c, i)
    kd.balance()
    d = [kd.find(Vector(p))[2] for p in fin[::7]]
    R['dist_final_to_sub3_mm'] = [round(float(np.median(d)) * 1000, 3), round(float(np.max(d)) * 1000, 3)]
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 700, 700
    mat = bpy.data.materials.new('m'); mat.use_nodes = True
    for ob in obs.values(): ob.data.materials.append(mat)
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.2, 0.22, 0.27, 1)
    L = bpy.data.lights.new('L', 'SUN'); L.energy = 3; lo = bpy.data.objects.new('L', L); sc.collection.objects.link(lo); lo.rotation_euler = (0.6, 0.3, 0.8)
    cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.type = 'ORTHO'; cd.ortho_scale = 0.16
    ctr = Vector((0.005, 0.02, -0.03))
    views = {'px': (1, 0, 0), 'nx': (-1, 0, 0), 'py': (0, 1, 0), 'ny': (0, -1, 0), 'pz': (0, 0, 1), 'nz': (0, 0, -1), 'iso': (0.6, -0.6, 0.5)}
    for k, dv in views.items():
        dv = Vector(dv).normalized()
        cam.location = ctr + dv * 0.5
        up = 'Y' if abs(dv.z) < 0.9 else 'Y'
        cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y' if abs(dv.z) < 0.9 else 'X').to_euler() if abs(dv.z) < 0.9 else (-dv).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, f'probe_{k}.png')
        bpy.ops.render.render(write_still=True)
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('PROBE ' + json.dumps(R))
