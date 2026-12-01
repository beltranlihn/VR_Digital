# compare_uv_normales.py — original (m) contra nuevo (cm) de un FBX: caja armada, UV de todas las capas, normales por
# esquina (en reposo), formas y tomas. Blender limpio por cada archivo.
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; ORIG, NEW = a
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p)
    for o in bpy.data.objects:
        if o.type == 'ARMATURE':
            if o.animation_data: o.animation_data.action = None
            for pb in o.pose.bones: pb.matrix_basis.identity()
    ms = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name)
    for o in ms:
        if o.data.shape_keys:
            if o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value = 0.0
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for o in ms:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        co = np.array([o.matrix_world @ v.co for v in me.vertices])
        cn = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', cn)
        uvs = {}
        for L in me.uv_layers:
            u = np.zeros(len(me.loops) * 2); L.data.foreach_get('uv', u); uvs[L.name] = u
        out[o.name] = dict(caja=(co.max(0) - co.min(0)) * 100, cn=cn.reshape(-1, 3), uvs=uvs,
                           formas=len(o.data.shape_keys.key_blocks) - 1 if o.data.shape_keys else 0)
        ev.to_mesh_clear()
    # caja al final de la toma de armado
    arm = next((x for x in bpy.data.objects if x.type == 'ARMATURE'), None)
    if arm is not None:
        act = next((x for x in bpy.data.actions if x.name.endswith('Armado_SC') and 'Desarmado' not in x.name and x.name.startswith(arm.name)), None)
        kact = [x for x in bpy.data.actions if x.name.endswith('Armado_SC') and 'Desarmado' not in x.name and not x.name.startswith(arm.name)]
        if act:
            arm.animation_data_create(); arm.animation_data.action = act
            sl = list(act.slots)
            if sl: arm.animation_data.action_slot = sl[0]
            for o in ms:
                if o.data.shape_keys:
                    for ka in kact:
                        if ka.name.split('|')[0] == o.data.shape_keys.name:
                            o.data.shape_keys.animation_data_create(); o.data.shape_keys.animation_data.action = ka
                            s2 = list(ka.slots)
                            if s2: o.data.shape_keys.animation_data.action_slot = s2[0]
            bpy.context.scene.frame_set(int(round(act.frame_range[1])))
            dg = bpy.context.evaluated_depsgraph_get()
            for o in ms:
                ev = o.evaluated_get(dg); me = ev.to_mesh(); co = np.array([o.matrix_world @ v.co for v in me.vertices])
                out[o.name]['caja_armado'] = (co.max(0) - co.min(0)) * 100; ev.to_mesh_clear()
    tomas = sorted({x.name.split('|')[-1]: [int(round(f)) for f in x.frame_range] for x in bpy.data.actions}.items())
    return out, tomas
o1, t1 = load(ORIG); o2, t2 = load(NEW)
r = {'tomas_iguales': t1 == t2, 'tomas': t2}
for k in o2:
    A, B = o1[k], o2[k]
    r[k] = dict(caja_cm=[round(float(x), 2) for x in B['caja']], caja_armado_cm=[round(float(x), 2) for x in B.get('caja_armado', B['caja'])],
                caja_armado_orig_cm=[round(float(x), 2) for x in A.get('caja_armado', A['caja'])], formas=[A['formas'], B['formas']],
                uv=list(B['uvs']), uv_dif_max=max(float(np.abs(A['uvs'][n] - B['uvs'][n]).max()) for n in B['uvs']),
                normal_dif_max_grados=round(float(np.degrees(np.arccos(np.clip((A['cn'] * B['cn']).sum(1), -1, 1))).max()), 4))
print('CUN ' + json.dumps(r))
