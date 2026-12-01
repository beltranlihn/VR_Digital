# verify_hud4.py — the test of ParaImportar/HUD3: opens SK_HUD3_SC.fbx and SK_Contenedor3_SC.fbx in a CLEAN Blender, gives
# them a material that imitates the Unreal one (the LEEME formula, from the same UV channels, no lights) and renders the
# IMPORTED takes (assemble → hold → disassemble) plus photos.
#   blender -b --factory-startup -P verify_hud4.py -- <ParaImportar/HUD3> <out dir>   (QUICK=1: a few frames)
import bpy, sys, os, math, json, traceback
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:]
D, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
os.makedirs(os.path.join(OUT, 'cuadros'), exist_ok=True)
QUICK = bool(os.environ.get('QUICK'))
R = {}
info = json.load(open(os.path.join(D, 'piezas.json'), encoding='utf-8'))
LP = info['preset']
exec(open(os.path.join(HERE, '_nb.py'), encoding='utf-8').read())

PASTEL = [(0.716, 0.807, 0.939), (0.905, 0.701, 0.701), (0.761, 0.701, 0.905), (0.930, 0.791, 0.672), (0.672, 0.880, 0.776)]
LIGHT = [(0.078, 0.258, 1.0), (1.0, 0.102, 0.102), (0.287, 0.095, 1.0), (1.0, 0.323, 0.047), (0.028, 0.693, 0.262)]
PIECE_COL = {0: 'cCara', 1: 'cMarco', 2: 'cMembrana', 3: 'cCanto', 4: 'cEspalda', 5: 'cLamina', 7: 'cAro', 8: 'cSeg', 9: 'cPiso'}


