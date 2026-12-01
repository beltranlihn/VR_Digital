# reexport_cm.py — reexporta en CENTÍMETROS (UnitScaleFactor = 1, transformaciones identidad) los FBX de un paquete de
# ParaImportar, desde su *_Quest.blend. El .blend se ABRE pero NUNCA se guarda; los FBX originales no se tocan.
#   blender -b <paquete>/<X>_Quest.blend -P reexport_cm.py -- <dir paquete original> <dir salida>
# Cómo: escena en cm (unit scale 0,01) y los DATOS ×100: vértices y formas (Mesh.transform con shape_keys), huesos
# (Armature.transform), ubicaciones de las raíces y las curvas de ubicación de los huesos en cada toma. Después se exporta
# como Hall2 (apply_unit_scale + FBX_SCALE_NONE): con la escena en cm el factor es 1 y nada queda escalado en el archivo.
import bpy, sys, os, glob, json, traceback
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = argv[0], argv[1]
ONLY = argv[2] if len(argv) > 2 else 'todos'   # un SK_* por corrida, o 'estaticos'
R = {'fbx': {}}
S = 100.0


def export(path, objs, anim, actions=None):
    """"All Actions" toma toda acción cuyos canales encajen con los huesos: las ajenas se BORRAN (en memoria; el .blend no
    se guarda y cada esqueleto se exporta en su propia corrida)."""
    if anim and actions is not None:
        keep = {a.name for a in actions}
        for a in list(bpy.data.actions):
            if a.name not in keep:
                bpy.data.actions.remove(a)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
        apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y',
        use_mesh_modifiers=True, mesh_smooth_type='FACE', use_tspace=True, colors_type='NONE',
        add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL',
        bake_anim=anim, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=anim,
        bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
        path_mode='AUTO', embed_textures=False)


try:
    os.makedirs(DST, exist_ok=True)
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    names = [os.path.splitext(os.path.basename(f))[0] for f in sorted(glob.glob(os.path.join(SRC, '*.fbx')))]
    obs = {o.name: o for o in bpy.data.objects}
    # ---- datos ×100
    roots = [o for o in bpy.data.objects if o.parent is None and o.type in ('MESH', 'ARMATURE')]
    done_me, done_arm = set(), set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.name not in done_me:
            if o.data.users > 1:
                R.setdefault('aviso', []).append('malla compartida ' + o.data.name)
            o.data.transform(Matrix.Scale(S, 4), shape_keys=True); done_me.add(o.data.name)
        if o.type == 'ARMATURE' and o.data.name not in done_arm:
            o.data.transform(Matrix.Scale(S, 4)); done_arm.add(o.data.name)
    for o in bpy.data.objects:
        if o.parent is not None:
            # hijos de un esqueleto: su ubicación relativa también pasa a cm
            o.location = o.location * S
            mpi = o.matrix_parent_inverse.copy(); mpi.translation = mpi.translation * S; o.matrix_parent_inverse = mpi
    for o in roots:
        o.location = o.location * S
    nloc = 0
    for a in bpy.data.actions:                     # Blender 5: las curvas viven en capas → tiras → canales
        for ly in a.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path.endswith('.location'):
                            for kp in fc.keyframe_points:
                                kp.co.y *= S; kp.handle_left.y *= S; kp.handle_right.y *= S
                            fc.update(); nloc += 1
    R['curvas_ubicacion'] = nloc
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.01
    for o in bpy.data.objects:
        if o.type == 'ARMATURE':
            if o.animation_data:
                o.animation_data.action = None
            for pb in o.pose.bones:
                pb.matrix_basis = Matrix.Identity(4)
            for k in list(o.keys()):
                if isinstance(o[k], float):
                    o[k] = 0.0
    bpy.context.view_layer.update()
    # ---- cada FBX del paquete
    for nm in names:
        if ONLY != 'todos' and not (nm == ONLY or (ONLY == 'estaticos' and not nm.startswith('SK_'))):
            continue
        path = os.path.join(DST, nm + '.fbx')
        if nm.startswith('SK_'):
            rig = obs.get(nm + '_Rig')
            if rig is None:
                raise RuntimeError('sin esqueleto para ' + nm)
            meshes = [o for o in bpy.data.objects if o.parent == rig and o.type == 'MESH']
            pre = nm.replace('SK_', 'A_')[:-len('_SC')] + '_'           # A_Sensor4_ · A_Contenedor_ · A_HUD2_ ...
            side_l = nm.endswith('_L_SC')
            acts = []
            for a in bpy.data.actions:
                if nm.startswith('SK_Mando2'):
                    if a.name.startswith('A_Mando2') and (('_L_SC' in a.name) == side_l):
                        acts.append(a)
                elif a.name.startswith(pre):
                    acts.append(a)
            if side_l:
                # el FBX original de la mano izquierda nombra sus tomas como la derecha (A_Mando2_Armado_SC ...)
                for a in list(bpy.data.actions):
                    if a not in acts:
                        bpy.data.actions.remove(a)
                for a in acts:
                    a.name = a.name.replace('_L_SC', '_SC')
            export(path, [rig] + meshes, True, acts)
            R['fbx'][nm] = dict(objetos=[rig.name] + [m.name for m in meshes], tomas=[a.name for a in acts])
        elif nm.endswith('_Piezas_SC'):
            pre = nm[:-len('Piezas_SC')]                                   # SM_PaletteTerr4_ · SM_Contenedor_ · SM_HUD2_
            objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent is None and o.name.startswith(pre)]
            export(path, objs, False)
            R['fbx'][nm] = dict(objetos=[o.name for o in objs])
        else:
            o = obs.get(nm)
            if o is None:
                raise RuntimeError('sin objeto para ' + nm)
            export(path, [o], False)
            R['fbx'][nm] = dict(objetos=[o.name])
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('CM_REPORT ' + json.dumps(R, ensure_ascii=False))
# 🔴 este script no guarda el .blend: se cierra sin guardar
