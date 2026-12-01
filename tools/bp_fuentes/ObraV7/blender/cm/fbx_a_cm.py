# fbx_a_cm.py — pasa a CENTÍMETROS (UnitScaleFactor 1, transformaciones identidad) un FBX de MALLAS ESTÁTICAS que vino en
# metros y sin .blend. Import en un Blender limpio → datos ×100 → escena en cm → export como Hall2 (FBX_SCALE_NONE), con los
# mismos ejes, sin aplicar modificadores, conservando UV (todas las capas), normales y color de vértice.
# No sirve para esqueletos (para eso, reexport_cm.py desde el .blend).
#   blender -b --factory-startup -P fbx_a_cm.py -- <fbx origen> <fbx destino>
import bpy, sys, json, traceback
from mathutils import Matrix
a = sys.argv[sys.argv.index('--') + 1:]; SRC, DST = a
R = {}
try:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=SRC)
    obs = list(bpy.data.objects)
    if any(o.type == 'ARMATURE' for o in obs):
        raise RuntimeError('trae esqueleto: usar reexport_cm.py con el .blend')
    ms = [o for o in obs if o.type == 'MESH']
    done = set()
    for o in ms:
        # hornear la transformación del objeto (escala de unidades incluida) en los datos y pasarlos a cm
        if o.data.name not in done:
            o.data.transform(Matrix.Scale(100.0, 4) @ o.matrix_world); done.add(o.data.name)
        o.matrix_world = Matrix.Identity(4)
    for o in obs:
        if o.type != 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 0.01
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.hide_set(False); o.select_set(o in ms)
    bpy.context.view_layer.objects.active = ms[0]
    bpy.ops.export_scene.fbx(filepath=DST, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, global_scale=1.0,
                             apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y', use_mesh_modifiers=False,
                             mesh_smooth_type='FACE', use_tspace=False, colors_type='SRGB', bake_anim=False,
                             path_mode='AUTO', embed_textures=False)
    R = dict(ok=True, mallas=[o.name for o in ms], uv=[u.name for u in ms[0].data.uv_layers],
             colores=[c.name for c in ms[0].data.color_attributes])
except BaseException:
    R['error'] = traceback.format_exc()
print('FC ' + json.dumps(R))
