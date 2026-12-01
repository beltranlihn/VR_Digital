# planb_paleta.py — Plan B2 de la paleta: UNA malla estática del plato que el material deforma (WPO) de t = 0 a t = 0,5 s,
# exacta respecto del SK (misma combinación lineal de formas), con normales mezcladas. A 0,5 s se cambia al SK.
#   blender -b <COPIA de PaletteTerrazas4_Quest.blend> -P planb_paleta.py -- <dir planB> <png cuadros del video 0,1/0,3/0,5>
# Nunca guarda el .blend.
import bpy, bmesh, sys, os, json, math, traceback
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
VID = argv[1:4]
R = {}
FPS = 60
KS = ['plano_rampa', 'plano_terrB', 'plano_terrC']        # las únicas formas que cambian entre 0 y 0,5 s


def prog(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def back(p, k):
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2


def sm(p):
    return p * p * (3 - 2 * p)


def curves(t):
    """c_k(t): cuánto relieve de cada forma ya apareció (0 al inicio). Mismas curvas que export_terrazas4.py."""
    return {'plano_rampa': sm(prog(t, 0.18, 0.55)),
            'plano_terrB': back(prog(t, 0.30, 0.58), 1.4),
            'plano_terrC': back(prog(t, 0.40, 0.68), 1.4)}


def su(t):
    return 0.25 + 0.75 * max(0.0, back(prog(t, 0.0, 0.32), 1.0))


C05 = curves(0.5)
CSUM05 = sum(C05.values())


def s_norm(t):
    c = curves(t)
    return min(1.0, max(0.0, sum(c.values()) / CSUM05))


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


try:
    os.makedirs(OUT, exist_ok=True)
    sc = bpy.context.scene
    rig = bpy.data.objects['SK_PaletteTerr4_SC_Rig']; ob = bpy.data.objects['SK_PaletteTerr4_SC']; me = ob.data
    key = me.shape_keys; kb = key.key_blocks
    n = len(me.vertices)
    g = ob.vertex_groups['root']
    plate = np.zeros(n, bool)
    for v in me.vertices:
        for gg in v.groups:
            if gg.group == g.index and gg.weight > 0.5:
                plate[v.index] = True
    B = np.zeros(n * 3); kb[0].data.foreach_get('co', B); B = B.reshape(-1, 3)
    D = {}
    for k in kb[1:]:
        c = np.zeros(n * 3); k.data.foreach_get('co', c); D[k.name] = c.reshape(-1, 3) - B
    P0 = B + sum(D.values())                       # t = 0: todas las formas en 1 (domo liso)
    E = {k: -D[k] for k in KS}                     # lo que suma cada forma al aparecer
    # comprobar con el SK de verdad que entre 0 y 0,5 s solo cambian esas 3 formas
    act = bpy.data.actions['A_PaletteTerr4_Armado_SC']
    rig.animation_data_create(); rig.animation_data.action = act
    sl = list(act.slots)
    if sl:
        rig.animation_data.action_slot = sl[0]
    chk = {}
    for f in (0, 6, 18, 30):
        sc.frame_set(f)
        w = {k.name: k.value for k in kb[1:]}
        otras = {k: round(v, 4) for k, v in w.items() if k not in KS and abs(v - 1.0) > 1e-4}
        cc = curves(f / FPS)
        chk[f] = dict(otras_formas_no_1=otras, err_curvas=round(max(abs((1 - w[k]) - cc[k]) for k in KS), 5))
    R['comprobacion_pesos'] = chk
    # ---- malla del plato (solo caras del plato), en la pose t = 0
    faces = [p for p in me.polygons if all(plate[i] for i in p.vertices)]
    vidx = np.nonzero(plate)[0]; remap = -np.ones(n, int); remap[vidx] = np.arange(len(vidx))
    F = [[int(remap[i]) for i in p.vertices] for p in faces]
    sm_me = bpy.data.meshes.new('SM_PaletteTerr4_Cupula_SC')
    sm_me.from_pydata(P0[vidx].tolist(), [], F); sm_me.update()
    for p in sm_me.polygons:
        p.use_smooth = True
    # UV0 del original (para BC/N/M)
    uv0 = me.uv_layers['UV0'].data
    loops_src = [li for p in faces for li in p.loop_indices]
    src_uv = np.array([uv0[li].uv[:] for li in loops_src], dtype=np.float32)
    # normales por esquina: t = 0 (de la propia malla) y t = 0,5 (la pose del SK, sin escala: a 0,5 s su = 1)
    me05 = sm_me.copy(); me05.name = '_pose05'
    P05 = P0 + sum(C05[k] * E[k] for k in KS)
    me05.vertices.foreach_set('co', P05[vidx].astype(np.float32).ravel()); me05.update()
    N0 = np.zeros(len(sm_me.loops) * 3); sm_me.corner_normals.foreach_get('vector', N0); N0 = N0.reshape(-1, 3)
    N05 = np.zeros(len(me05.loops) * 3); me05.corner_normals.foreach_get('vector', N05); N05 = N05.reshape(-1, 3)
    lv = np.zeros(len(sm_me.loops), dtype=np.int32); sm_me.loops.foreach_get('vertex_index', lv)
    CM = 100.0
    # Los datos se guardan LISTOS PARA UE: ejes de Unreal (la Y se espeja: y -> -y) y cada valor que va en V guardado como
    # 1 - valor, porque el importador de UE invierte la V (v_UE = 1 - v_FBX). Así en el material se leen tal cual.
    def ue(v):
        v = v.copy(); v[:, 1] *= -1.0; return v
    Er, Eb, Ec = [ue(E[k][vidx][lv] * CM) for k in KS]          # cm, por esquina, ejes de UE
    Nn = ue(N05)
    V_ = lambda a: 1.0 - a
    chans = [('UV0', src_uv),
             ('WPO1', np.stack([Er[:, 0], V_(Er[:, 1])], 1)),     # UE: UV1 = (Er.x, Er.y)
             ('WPO2', np.stack([Er[:, 2], V_(Eb[:, 0])], 1)),     # UE: UV2 = (Er.z, Eb.x)
             ('WPO3', np.stack([Eb[:, 1], V_(Eb[:, 2])], 1)),     # UE: UV3 = (Eb.y, Eb.z)
             ('WPO4', np.stack([Ec[:, 0], V_(Ec[:, 1])], 1)),     # UE: UV4 = (Ec.x, Ec.y)
             ('WPO5', np.stack([Ec[:, 2], V_(Nn[:, 0])], 1)),     # UE: UV5 = (Ec.z, N05.x)
             ('WPO6', np.stack([Nn[:, 1], V_(Nn[:, 2])], 1))]     # UE: UV6 = (N05.y, N05.z)
    for nm, data in chans:
        L = sm_me.uv_layers.new(name=nm); L.data.foreach_set('uv', np.asarray(data, dtype=np.float32).ravel())
    sm_me.materials.append(me.materials[0])
    smo = bpy.data.objects.new('SM_PaletteTerr4_Cupula_SC', sm_me); sc.collection.objects.link(smo)
    R['vertices'] = len(vidx); R['triangulos'] = sum(len(p.vertices) - 2 for p in sm_me.polygons)
    R['curvas_a_0_5'] = {k: round(v, 4) for k, v in C05.items()}
    R['max_delta_cm'] = {k: round(float(np.linalg.norm(E[k][vidx], axis=1).max()) * CM, 3) for k in KS}

    # ---- emulación del material y comparación con el SK verdadero a 0,1 / 0,3 / 0,5 s
    def wpo_pose(t):
        c = curves(t); s = su(t)
        P = s * (P0[vidx] + sum(c[k] * E[k][vidx] for k in KS))
        sn = s_norm(t)
        N = N0 * (1 - sn) + N05 * sn
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        return P, N
    errs = {}
    gray = bpy.data.materials.new('GRIS'); gray.use_nodes = True
    bs = next(nn for nn in gray.node_tree.nodes if nn.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (0.6, 0.6, 0.6, 1); bs.inputs['Roughness'].default_value = 0.6
    shots = []
    for t in (0.1, 0.3, 0.5):
        f = int(round(t * FPS)); sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg); mt = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        PT = np.zeros(len(mt.vertices) * 3); mt.vertices.foreach_get('co', PT); PT = PT.reshape(-1, 3)[vidx]
        Pw, Nw = wpo_pose(t)
        errs[t] = round(float(np.linalg.norm(PT - Pw, axis=1).max()) * CM, 4)
        # SK verdadero, solo el plato
        skm = bpy.data.meshes.new(f'_sk_{t}'); skm.from_pydata(PT.tolist(), [], F); skm.update()
        for p in skm.polygons:
            p.use_smooth = True
        wm = bpy.data.meshes.new(f'_wpo_{t}'); wm.from_pydata(Pw.tolist(), [], F); wm.update()
        for p in wm.polygons:
            p.use_smooth = True
        wm.normals_split_custom_set(Nw.tolist())
        for m_ in (skm, wm):
            m_.materials.append(gray)
        shots.append((t, skm, wm))
    R['error_posicion_cm_vs_SK'] = errs
    # escena de render: cámara del video
    for o in bpy.data.objects:
        o.hide_render = True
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
    next(nn for nn in w.node_tree.nodes if nn.type == 'BACKGROUND').inputs['Color'].default_value = (0.04, 0.045, 0.06, 1)
    for nm, loc, en in (('KEY', (-0.5, -0.45, 0.6), 3.0), ('FILL', (0.6, -0.35, 0.15), 0.6), ('RIM', (0.2, 0.65, 0.35), 1.5)):
        L = bpy.data.lights.new(nm, 'AREA'); L.size = 0.6; L.energy = en
        lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo); lo.location = loc; look_at(lo, (0, 0, 0.01))
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (0.0, -1.0, 0.82); look_at(cam, (0.0, 0.008, 0.006)); cd.lens = 78
    tmp = []
    for t, skm, wm in shots:
        for tag, m_ in (('sk', skm), ('wpo', wm)):
            o = bpy.data.objects.new(f'{tag}_{t}', m_); sc.collection.objects.link(o); o.matrix_world = ob.matrix_world.copy()
            for oo in tmp:
                oo.hide_render = True
            tmp.append(o)
            sc.render.filepath = os.path.join(OUT, 'comprobacion', f'{tag}_t{int(t * 100):03d}.png')
            bpy.ops.render.render(write_still=True)
            o.hide_render = True
    # ---- exportación en cm (datos ×100, escena en cm, FBX_SCALE_NONE): solo la SM
    for o in bpy.data.objects:
        o.select_set(False)
    sm_me.transform(Matrix.Scale(100.0, 4))
    sc.unit_settings.scale_length = 0.01
    smo.select_set(True); bpy.context.view_layer.objects.active = smo
    path = os.path.join(OUT, 'SM_PaletteTerr4_Cupula_SC.fbx')
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
                             global_scale=1.0, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y',
                             use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=False, colors_type='NONE',
                             bake_anim=False, path_mode='AUTO', embed_textures=False)
    R['fbx'] = path
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
with open(os.path.join(OUT, 'planb_report.json'), 'w', encoding='utf-8') as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print('PB ' + json.dumps(R, ensure_ascii=False)[:2500])
