# planb2_paleta.py — Plan B2 v2 de la paleta: la cúpula (malla estática + WPO) cubre de 0 a 1,1 s, hasta que el relieve
# del plato está completo (el último encastre, el del borrador, termina a 1,067 s). Exacta respecto del SK.
# Todas las formas plano_* mueven SOLO en Z (medido): cada una es un escalar por vértice. Los 9 encastres no se solapan:
# van en un canal con su tiempo. Normales: N0 (la de la malla) → Nf (la del relieve final), con el peso de la forma que
# más cambia la normal de ese vértice.
#   blender -b <COPIA del .blend del paquete> -P planb2_paleta.py -- <dir planB>
import bpy, sys, os, json, math, traceback
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
R = {}
FPS = 60
T_SWAP = 1.1
GROUPS = ['rampa', 'terrB', 'terrC', 'canal', 'borr', 'enc']      # índice de forma para la normal: 0..5


def prog(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def back(p, k):
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2


def sm(p):
    return p * p * (3 - 2 * p)


def cfix(t):
    return dict(rampa=sm(prog(t, 0.18, 0.55)), terrB=back(prog(t, 0.30, 0.58), 1.4), terrC=back(prog(t, 0.40, 0.68), 1.4),
                canal=back(prog(t, 0.50, 0.78), 0.8), borr=back(prog(t, 0.56, 0.82), 1.4))


def cenc(t, tp):
    return np.array([sm(prog(t, x - 0.10, x)) for x in np.atleast_1d(tp)])


def su(t):
    return 0.25 + 0.75 * max(0.0, back(prog(t, 0.0, 0.32), 1.0))


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def corner_normals(me_):
    a = np.zeros(len(me_.loops) * 3); me_.corner_normals.foreach_get('vector', a); return a.reshape(-1, 3)


try:
    os.makedirs(OUT, exist_ok=True)
    sc = bpy.context.scene
    rig = bpy.data.objects['SK_PaletteTerr4_SC_Rig']; ob = bpy.data.objects['SK_PaletteTerr4_SC']; me = ob.data
    kb = me.shape_keys.key_blocks; n = len(me.vertices)
    g = ob.vertex_groups['root']
    plate = np.array([any(gg.group == g.index and gg.weight > 0.5 for gg in v.groups) for v in me.vertices])
    vidx = np.nonzero(plate)[0]; remap = -np.ones(n, int); remap[vidx] = np.arange(len(vidx))
    B = np.zeros(n * 3); kb[0].data.foreach_get('co', B); B = B.reshape(-1, 3)
    D = {}
    for k in kb[1:]:
        c = np.zeros(n * 3); k.data.foreach_get('co', c); D[k.name] = c.reshape(-1, 3) - B
    assert max(float(np.abs(d[:, :2]).max()) for d in D.values()) < 1e-9, 'una forma mueve en XY'
    P0 = B + sum(D.values())                                   # t = 0: domo liso
    z = {g_: -D['plano_' + g_][vidx, 2] for g_ in ['rampa', 'terrB', 'terrC', 'canal', 'borr']}   # m, lo que suma al aparecer
    encs = [k for k in D if k.startswith('plano_enc')]
    zenc = np.zeros(len(vidx)); tenc = np.zeros(len(vidx))
    # tiempo de cada encastre: se ajusta a las curvas reales de la toma (peso = 1 - sm((t - (tp-0,1))/0,1))
    act = bpy.data.actions['A_PaletteTerr4_Armado_SC']; rig.animation_data_create(); rig.animation_data.action = act
    sl = list(act.slots)
    if sl:
        rig.animation_data.action_slot = sl[0]
    W = {k: [] for k in D}
    for f in range(0, 91):
        sc.frame_set(f)
        for k in D:
            W[k].append(kb[k].value)
    tps = {}
    for k in encs:
        w = np.array(W[k]); ts = np.arange(91) / FPS
        cands = np.linspace(0.5, 1.2, 1401)
        P_ = np.clip((ts[None, :] - (cands[:, None] - 0.1)) / 0.1, 0, 1)
        errs = np.abs((1 - w)[None, :] - P_ * P_ * (3 - 2 * P_)).max(1)
        tps[k] = float(cands[int(np.argmin(errs))]); R.setdefault('ajuste_tp_err', {})[k] = round(float(errs.min()), 5)
        m = np.abs(D[k][vidx, 2]) > 1e-9
        zenc[m] = -D[k][vidx, 2][m]; tenc[m] = tps[k]
    R['tp_encastres'] = {k: round(v, 4) for k, v in tps.items()}
    # comprobar que las curvas fijas son las de la toma
    ts = np.arange(91) / FPS
    R['err_curvas'] = {g_: round(float(max(abs((1 - W['plano_' + g_][i]) - cfix(ts[i])[g_]) for i in range(91))), 5) for g_ in z}
    # ---- malla del plato en t = 0
    faces = [p for p in me.polygons if all(plate[i] for i in p.vertices)]
    F = [[int(remap[i]) for i in p.vertices] for p in faces]
    smm = bpy.data.meshes.new('SM_PaletteTerr4_Cupula_SC'); smm.from_pydata(P0[vidx].tolist(), [], F); smm.update()
    for p in smm.polygons:
        p.use_smooth = True
    lv = np.zeros(len(smm.loops), dtype=np.int32); smm.loops.foreach_get('vertex_index', lv)

    def pose_mesh(Pv):
        m_ = smm.copy(); m_.vertices.foreach_set('co', Pv.astype(np.float32).ravel()); m_.update(); return m_
    N0 = corner_normals(smm)
    Zfull = sum(z.values()) + zenc
    Pf = P0[vidx].copy(); Pf[:, 2] += Zfull
    mf = pose_mesh(Pf); Nf = corner_normals(mf)
    # forma que más cambia la normal de cada esquina
    zs = [z['rampa'], z['terrB'], z['terrC'], z['canal'], z['borr'], zenc]
    ang = []
    for zk in zs:
        Pk = P0[vidx].copy(); Pk[:, 2] += zk
        mk = pose_mesh(Pk); Nk = corner_normals(mk)
        ang.append(np.degrees(np.arccos(np.clip(np.sum(Nk * N0, 1), -1, 1))))
    ang = np.stack(ang, 1)
    kidx = np.argmax(ang, 1).astype(float); kidx[ang.max(1) < 0.25] = -1.0
    R['esquinas_por_forma'] = {GROUPS[i]: int((kidx == i).sum()) for i in range(6)}; R['esquinas_quietas'] = int((kidx < 0).sum())
    # ---- canales (listos para UE: cm, ejes de UE con y -> -y, y lo que va en V guardado como 1 - valor)
    CM = 100.0
    zl = {k: v[lv] * CM for k, v in z.items()}
    zE, tE = zenc[lv] * CM, tenc[lv]
    NfU = Nf.copy(); NfU[:, 1] *= -1.0
    V_ = lambda a: 1.0 - a
    uv0 = me.uv_layers['UV0'].data
    src_uv = np.array([uv0[li].uv[:] for p in faces for li in p.loop_indices], dtype=np.float32)
    chans = [('UV0', src_uv),
             ('PB1', np.stack([zl['rampa'], V_(zl['terrB'])], 1)),      # UV1 = (zR, zB)
             ('PB2', np.stack([zl['terrC'], V_(zl['canal'])], 1)),      # UV2 = (zC, zCanal)
             ('PB3', np.stack([zl['borr'], V_(zE)], 1)),                # UV3 = (zBorr, zEnc)
             ('PB4', np.stack([tE, V_(NfU[:, 0])], 1)),                 # UV4 = (tEnc, Nf.x)
             ('PB5', np.stack([NfU[:, 1], V_(NfU[:, 2])], 1)),          # UV5 = (Nf.y, Nf.z)
             ('PB6', np.stack([kidx, V_(np.zeros_like(kidx))], 1))]     # UV6 = (formaNormal, 0)
    for nm, data in chans:
        L = smm.uv_layers.new(name=nm); L.data.foreach_set('uv', np.asarray(data, dtype=np.float32).ravel())
    smm.materials.append(me.materials[0])
    smo = bpy.data.objects.new('SM_PaletteTerr4_Cupula_SC', smm); sc.collection.objects.link(smo)
    R['vertices'] = len(vidx); R['triangulos'] = sum(len(p.vertices) - 2 for p in smm.polygons)

    # ---- emulación de la fórmula (como la lee UE) contra el SK verdadero
    def wpo(t):
        c = cfix(t); s = su(t)
        dz = sum(c[k] * z[k] for k in z) + cenc(t, tenc) * zenc
        P = P0[vidx].copy(); P[:, 2] += dz; P *= s
        cc = np.stack([np.full(len(lv), min(1.0, max(0.0, c[k]))) for k in ['rampa', 'terrB', 'terrC', 'canal', 'borr']]
                      + [np.clip(cenc(t, tE), 0, 1)], 1)
        sn = np.where(kidx >= 0, cc[np.arange(len(lv)), np.maximum(kidx, 0).astype(int)], 1.0)
        N = N0 * (1 - sn[:, None]) + Nf * sn[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True)
        return P, N
    gray = bpy.data.materials.new('GRIS'); gray.use_nodes = True
    bs = next(nn for nn in gray.node_tree.nodes if nn.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (0.6, 0.6, 0.6, 1); bs.inputs['Roughness'].default_value = 0.6
    errs, nerr, shots = {}, {}, []
    for t in (0.1, 0.3, 0.5, 0.7, 0.9, 1.0, 1.1):
        sc.frame_set(int(round(t * FPS))); dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg); mt = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        PT = np.zeros(len(mt.vertices) * 3); mt.vertices.foreach_get('co', PT); PT = PT.reshape(-1, 3)[vidx]
        Pw, Nw = wpo(t)
        errs[t] = round(float(np.linalg.norm(PT - Pw, axis=1).max()) * CM, 4)
        skm = pose_mesh(PT); Nt = corner_normals(skm)
        nerr[t] = round(float(np.degrees(np.arccos(np.clip(np.sum(Nt * Nw, 1), -1, 1))).mean()), 2)
        if t in (0.3, 0.7, 1.0):
            wm = pose_mesh(Pw); wm.normals_split_custom_set(Nw.tolist())
            for m_ in (skm, wm):
                m_.materials.clear(); m_.materials.append(gray)
            shots.append((t, skm, wm))
    R['error_posicion_cm_vs_SK'] = errs; R['error_normal_medio_grados'] = nerr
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
    sc.render.resolution_x, sc.render.resolution_y = 640, 480; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    next(nn for nn in w.node_tree.nodes if nn.type == 'BACKGROUND').inputs['Color'].default_value = (0.04, 0.045, 0.06, 1)
    for nm, loc, en in (('KEY', (-0.5, -0.45, 0.6), 3.0), ('FILL', (0.6, -0.35, 0.15), 0.6), ('RIM', (0.2, 0.65, 0.35), 1.5)):
        L = bpy.data.lights.new(nm, 'AREA'); L.size = 0.6; L.energy = en
        lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo); lo.location = loc; look_at(lo, (0, 0, 0.01))
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (0.0, -1.0, 0.82); look_at(cam, (0.0, 0.008, 0.006)); cd.lens = 78
    for t, skm, wm in shots:
        for tag, m_ in (('sk', skm), ('wpo', wm)):
            o = bpy.data.objects.new(f'{tag}_{t}', m_); sc.collection.objects.link(o)
            sc.render.filepath = os.path.join(OUT, 'comprobacion_v2', f'{tag}_t{int(round(t * 100)):03d}.png')
            bpy.ops.render.render(write_still=True); o.hide_render = True
    # ---- FBX en cm
    for o in bpy.data.objects:
        o.select_set(False)
    smm.transform(Matrix.Scale(100.0, 4)); sc.unit_settings.scale_length = 0.01
    smo.hide_render = False; smo.select_set(True); bpy.context.view_layer.objects.active = smo
    path = os.path.join(OUT, 'SM_PaletteTerr4_Cupula_SC.fbx')
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
                             global_scale=1.0, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y',
                             use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=False, colors_type='NONE',
                             bake_anim=False, path_mode='AUTO', embed_textures=False)
    R['fbx'] = path; R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
with open(os.path.join(OUT, 'planb2_report.json'), 'w', encoding='utf-8') as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1)
print('PB2 ' + json.dumps(R, ensure_ascii=False)[:3000])
