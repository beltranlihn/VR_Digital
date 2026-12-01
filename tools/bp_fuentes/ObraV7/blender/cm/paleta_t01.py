# paleta_t01.py — aislar por qué en UE el plato muestra surcos a t = 0,1 s. Corre sobre una COPIA del .blend del paquete.
#   blender -b <copia> -P paleta_t01.py -- <dir salida>
# (a) geometría a t = 0,1 s (formas con sus valores de ese cuadro) · (b) formas en 0 (relieve completo), misma pose ·
# (c) geometría de (a) con las NORMALES de (b): lo que se vería si el motor deforma las posiciones pero no las normales.
# Material gris neutro, cámara del video aprobado ('tres_cuartos'). Nunca guarda el .blend.
import bpy, sys, os, json, math, traceback
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
R = {}


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


try:
    os.makedirs(OUT, exist_ok=True)
    sc = bpy.context.scene
    rig = bpy.data.objects['SK_PaletteTerr4_SC_Rig']; ob = bpy.data.objects['SK_PaletteTerr4_SC']
    for o in bpy.data.objects:
        o.hide_render = o not in (ob,)
    key = ob.data.shape_keys
    act = bpy.data.actions['A_PaletteTerr4_Armado_SC']
    rig.animation_data_create(); rig.animation_data.action = act
    sl = list(act.slots)
    if sl:
        rig.animation_data.action_slot = sl[0]
    F = 6                                         # 0,1 s a 60 fps (la toma empieza en el cuadro 0)
    sc.frame_set(F)
    dg = bpy.context.evaluated_depsgraph_get()

    def snap(name):
        ev = ob.evaluated_get(dg); m = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        m.name = name; return m
    w_t = {kb.name: round(kb.value, 3) for kb in key.key_blocks[1:]}
    R['pesos_t01'] = w_t
    R['escala_root_t01'] = round(rig.pose.bones['root'].matrix.to_scale()[0], 3)
    me_a = snap('A_t01')
    # (b): formas en 0
    drv = key.animation_data.drivers if key.animation_data else []
    for fc in drv:
        fc.mute = True
    for kb in key.key_blocks[1:]:
        kb.value = 0.0
    dg.update(); sc.frame_set(F); dg = bpy.context.evaluated_depsgraph_get()
    me_b = snap('B_t01_relieve')
    # medidas (cm, en el tamaño de t = 0,1 s y en el tamaño final)
    def co(m):
        c = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', c); return c.reshape(-1, 3)
    A, Bv = co(me_a), co(me_b)
    s = R['escala_root_t01']
    d = np.linalg.norm(A - Bv, axis=1)
    R['relieve_quitado_a_t01_cm'] = dict(max=round(float(d.max()) * 100, 3), en_tamano_final=round(float(d.max()) * 100 / s, 3))
    # profundidad por forma (en la base, tamaño final) = delta máximo de cada plano_*
    base = np.zeros(len(ob.data.vertices) * 3); key.key_blocks[0].data.foreach_get('co', base); base = base.reshape(-1, 3)
    per = {}
    for kb in key.key_blocks[1:]:
        c = np.zeros(len(ob.data.vertices) * 3); kb.data.foreach_get('co', c)
        dd = c.reshape(-1, 3) - base
        per[kb.name] = dict(max_cm=round(float(np.abs(dd[:, 2]).max()) * 100, 3), vertices=int((np.abs(dd[:, 2]) > 1e-4).sum()))
    R['por_forma_tamano_final'] = per
    # relieve que QUEDA en (a): comparar (a) con la base aplanada con TODAS las formas en su peso
    flat = base.copy()
    for kb in key.key_blocks[1:]:
        c = np.zeros(len(ob.data.vertices) * 3); kb.data.foreach_get('co', c)
        flat += w_t[kb.name] * (c.reshape(-1, 3) - base)
    R['nota'] = 'con los pesos de t=0,1 (todos 1, rampa 1) la base menos las formas es el domo liso'
    R['pesos_distintos_de_1'] = {k: v for k, v in w_t.items() if abs(v - 1) > 1e-3}
    # normales de (b) para (c)
    me_b.calc_normals_split() if hasattr(me_b, 'calc_normals_split') else None
    nb = np.zeros(len(me_b.loops) * 3); me_b.corner_normals.foreach_get('vector', nb)
    me_c = me_a.copy(); me_c.name = 'C_t01_normales_del_relieve'
    me_c.normals_split_custom_set(nb.reshape(-1, 3).tolist())
    # escena de render
    for o in bpy.data.objects:
        o.hide_render = True
    gray = bpy.data.materials.new('GRIS'); gray.use_nodes = True
    bs = next(n for n in gray.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (0.6, 0.6, 0.6, 1); bs.inputs['Roughness'].default_value = 0.6
    objs = {}
    for tag, m in (('a_t01_geometria', me_a), ('b_t01_formas_en_0', me_b), ('c_t01_geom_a_normales_b', me_c)):
        m.materials.clear(); m.materials.append(gray)
        for p in m.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(tag, m); sc.collection.objects.link(o); o.matrix_world = ob.matrix_world.copy()
        o.hide_render = True; objs[tag] = o
    sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for dv in pf.devices:
            dv.use = True
        sc.cycles.device = 'GPU'
    except BaseException:
        pass
    sc.cycles.samples = 32; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 640, 480
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs['Color'].default_value = (0.04, 0.045, 0.06, 1)
    for nm, loc, en in (('KEY', (-0.5, -0.45, 0.6), 3.0), ('FILL', (0.6, -0.35, 0.15), 0.6), ('RIM', (0.2, 0.65, 0.35), 1.5)):
        L = bpy.data.lights.new(nm, 'AREA'); L.size = 0.6; L.energy = en
        lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo); lo.location = loc; look_at(lo, (0, 0, 0.01))
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (0.0, -1.0, 0.82); look_at(cam, (0.0, 0.008, 0.006)); cd.lens = 78
    for tag, o in objs.items():
        for oo in objs.values():
            oo.hide_render = oo is not o
        sc.render.filepath = os.path.join(OUT, f'paleta_{tag}.png'); bpy.ops.render.render(write_still=True)
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
with open(os.path.join(OUT, 'paleta_t01.json'), 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('T01 ' + json.dumps(R, ensure_ascii=False)[:2500])
