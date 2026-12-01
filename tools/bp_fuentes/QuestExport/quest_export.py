# quest_export.py — piezas comunes para dejar un objeto de Blender LISTO PARA IMPORTAR en Unreal (Quest 3):
#   malla baja (decimada desde la alta) · UV de un atlas · horneado alta→baja (color, normal DirectX, máscara)
#   · esqueleto rígido + animaciones por cuadro (armado / desarmado) · FBX · verificación (reimporta y renderiza).
# Lo usan gen_palette_terrazas4.py (PAL_EXPORT=1) y gen_sensor_v4.py (S4_EXPORT=1). Corre dentro de Blender 5.2.
import bpy, math, os, json, time
import numpy as np
from mathutils import Matrix, Vector, Quaternion

FPS = 60


def tri_count(me):
    lt = np.zeros(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get('loop_total', lt)
    return int((lt - 2).sum())


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def decimate_copy(src, name, target_tris):
    """Copia decimada (colapso + triangulado). Los atributos de punto se interpolan con la geometría."""
    n0 = tri_count(src.data)
    tmp = link(bpy.data.objects.new('__dec_' + name, src.data))
    tmp.matrix_world = src.matrix_world.copy()
    mod = tmp.modifiers.new('dec', 'DECIMATE')
    mod.decimate_type = 'COLLAPSE'
    mod.ratio = min(1.0, target_tris / max(1, n0))
    mod.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.name = name
    bpy.data.objects.remove(tmp, do_unlink=True)
    ob = link(bpy.data.objects.new(name, me))
    ob.matrix_world = src.matrix_world.copy()
    return ob, n0, tri_count(me)


def set_point_attr(ob, name, values):
    me = ob.data
    if name in me.attributes:
        me.attributes.remove(me.attributes[name])
    at = me.attributes.new(name, 'FLOAT', 'POINT')
    v = np.broadcast_to(np.asarray(values, dtype=np.float32), (len(me.vertices),)).copy()
    at.data.foreach_set('value', v)


def get_point_attr(me, name):
    v = np.zeros(len(me.vertices), dtype=np.float32)
    me.attributes[name].data.foreach_get('value', v)
    return v


def get_co(me):
    c = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get('co', c)
    return c.reshape(-1, 3)


def set_co(me, co):
    me.vertices.foreach_set('co', np.asarray(co, dtype=np.float32).ravel())
    me.update()


def select_only(obs, active=None):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.hide_set(False)
        o.select_set(True)
    if active is not None:
        bpy.context.view_layer.objects.active = active


def join(obs, name):
    """Une las piezas (en espacio mundo) en un solo objeto con transformación identidad."""
    for o in obs:
        o.data = o.data.copy()
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
    select_only(obs, obs[0])
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


def unwrap(ob, margin=0.004):
    select_only([ob], ob)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0)
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.data.uv_layers[0].name = 'UV0'


def add_piece_uv(ob, piece_id):
    """Canal UV1 = (PieceId, 0): identifica cada pieza en el material (selección, etc.). Exacto, sin conversión de color."""
    me = ob.data
    uv = me.uv_layers.get('PieceId') or me.uv_layers.new(name='PieceId')
    pid = np.asarray(piece_id, dtype=np.float32)
    cv = np.zeros(len(me.loops), dtype=np.int32)
    me.loops.foreach_get('vertex_index', cv)
    data = np.zeros((len(me.loops), 2), dtype=np.float32)
    data[:, 0] = pid[cv] if pid.ndim else pid
    uv.data.foreach_set('uv', data.ravel())


