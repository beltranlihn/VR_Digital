# diag_lines.py — dibuja las juntas candidatas sobre la forma del mando para elegirlas (render plano, sin luces).
import bpy, os, sys, json, math, traceback
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mv_fields as mf
R = {}
try:
    argv = sys.argv[sys.argv.index('--') + 1:]
    D, OUT = argv[0], argv[1]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.obj_import(filepath=os.path.join(D, 'qc_cage_body_R_fit.obj'), forward_axis='Y', up_axis='Z')
    ob = bpy.context.selected_objects[0]
    m = ob.modifiers.new('sub', 'SUBSURF'); m.levels = 3
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    ob = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    P = np.array([v.co[:] for v in me.vertices])
    F = mf.frames(P)
    n_cap, c_cap = F['cap']; a, cH, tmax = F['axis']; side = F['side']; fwd = F['fwd']
    R['axis'] = a.round(3).tolist(); R['cH_mm'] = (cH * 1000).round(1).tolist(); R['tmax_mm'] = round(tmax * 1000, 1)
    R['fwd'] = fwd.round(3).tolist(); R['side'] = side.round(3).tolist()
    planes = {
        'cap': (n_cap, c_cap, (1, 0.1, 0.1)),
        'end': (mf.rot(a, side, 18), cH + a * (tmax - 0.015), (0.1, 1, 0.2)),
        'mid': (mf.rot(a, side, -12), cH + a * (tmax - 0.042), (0.2, 0.4, 1)),
        'lr': (side, cH, (1, 0.9, 0.1)),
    }
    col = np.ones((len(P), 3)) * 0.85
    for k, (n, c, rgb) in planes.items():
        d = (P - c) @ mf.nrm(n)
        sel = np.abs(d) < 0.0006
        col[sel] = rgb
    h = (P - c_cap) @ n_cap
    col[h > 0.0006] *= np.array((0.75, 0.8, 0.95))
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.hstack([col, np.ones((len(P), 1))]).astype(np.float32).ravel())
    mat = bpy.data.materials.new('m')
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
    mx.inputs[1].default_value = -0.45; mx.inputs[2].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], mx.inputs[0])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    nt.links.new(at.outputs['Color'], mul.inputs[6])
    nt.links.new(mx.outputs[0], mul.inputs[7])
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(mul.outputs[2], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    me.materials.append(mat)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 600, 600
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('W'); sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.055, 0.07, 1)
    cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.type = 'ORTHO'; cd.ortho_scale = 0.15
    ctr = Vector((0.006, 0.018, -0.028))
    views = {'tres_cuartos': (-0.55, -0.6, 0.65), 'lado_ext': (1, 0.05, 0.1), 'lado_int': (-1, 0.05, 0.1),
             'frente': (0.05, -1, -0.25), 'atras': (0.0, 1, 0.3), 'abajo': (0.25, -0.35, -1)}
    for k, dv in views.items():
        dv = Vector(dv).normalized()
        cam.location = ctr + dv * 0.5
        cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, f'diag_{k}.png')
        bpy.ops.render.render(write_still=True)
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('DIAG ' + json.dumps(R))
