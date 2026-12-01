# export_sensor4.py — deja el sensor v4 "piedra en capas" LISTO PARA IMPORTAR en Unreal (Quest 3).
# Lo llama gen_sensor_v4.py con S4_EXPORT=1. Salida: VR_Test/Saved/ClaudeScripts/ParaImportar/SensorBio/
#   SK_Sensor4_SC.fbx       malla con esqueleto (5 piezas rígidas) + 2 animaciones (armado 1,5 s · desarmado 1,2 s)
#   SM_Sensor4_SC.fbx       el sensor armado, estático (para usarlo sin animación)
#   SM_Sensor4Waves_SC.fbx  la manga de las ondas (material translúcido en Unreal; v = a lo largo)
#   T_Sensor4_BC/_N/_M.png  color · normal (DirectX) · máscara (G = luz)
#   piezas.json · Sensor4_Quest.blend
import bpy, math, os, sys, json, time
import numpy as np
from mathutils import Matrix, Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'QuestExport')))
import quest_export as Q

DST = os.path.normpath(os.path.join(HERE, '..', '..', 'ParaImportar', 'SensorBio'))
TEX = 1024
D_ARMADO, D_DESARMADO = 1.5, 1.2
WAVES_LOW = dict(nt=64, rows=12)


def run(G, ob, mats):
    t_start = time.time()
    R = G['REPORT']; R['export'] = {}
    os.makedirs(DST, exist_ok=True)
    sc = bpy.context.scene
    MATS, MI, P, W, META = G['MATS'], G['MI'], G['P'], G['W'], G['META']
    ml = [mats[k] for k in MATS]
    for o in [ob] + list(ob.children):   # los altos ceden su nombre (si no, la exportación saldría con ".001")
        o.name = 'HIGH_' + o.name
        o.data.name = o.name
    cap_co, cap_no = G['plane_in_mesh'](P['seams'][0])
    base_co, base_no = G['plane_in_mesh'](P['seams'][1])
    y0, ny = Vector((0, 0, 0)), Vector((0, 1, 0))
    x0, nx = Vector((0, 0, 0)), Vector((1, 0, 0))
    cut = G['cut_piece']
    Rd = math.radians
    defs = [
        ('Base', 'pieza_base', [(base_co, base_no, False)], 0.00, 0.55, (0, 0, -0.045), (0, 0, Rd(-55)), 1100),
        ('BodyL', 'pieza_cuerpo_izq', [(cap_co, cap_no, False), (base_co, base_no, True), (y0, ny, False)], 0.12, 0.72, (-0.012, -0.062, -0.012), (Rd(42), 0, Rd(-28)), 900),
        ('BodyR', 'pieza_cuerpo_der', [(cap_co, cap_no, False), (base_co, base_no, True), (y0, ny, True)], 0.18, 0.78, (0.012, 0.062, -0.012), (Rd(-42), 0, Rd(28)), 900),
        ('CapFront', 'pieza_tapa_adelante', [(cap_co, cap_no, True), (x0, nx, False)], 0.40, 1.00, (-0.05, 0, 0.045), (0, Rd(-55), Rd(30)), 800),
        ('CapBack', 'pieza_tapa_atras', [(cap_co, cap_no, True), (x0, nx, True)], 0.48, 1.08, (0.05, 0, 0.045), (0, Rd(55), Rd(-30)), 800),
    ]
    ob.hide_render = True; ob.hide_set(True)
    pieces = []
    for i, (nm, bn, cuts, t0, t1, off, rot, tgt) in enumerate(defs):
        hi, c = cut('HIGH_' + nm, ob.data, cuts, ml)
        hi.location = c
        bpy.context.view_layer.update()
        lo, n0, n1 = Q.decimate_copy(hi, 'LOW_' + nm, tgt)
        Q.set_point_attr(lo, 'PID', float(i + 1))
        pieces.append(dict(name=nm, bone=bn, pid=i + 1, c=Vector(c), t0=t0, t1=t1, off=Vector(off), rot=rot, high=hi, low=lo))
        R['export'].setdefault('tris', {})[nm] = [n0, n1]
    # explotar para hornear: cada pieza lejos de las otras (las caras de corte coinciden al estar armado)
    for p in pieces:
        e = Matrix.Translation((0.25 * p['pid'], 0, 0))
        p['high'].matrix_world = e @ p['high'].matrix_world
        p['low'].matrix_world = e @ p['low'].matrix_world
    low = Q.join([p['low'] for p in pieces], 'SK_Sensor4_SC')
    Q.unwrap(low)
    mt = Q.bake_material(low, 'M_Sensor4_SC')
    highs = [p['high'] for p in pieces]
    t0 = time.time()
    sc.cycles.samples = 8
    img_bc = Q.new_image('T_Sensor4_BC', TEX, data=False)
    Q.bake(low, highs, img_bc, 'DIFFUSE', 0.001, 0.003, pass_filter={'COLOR'})
    img_n = Q.new_image('T_Sensor4_N', TEX)
    Q.bake(low, highs, img_n, 'NORMAL', 0.001, 0.003)
    # máscara: G = luz (cinta del agarre + anillo de la lente)
    blk, grn = bpy.data.materials.new('__k'), bpy.data.materials.new('__g')
    for m, col in ((blk, (0, 0, 0)), (grn, (0, 1, 0))):
        if m.node_tree is None:
            m.use_nodes = True
        nt = m.node_tree
        for nn in list(nt.nodes):
            if nn.type != 'OUTPUT_MATERIAL':
                nt.nodes.remove(nn)
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1)
        nt.links.new(em.outputs[0], next(nn for nn in nt.nodes if nn.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    for p in pieces:
        me = p['high'].data                  # slot por slot (materials.clear() borraría el material de cada cara)
        for i in range(len(MATS)):
            me.materials[i] = grn if i == MI['Light'] else blk
    sc.cycles.samples = 4
    img_m = Q.new_image('T_Sensor4_M', TEX)
    Q.bake(low, highs, img_m, 'EMIT', 0.001, 0.003)
    _px = Q.pixels(img_m)
    R['export']['m_max'] = [float(_px[..., i].max()) for i in range(4)]
    R['export']['m_mats'] = {p['name']: [m.name for m in p['high'].data.materials] for p in pieces}
    R['export']['light_faces'] = {p['name']: int(sum(1 for f in p['high'].data.polygons if f.material_index == MI['Light'])) for p in pieces}
    for p in pieces:
        me = p['high'].data
        for i, m in enumerate(ml):
            me.materials[i] = m
    R['export']['bake_s'] = round(time.time() - t0, 1)
    bc = Q.pixels(img_bc); bc[..., 3] = 1.0
    nn = Q.pixels(img_n); nn[..., 1] = 1.0 - nn[..., 1]; nn[..., 3] = 1.0
    mm = Q.pixels(img_m); mm[..., 3] = 1.0; mm[..., 0] = 0.0; mm[..., 2] = 0.0
    p_bc, p_n, p_m = [os.path.join(DST, f'T_Sensor4_{s}.png') for s in ('BC', 'N', 'M')]
    Q.save_png(img_bc, p_bc, bc); Q.save_png(img_n, p_n, nn); Q.save_png(img_m, p_m, mm)
    # volver a armar
    me = low.data
    co = Q.get_co(me); pid = Q.get_point_attr(me, 'PID')
    for p in pieces:
        co[np.abs(pid - p['pid']) < 0.5, 0] -= 0.25 * p['pid']
    Q.set_co(me, co)
    for p in pieces:
        p['high'].matrix_world = Matrix.Translation((-0.25 * p['pid'], 0, 0)) @ p['high'].matrix_world
    Q.add_piece_uv(low, pid)
    nt = mt.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ib = nt.nodes['BAKE_IMG']; ib.image = bpy.data.images.load(p_bc, check_existing=False)
    nt.links.new(ib.outputs['Color'], bsdf.inputs['Base Color'])
    # estático armado (antes de pesar)
    st = Q.link(bpy.data.objects.new('SM_Sensor4_SC', low.data.copy()))
    st.data.name = 'SM_Sensor4_SC'
    # esqueleto
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.02)]
    weights = {'root': np.zeros(len(me.vertices))}
    for p in pieces:
        bones.append(dict(name=p['bone'], matrix=Matrix.Translation(p['c']), length=0.008, parent='root'))
        weights[p['bone']] = (np.abs(pid - p['pid']) < 0.5).astype(float)
    rig = Q.build_rig('SK_Sensor4_SC_Rig', bones)
    Q.skin(low, rig, weights)
    back, prog = Q.back, Q.prog

    def pose(t):
        out = {'root': Matrix.Identity(4)}
        for p in pieces:
            pp = prog(t, p['t0'], p['t1'])
            if pp <= 0.0:
                out[p['bone']] = Matrix.Translation(p['c']) @ Matrix.Diagonal((1e-4, 1e-4, 1e-4, 1)); continue
            s = max(1e-4, back(pp, 1.25)); q = back(pp, 0.55); r = back(pp, 0.9)
            rot = Euler(tuple(x * (1.0 - r) for x in p['rot']))
            out[p['bone']] = Matrix.Translation(p['c'] + p['off'] * (1.0 - q)) @ rot.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
        return out

    sc.render.fps = Q.FPS
    order = [['root'], [p['bone'] for p in pieces]]
    nA, nD = int(round(D_ARMADO * Q.FPS)), int(round(D_DESARMADO * Q.FPS))
    Q.key_action(rig, 'A_Sensor4_Armado_SC', nA, lambda f: pose(f / Q.FPS), order)
    Q.key_action(rig, 'A_Sensor4_Desarmado_SC', nD, lambda f: pose(D_ARMADO * (1.0 - f / nD)), order)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    # ondas en baja (misma forma: cada anillo con el contorno de la lente, se abre en cono; UV v a lo largo)
    rL, z0 = META['rL'], META['ring_z']
    NT, rows = WAVES_LOW['nt'], WAVES_LOW['rows']
    th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    rt = G['R_outline'](th) / G['RREF']
    v = np.linspace(0, 1, rows)
    rr = rL * (1 + W['flare'] * v ** W['flareP'])
    zz = z0 - 0.4 - W['length'] * v
    verts = [(rr[i] * rt[j] * math.cos(th[j]), rr[i] * rt[j] * math.sin(th[j]), zz[i]) for i in range(rows) for j in range(NT)]
    faces = [(i * NT + j, i * NT + (j + 1) % NT, (i + 1) * NT + (j + 1) % NT, (i + 1) * NT + j) for i in range(rows - 1) for j in range(NT)]
    V = np.array(verts) * 0.001 - np.array(META['ctr'])[None, :]
    wme = bpy.data.meshes.new('SM_Sensor4Waves_SC')
    wme.from_pydata(V.tolist(), [], faces); wme.update()
    uvl = wme.uv_layers.new(name='UV0')
    loops = []
    for f in faces:
        for k, vid in enumerate(f):
            i, j = divmod(vid, NT)
            u = j / NT
            if k in (1, 2) and j == 0:
                u = 1.0
            loops.append((u, v[i]))
    uvl.data.foreach_set('uv', np.array(loops, dtype=np.float32).ravel())
    wme.shade_smooth()
    wm = bpy.data.materials.new('M_Sensor4Waves_SC'); wme.materials.append(wm)
    wob = Q.link(bpy.data.objects.new('SM_Sensor4Waves_SC', wme))
    R['export']['waves_tris'] = Q.tri_count(wme)
    # FBX
    for o in list(sc.objects):
        o.hide_set(o not in (low, rig, st, wob))
    Q.export_fbx(os.path.join(DST, 'SK_Sensor4_SC.fbx'), [rig, low], anim=True)
    Q.export_fbx(os.path.join(DST, 'SM_Sensor4_SC.fbx'), [st], anim=False)
    Q.export_fbx(os.path.join(DST, 'SM_Sensor4Waves_SC.fbx'), [wob], anim=False)
    info = dict(unidades='Blender: metros; origen en el centro del sensor (caja). Unreal: cm.',
                material_slot='M_Sensor4_SC', texturas=['T_Sensor4_BC.png', 'T_Sensor4_N.png', 'T_Sensor4_M.png'],
                duraciones_s=dict(armado=D_ARMADO, desarmado=D_DESARMADO), fps=Q.FPS,
                cara_de_contacto='-Z (las ondas salen hacia -Z, desde el anillo de la lente)',
                ondas=dict(malla='SM_Sensor4Waves_SC', material_slot='M_Sensor4Waves_SC', largo_m=W['length'] * 0.001,
                           bandas=W['count'], sigma=W['sigma'], entrada=[0, W['fadeIn']], salida=[W['fadeOut0'], 1.0],
                           opacidad=W['opacity'], color=W['color'], intensidad=W['strength'], periodo_s=1.1),
                piezas=[dict(hueso=p['bone'], piece_id=p['pid'], pos_m=[round(x, 5) for x in p['c']],
                             desde_m=list(p['off']), giro_inicial_grados=[round(math.degrees(x), 1) for x in p['rot']],
                             tiempo_s=[p['t0'], p['t1']], tris=R['export']['tris'][p['name']][1]) for p in pieces])
    with open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    R['export']['tris_total'] = Q.tri_count(low.data)
    keep = {low, rig, st, wob}
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'Sensor4_Quest.blend'))
    R['export']['total_s'] = round(time.time() - t_start, 1)
