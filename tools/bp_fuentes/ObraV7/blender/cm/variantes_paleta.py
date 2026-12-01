# variantes_paleta.py — dos variantes de prueba del SK de la paleta para ver si UE 5.8 conserva los morphs plano_*.
#   blender -b <COPIA de PaletteTerrazas4_Quest.blend> -P variantes_paleta.py -- <dir variantes> <fbx|glb>
# Nunca guarda el .blend. (a) fbx: cm, malla triangulada, sin custom normals, sin modificadores aplicados; las formas
#     siguen con drivers (como el original). (b) glb: metros (glTF = metros; el importador de UE convierte), mismas
#     formas y tomas como morph targets glTF.
import bpy, bmesh, sys, os, json, traceback
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
DST, MODE = argv[0], argv[1]
R = {'modo': MODE}
S = 100.0
try:
    os.makedirs(DST, exist_ok=True)
    bpy.context.view_layer.update()
    rig = bpy.data.objects['SK_PaletteTerr4_SC_Rig']
    ob = bpy.data.objects['SK_PaletteTerr4_SC']
    me = ob.data
    key = me.shape_keys
    names = [kb.name for kb in key.key_blocks[1:]]
    # quitar las tomas ajenas (no hay) y quedarnos con las 2 de la paleta
    acts = [a for a in bpy.data.actions if a.name.startswith('A_PaletteTerr4_')]
    R['tomas'] = [a.name for a in acts]
    key_acts, vals = {}, {}
    if MODE == 'glb':   # en el FBX las formas siguen con drivers (así salieron sus curvas en el original)
        # 1) la toma de formas, BAKEADA: evaluar los drivers (props m_* del esqueleto) cuadro a cuadro y clavar el valor
        drv_paths = {}
        for fc in key.animation_data.drivers if key.animation_data else []:
            drv_paths[fc.data_path] = fc.driver.variables[0].targets[0].data_path
        vals = {}
        for a in acts:
            rig.animation_data_create(); rig.animation_data.action = a
            sl = list(getattr(a, 'slots', []))
            if sl:
                rig.animation_data.action_slot = sl[0]
            f0, f1 = [int(round(x)) for x in a.frame_range]
            vals[a.name] = (f0, f1, {})
            for f in range(f0, f1 + 1):
                bpy.context.scene.frame_set(f)
                for kb in key.key_blocks[1:]:
                    vals[a.name][2].setdefault(kb.name, []).append(float(kb.value))
        rig.animation_data.action = None
        if key.animation_data:
            for fc in list(key.animation_data.drivers):
                key.animation_data.drivers.remove(fc)
        for kb in key.key_blocks[1:]:
            kb.value = 0.0
        key_acts = {}
        for a in acts:
            f0, f1, vv = vals[a.name]
            ka = bpy.data.actions.new(a.name)          # mismo nombre que la toma del esqueleto (glTF las une por nombre)
            ka.use_fake_user = True
            key.animation_data_create(); key.animation_data.action = ka
            for nm, seq in vv.items():
                kb = key.key_blocks[nm]
                for i, v in enumerate(seq):
                    kb.value = v
                    kb.keyframe_insert('value', frame=f0 + i)
            key.animation_data.action = None
            key_acts[a.name] = ka
        for kb in key.key_blocks[1:]:
            kb.value = 0.0
        R['formas'] = len(names)
        R['curvas_formas_rango'] = {a: [round(min(min(s) for s in vals[a][2].values()), 3), round(max(max(s) for s in vals[a][2].values()), 3)] for a in vals}
    # 2) malla triangulada (bmesh conserva las capas de formas) y sin custom normals
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(me); bm.free(); me.update()
    R['tenia_custom_normals'] = bool(me.has_custom_normals)
    if me.has_custom_normals:
        for nm_ in ('custom_normal', 'sharp_face'):
            pass
        try:
            me.normals_split_custom_set([])
        except BaseException:
            ca = me.attributes.get('custom_normal')
            if ca:
                me.attributes.remove(ca)
    R['custom_normals_despues'] = bool(me.has_custom_normals)
    R['tris'] = len(me.polygons)
    R['modificadores'] = [m.type for m in ob.modifiers]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    if MODE == 'fbx':
        # escena en cm + datos ×100 (como import_cm)
        me.transform(Matrix.Scale(S, 4), shape_keys=True)
        rig.data.transform(Matrix.Scale(S, 4))
        for a in acts:
            for ly in a.layers:
                for st in ly.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            if fc.data_path.endswith('.location'):
                                for kp in fc.keyframe_points:
                                    kp.co.y *= S; kp.handle_left.y *= S; kp.handle_right.y *= S
                                fc.update()
        bpy.context.scene.unit_settings.scale_length = 0.01
        for a in list(bpy.data.actions):                 # solo las tomas de la paleta (esqueleto + formas)
            if not a.name.startswith('A_PaletteTerr4_'):
                bpy.data.actions.remove(a)
        for pb in rig.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
        rig.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = rig
        path = os.path.join(DST, 'SK_PaletteTerr4_SC.fbx')
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
            apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y',
            use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True, colors_type='NONE',
            add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL',
            bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=True,
            bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
            path_mode='AUTO', embed_textures=False)
    else:
        rig.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = rig
        # una pista NLA por toma, con la del esqueleto y la de las formas juntas (el glTF las une por nombre)
        for o_, getter in ((rig, lambda n: next(a for a in acts if a.name == n)), (key, lambda n: key_acts[n])):
            o_.animation_data_create()
            for n in [a.name for a in acts]:
                tr = o_.animation_data.nla_tracks.new(); tr.name = n
                st = tr.strips.new(n, 0, getter(n))
            o_.animation_data.action = None
        path = os.path.join(DST, 'SK_PaletteTerr4_SC.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True,
                                  export_apply=False, export_skins=True, export_def_bones=False,
                                  export_morph=True, export_morph_normal=True, export_morph_animation=True,
                                  export_try_sparse_sk=False, export_animations=True, export_animation_mode='NLA_TRACKS',
                                  export_force_sampling=True, export_optimize_animation_size=False,
                                  export_materials='EXPORT', export_image_format='NONE' if False else 'AUTO',
                                  export_texcoords=True, export_normals=True, export_tangents=False)
    R['archivo'] = path
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('VAR_REPORT ' + json.dumps(R, ensure_ascii=False))