def body_material(name):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    b = NB(mat)
    jd, v1 = b.uvx('Junta_Pieza'); gu, v2 = b.uvx('Carga_Cinta'); ao, v3 = b.uvx('AO_Nx'); ny, v4 = b.uvx('Ny_Nz')
    pz = b.m('SUBTRACT', 1.0, v1); msk = b.m('SUBTRACT', 1.0, v2); nx = b.m('SUBTRACT', 1.0, v3); nz = b.m('SUBTRACT', 1.0, v4)
    show = b.val('Mostrar', 1.0)
    is_ = lambda k: b.m('COMPARE', pz, float(k)) if False else b.m('LESS_THAN', b.m('ABSOLUTE', b.m('SUBTRACT', pz, float(k))), 0.5)
    base = tuple(LP['cCara'])
    for k, key in PIECE_COL.items():
        if k == 0:
            continue
        base = b.mix(base, tuple(LP[key]), is_(k))
    # B: the charged segments take the color of their stage (tail → head)
    stg = b.m('FLOOR', gu); adv = b.m('SUBTRACT', gu, stg)
    ch = 0.0
    for k in range(5):
        ch = b.m('ADD', ch, b.m('MULTIPLY', float(LP[f'c{k}']), b.m('LESS_THAN', b.m('ABSOLUTE', b.m('SUBTRACT', stg, float(k))), 0.5)))
    ch = b.m('MULTIPLY', ch, show)
    lit = b.ss(-0.012, 0.012, b.m('SUBTRACT', ch, adv))
    on = (0.0, 0.0, 0.0)
    for k in range(5):
        ck = tuple((PASTEL[k][i] * (1 - LP['sat']) + LIGHT[k][i] * LP['sat']) * LP['glow'] for i in range(3))
        on = b.mix(on, ck, b.m('LESS_THAN', b.m('ABSOLUTE', b.m('SUBTRACT', stg, float(k))), 0.5))
    isSeg = b.m('MULTIPLY', is_(8), b.m('GREATER_THAN', gu, -0.5))
    base = b.mix(base, on, b.m('MULTIPLY', b.m('MULTIPLY', lit, LP['segColor']), isSeg))
    # shading without lights
    o = b.m('ADD', b.m('MULTIPLY', b.m('SUBTRACT', b.m('POWER', b.m('MAXIMUM', ao, 0.0), LP['aoPow']), 1.0), LP['aoStr']), 1.0)
    hemi = b.m('ADD', 1.0 - LP['hemiStr'], b.m('MULTIPLY', LP['hemiStr'], b.m('ADD', 0.5, b.m('MULTIPLY', 0.5, ny))))
    face = b.m('ADD', 1.0 - LP['faceStr'], b.m('MULTIPLY', LP['faceStr'], b.m('MINIMUM', b.m('MAXIMUM', nz, 0.0), 1.0)))
    lk = Vector((-0.45, 0.6, 0.65)).normalized()
    dk = b.m('ADD', b.m('ADD', b.m('MULTIPLY', nx, lk.x), b.m('MULTIPLY', ny, lk.y)), b.m('MULTIPLY', nz, lk.z))
    key = b.m('ADD', 1.0 - LP['keyStr'], b.m('MULTIPLY', LP['keyStr'], b.m('ADD', 0.5, b.m('MULTIPLY', 0.5, dk), clamp=True)))
    kk = b.m('MULTIPLY', b.m('MULTIPLY', o, hemi), b.m('MULTIPLY', face, key))
    kb = b.m('MULTIPLY', o, b.m('ADD', 1.0 - 0.6 * LP['hemiStr'], b.m('MULTIPLY', 0.6 * LP['hemiStr'], b.m('ADD', 0.5, b.m('MULTIPLY', 0.5, ny)))))
    kk = b.m('ADD', kk, b.m('MULTIPLY', is_(4), b.m('SUBTRACT', kb, kk)))
    c = b.cmul(base, b.mix(tuple(LP['shadeTint']), (1.0, 1.0, 1.0), kk))
    # the joints
    w = LP['jointW'] * 0.05
    line = b.m('SUBTRACT', 1.0, b.ss(w - 0.008, w + 0.008, jd))
    c = b.mix(c, tuple(LP['cJunta']), b.m('MULTIPLY', line, LP['jointStr']))
    # the foot ribbon of the segments
    rest = b.mix(c, tuple(LP['cJunta']), LP['restStr'])
    c = b.mix(c, b.mix(rest, on, lit), b.m('MULTIPLY', b.m('MULTIPLY', msk, LP['segFoot']), isSeg))
    # the inside of a piece while it arrives: its own color, a little darker
    geo = b.n('ShaderNodeNewGeometry')
    c = b.mix(c, b.cmul(base, b.mix(tuple(LP['shadeTint']), (1.0, 1.0, 1.0), 0.72)), geo.outputs['Backfacing'])
    em = b.n('ShaderNodeEmission'); b.L(c, em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    out = b.n('ShaderNodeOutputMaterial'); b.L(em.outputs[0], out.inputs['Surface'])
    return mat


def sheet_material():
    mat = bpy.data.materials.new('M_HUD3Lamina_preview'); mat.use_nodes = True
    b = NB(mat)
    em = b.n('ShaderNodeEmission'); em.inputs['Color'].default_value = (*LP['cLamina'], 1); em.inputs['Strength'].default_value = 1.0
    tr = b.n('ShaderNodeBsdfTransparent')
    mx = b.n('ShaderNodeMixShader'); mx.inputs[0].default_value = LP['laminaA']
    b.L(tr.outputs[0], mx.inputs[1]); b.L(em.outputs[0], mx.inputs[2])
    out = b.n('ShaderNodeOutputMaterial'); b.L(mx.outputs[0], out.inputs['Surface'])
    return mat


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences
        pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for dv in pf.devices:
            dv.use = True
        sc.cycles.device = 'GPU'
    except BaseException as ex:
        R['gpu_error'] = repr(ex)
    sc.cycles.samples = 24 if not QUICK else 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = 'Standard'
    sc.render.fps = 60
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs['Color'].default_value = (*LP['bgTop'], 1)
    cd = bpy.data.cameras.new('CAM'); cd.clip_start = 0.002; cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    k = [0]

    def shot(tag=None):
        k[0] += 1
        sc.render.filepath = os.path.join(OUT, 'cuadros', f'fr_{k[0]:04d}.png') if tag is None else os.path.join(OUT, tag + '.png')
        bpy.ops.render.render(write_still=True)

    def view(tgt, az, el, dist, lens):
        a, e = math.radians(az), math.radians(el)
        cam.location = (tgt[0] + math.sin(a) * math.cos(e) * dist, tgt[1] - math.cos(a) * math.cos(e) * dist, tgt[2] + math.sin(e) * dist)
        look_at(cam, tgt); cd.lens = lens
    sm = lambda a, b_, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b_ - a))))
    for tag, ext, v34, vfront in (('HUD3', 1.0, (0.0, 0.0, 0.0, 32, 14, 0.34, 40), (0.0, 0.0, 0.0, 0, 4, 0.34, 40)),
                                  ('Contenedor3', 1.0, (0.0, 0.0, 0.0, 28, 16, 0.17, 40), (0.0, 0.0, 0.0, 0, 4, 0.17, 40))):
        for o in list(bpy.data.objects):
            if o.type in ('MESH', 'ARMATURE'):
                o.hide_render = True
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(D, f'SK_{tag}_SC.fbx'))
        new = [o for o in bpy.data.objects if o not in before]
        arm = next(o for o in new if o.type == 'ARMATURE'); me = next(o for o in new if o.type == 'MESH')
        # the imported takes also key the armature object's transform: turn it through a parent (face toward −Y, up to Z)
        turn = bpy.data.objects.new(f'Turn_{tag}', None); sc.collection.objects.link(turn)
        turn.rotation_euler = (math.radians(90), 0, 0)
        arm.parent = turn
        R[tag] = dict(acciones=[a.name for a in bpy.data.actions if tag in a.name], uv=[u.name for u in me.data.uv_layers],
                      huesos=len(arm.data.bones), morphs=len(me.data.shape_keys.key_blocks) - 1 if me.data.shape_keys else 0,
                      tris=sum(len(p.vertices) - 2 for p in me.data.polygons), slots=[m.name for m in me.data.materials])
        mb = body_material(f'M_{tag}_preview')
        for i, m in enumerate(list(me.data.materials)):
            me.data.materials[i] = sheet_material() if 'Lamina' in m.name else mb
        key = me.data.shape_keys
        show = mb.node_tree.nodes['Mostrar'].outputs[0]

        def assign(name):
            rng = None
            want = f'A_{tag}_{name}_SC'
            for a_ in bpy.data.actions:
                if not a_.name.endswith(want):
                    continue
                sl = list(getattr(a_, 'slots', []))
                idbs = [arm] if a_.name.startswith(arm.name + '|') else ([key] if key and a_.name.split('|')[0] == key.name else [])
                for idb in idbs:
                    idb.animation_data_create(); idb.animation_data.action = a_
                    if sl:
                        try:
                            idb.animation_data.action_slot = sl[0]
                        except BaseException:
                            pass
                    if rng is None or idb == arm:
                        rng = [int(round(x)) for x in a_.frame_range]
            return rng
        ch = info['assets'][tag]['extra']['charge']
        t_ = v34[:3]
        view(t_, v34[3], v34[4], v34[5], v34[6])
        f0, f1 = assign('Armado'); R[tag]['armado'] = [f0, f1]
        frames = range(f0, f1 + 1) if not QUICK else (f0 + (f1 - f0) // 4, f0 + (f1 - f0) // 2, f0 + 3 * (f1 - f0) // 4, f1)
        for f in frames:
            T = 1.5 * (f - f0) / (f1 - f0)
            show.default_value = sm(ch[0], ch[1], T); sc.frame_set(f); shot()
        for _ in range(0 if QUICK else 30):
            shot()
        g0, g1 = assign('Desarmado'); R[tag]['desarmado'] = [g0, g1]
        for f in (range(g0, g1 + 1) if not QUICK else (g0 + (g1 - g0) // 2,)):
            T = 1.5 * (1 - (f - g0) / (g1 - g0))
            show.default_value = sm(ch[0], ch[1], T); sc.frame_set(f); shot()
        for _ in range(0 if QUICK else 12):
            shot()
        # photos (assembled)
        assign('Armado'); sc.frame_set(f1); show.default_value = 1.0
        sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.cycles.samples = 48 if not QUICK else 12
        for nm, vv in (('frente', vfront), ('tres_cuartos', v34), ('atras', (0, 0, 0, 160, 14, v34[5], 40)), ('abajo', (0, 0, 0, 20, -40, v34[5], 40))):
            view(vv[:3], vv[3], vv[4], vv[5], vv[6]); shot(f'{tag}_{nm}')
        if tag == 'HUD3':
            view((0.094, -0.004, 0.0), -30, 12, 0.13, 40); shot('HUD3_cerca_contenedor')
        sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.cycles.samples = 24 if not QUICK else 12
        for o in new:
            o.hide_render = True
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
json.dump(R, open(os.path.join(OUT, 'verify_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('REPORT', json.dumps(R, ensure_ascii=False)[:2500])