def bake_material(ob, name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    node = m.node_tree.nodes.new('ShaderNodeTexImage')
    node.name = 'BAKE_IMG'
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return m


def new_image(name, size, data=True):
    img = bpy.data.images.new(name, size, size, alpha=True, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    return img


def bake(low, highs, img, btype, extrusion, maxray, pass_filter=None, margin=16):
    for o in highs + [low]:
        o.hide_render = False
        o.hide_viewport = False
    select_only(highs + [low], low)
    nt = low.active_material.node_tree
    n = nt.nodes['BAKE_IMG']
    n.image = img
    nt.nodes.active = n
    kw = dict(type=btype, use_selected_to_active=True, cage_extrusion=extrusion, max_ray_distance=maxray,
              margin=margin, margin_type='EXTEND', use_clear=True, target='IMAGE_TEXTURES')
    if pass_filter:
        kw['pass_filter'] = pass_filter
    if btype == 'NORMAL':
        kw.update(normal_space='TANGENT', normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z')
    bpy.ops.object.bake(**kw)


def pixels(img):
    px = np.zeros(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(img.size[1], img.size[0], 4)


def save_png(img, path, px=None):
    if px is not None:
        img.pixels.foreach_set(np.asarray(px, dtype=np.float32).ravel())
        img.update()
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()


def emission_override(ob, build):
    """Cambia temporalmente el material de un objeto alto por una emisión (para hornear máscaras). Devuelve cómo restaurar."""
    old = [m for m in ob.data.materials]
    m = bpy.data.materials.new('__emit_' + ob.name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for nn in list(nt.nodes):
        if nn.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(nn)
    out = next(nn for nn in nt.nodes if nn.type == 'OUTPUT_MATERIAL')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 1.0
    build(nt, em)
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    # 🔴 reemplazar slot por slot: materials.clear() BORRA el material_index de cada cara (todas quedan en el slot 0)
    if not old:
        ob.data.materials.append(m)
    for i in range(len(old)):
        ob.data.materials[i] = m
    def restore():
        for i, mm in enumerate(old):
            ob.data.materials[i] = mm
    return restore


def emit_const(rgb):
    def b(nt, em):
        em.inputs['Color'].default_value = (*rgb, 1.0)
    return b


# ------------------------------------------------------------------ esqueleto y animación
def build_rig(name, bones):
    """bones: lista de dict(name, matrix (4x4, espacio armadura, sin escala), length, parent). El primero es la raíz."""
    arm = bpy.data.armatures.new(name)
    ob = link(bpy.data.objects.new(name, arm))
    select_only([ob], ob)
    bpy.ops.object.mode_set(mode='EDIT')
    for b in bones:
        eb = arm.edit_bones.new(b['name'])
        eb.head = (0, 0, 0)
        eb.tail = (0, b.get('length', 0.01), 0)
        eb.matrix = b['matrix']
        if b.get('parent'):
            eb.parent = arm.edit_bones[b['parent']]
        eb.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return ob


def skin(mesh_ob, rig, weights):
    """weights: dict bone -> array por vértice (se escriben solo los > 0)."""
    mesh_ob.vertex_groups.clear()
    for bn, w in weights.items():
        vg = mesh_ob.vertex_groups.new(name=bn)
        w = np.asarray(w)
        idx = np.nonzero(w > 1e-5)[0]
        for val in np.unique(np.round(w[idx], 6)):
            sel = idx[np.round(w[idx], 6) == val]
            vg.add(sel.tolist(), float(val), 'REPLACE')
    mod = mesh_ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = rig
    mesh_ob.parent = rig


def key_action(rig, action_name, n_frames, pose_at, order, props_at=None):
    """pose_at(frame) -> dict bone -> matriz 4x4 en espacio armadura. Se clava cada cuadro (rotación cuaternión continua)."""
    act = bpy.data.actions.new(action_name)
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    prev = {}
    for f in range(n_frames + 1):
        mats = pose_at(f)
        for level in order:
            for bn in level:
                rig.pose.bones[bn].matrix = mats[bn]
            bpy.context.view_layer.update()
        if props_at is not None:
            for pr, val in props_at(f).items():
                rig[pr] = float(val)
                rig.keyframe_insert(f'["{pr}"]', frame=f, group='morphs')
        for bn in mats:
            pb = rig.pose.bones[bn]
            q = pb.rotation_quaternion.copy()
            if bn in prev and q.dot(prev[bn]) < 0:
                q.negate()
                pb.rotation_quaternion = q
            prev[bn] = q.copy()
            pb.keyframe_insert('location', frame=f, group=bn)
            pb.keyframe_insert('rotation_quaternion', frame=f, group=bn)
            pb.keyframe_insert('scale', frame=f, group=bn)
    rig.animation_data.action = None
    return act


def export_fbx(path, objs, anim=True):
    select_only(objs, objs[0])
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y',
        use_mesh_modifiers=True, mesh_smooth_type='FACE', use_tspace=True, colors_type='NONE',
        add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', armature_nodetype='NULL',
        bake_anim=anim, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=anim,
        bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
        path_mode='AUTO', embed_textures=False)


def smooth(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def prog(t, t0, t1):
    return min(1.0, max(0.0, (t - t0) / (t1 - t0)))


def back(p, k):
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2
