# export_mando2.py — deja el mando v2 "en capas" (paleta B: blancos + divisiones oscuras) LISTO PARA IMPORTAR en Unreal.
# Lo llama gen_mando_v2.py con MV_EXPORT=1. Salida: VR_Test/Saved/ClaudeScripts/ParaImportar/MandoV2/
#   SK_Mando2_R_SC.fbx / SK_Mando2_L_SC.fbx   mando con esqueleto (8 piezas rígidas) + 3 tomas:
#                                             armado 1,5 s · desarmado 1,2 s · gatillo 0,2 s (0 → 14°, lineal)
#   SM_Mando2_Cuerpo_{R,L}_SC.fbx             el cuerpo armado, estático (mismo marco que SM_QuestCtrl_Body_*)
#   SM_Mando2_Gatillo_{R,L}_SC.fbx            el gatillo con ORIGEN EN LA BISAGRA (mismo pivote que SM_QuestCtrl_Trigger_*)
#   SM_Mando2Perla_SC.fbx                     la punta del dibujo (origen en su centro, eje = +X)
#   T_Mando2_BC/_N/_M.png                     color · normal (DirectX) · máscara (R perla, G luz, B gatillo)
#   piezas.json · Mando2_Quest.blend
import bpy, bmesh, math, os, sys, json, time
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'QuestExport')))
import quest_export as Q
import mv_anim as MA

DST = os.path.normpath(os.path.join(HERE, '..', '..', 'ParaImportar', 'MandoV2'))
TEX = 2048
S = Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0))          # espejo X: mano izquierda
BODY = ('MV2_Tapa', 'MV2_Cuello', 'MV2_CascaraAdelante', 'MV2_CascaraAtras', 'MV2_Pie')
PIECES = [  # pieza del generador, corto, hueso, PieceId, triángulos de la baja
    ('MV2_Tapa', 'Tapa', 'pieza_tapa', 1, 2000),
    ('MV2_Cuello', 'Cuello', 'pieza_cuello', 2, 3000),
    ('MV2_CascaraAdelante', 'CascaraAdelante', 'pieza_cascara_adelante', 3, 1400),
    ('MV2_CascaraAtras', 'CascaraAtras', 'pieza_cascara_atras', 4, 1800),
    ('MV2_Pie', 'Pie', 'pieza_pie', 5, 700),
    ('MV2_Gatillo', 'Gatillo', 'gatillo', 6, 900),
    ('MV2_Emisor', 'Emisor', 'emisor', 7, 120),
    ('MV2_Perla', 'Perla', 'perla', 8, 500),
]
GATILLO_DEG, GATILLO_S = 14.0, 0.2
# 🔴 con 1 / 3 mm, en el hueco del gatillo (cóncavo) la baja se aparta de la alta más que el rayo: mancha negra (sin impacto)
EXTR, MAXRAY = 0.0015, 0.006


def emis_mat(name, rgb):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for nn in list(nt.nodes):
        if nn.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(nn)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*rgb, 1)
    nt.links.new(em.outputs[0], next(nn for nn in nt.nodes if nn.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


# Cada pieza del cuerpo = el cuerpo CERRADO ∩ semiespacios (plano, conservar el lado +). Se corta plano por plano y cada
# corte se tapa en SU plano (como el sensor v4). 🔴 Tapar después el borde abierto de cada pieza fallaba: el cuello se afina
# hasta cero atrás y su borde de arriba y el de abajo forman UN lazo no plano; la tapa asomaba por fuera (parche oscuro).
CUTS = {
    'MV2_Tapa': [('cap', True)],
    'MV2_Pie': [('cap', False), ('end', True)],
    'MV2_Cuello': [('cap', False), ('end', False), ('col', False)],
    'MV2_CascaraAdelante': [('cap', False), ('end', False), ('col', True), ('fb', True)],
    'MV2_CascaraAtras': [('cap', False), ('end', False), ('col', True), ('fb', False)],
}
BODY_LOW_TRIS = 8400


def body_low(G):
    """El cuerpo cerrado y liso (la superficie calculada, sin hendiduras: van en el normal map), diezmado."""
    bpy.ops.wm.obj_import(filepath=os.path.join(G['SRC'], 'qc_cage_body_R_fit.obj'), forward_axis='Y', up_axis='Z')
    ob = bpy.context.selected_objects[0]
    m = ob.modifiers.new('sub', 'SUBSURF'); m.levels = 2
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    for p in me.polygons:
        p.use_smooth = True
    src = Q.link(bpy.data.objects.new('__cuerpo_liso', me))
    lo, n0, n1 = Q.decimate_copy(src, '__cuerpo_bajo', BODY_LOW_TRIS)
    bpy.data.objects.remove(src, do_unlink=True)
    return lo, n0, n1


def cut_low(src_me, name, cuts, PL, gap):
    bm = bmesh.new(); bm.from_mesh(src_me)
    for key, keep_pos in cuts:
        n, c, w = PL[key]
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=Vector(c),
                               plane_no=Vector(n), clear_inner=keep_pos, clear_outer=not keep_pos)
        fr = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        for f in fr['faces']:
            f.material_index = gap; f.smooth = False
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if not f.smooth and len(f.verts) > 3])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return Q.link(bpy.data.objects.new(name, me))


def paint_caps(low, imgs_vals):
    """Las tapas de corte no tienen alta (los rayos no pegan): se pintan a mano en cada textura (+3 px de borde)."""
    me = low.data
    me.calc_loop_triangles()
    uv = np.zeros(len(me.loops) * 2); me.uv_layers['UV0'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    flat = np.array([not p.use_smooth for p in me.polygons])
    Wd = TEX
    mask = np.zeros((Wd, Wd), dtype=bool)
    for t in me.loop_triangles:
        if not flat[t.polygon_index]:
            continue
        P = uv[list(t.loops)] * Wd
        x0, y0 = np.maximum(np.floor(P.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int) + 1, Wd - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        a, b, c = P
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
        l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
        ins = (l1 >= -0.02) & (l2 >= -0.02) & (1 - l1 - l2 >= -0.02)
        mask[y0:y1 + 1, x0:x1 + 1] |= ins
    for _ in range(3):
        m2 = mask.copy()
        m2[1:] |= mask[:-1]; m2[:-1] |= mask[1:]; m2[:, 1:] |= mask[:, :-1]; m2[:, :-1] |= mask[:, 1:]
        mask = m2
    for px, val in imgs_vals:
        px[mask, :3] = val
    return int(mask.sum())


def shrink_cap_uvs(ob, gap_index, k=0.15):
    """Las tapas de corte solo se ven durante el armado: se achican en el UV y se reempaqueta (más resolución a lo visible)."""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv['UV0']
    caps = [f for f in bm.faces if not f.smooth]          # (al unir objetos sin materiales el índice se pierde: solo el plano)
    seen = set()
    for f0 in caps:
        if f0 in seen:
            continue
        isl, stack = [], [f0]
        seen.add(f0)
        while stack:
            f = stack.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen and not g.smooth:
                        seen.add(g); stack.append(g)
        cs = [l[uv].uv.copy() for f in isl for l in f.loops]
        c = sum(cs, Vector((0, 0))) / len(cs)
        for f in isl:
            for l in f.loops:
                l[uv].uv = c + (l[uv].uv - c) * k
    bm.to_mesh(me); bm.free()
    Q.select_only([ob], ob)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    return len(caps)


def sub_mesh(src_me, pids, name, xform=None, mirror=False):
    """Copia de la malla baja con solo las piezas `pids` (atributo PID), transformada."""
    me = src_me.copy(); me.name = name
    bm = bmesh.new(); bm.from_mesh(me)
    lay = bm.verts.layers.float.get('PID')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if int(round(v[lay])) not in pids], context='VERTS')
    bm.to_mesh(me); bm.free()
    if xform is not None:
        me.transform(xform)
    if mirror:
        me.transform(S); me.flip_normals()
    me.update()
    return Q.link(bpy.data.objects.new(name, me))


def run(G):
    t_start = time.time()
    R = G['REPORT']; R['export'] = {}
    os.makedirs(DST, exist_ok=True)
    sc = bpy.context.scene
    MI, srgb, bsdf = G['MI'], G['srgb'], G['bsdf']
    piv, hax, nose, pc = Vector(G['piv']), Vector(G['hax']), Vector(G['nose']), Vector(G['pc'])
    fwd = Vector(G['F']['fwd'])
    src = {o.name: o for o in G['pieces'] + [G['trig'], G['pearl'], G['emit']]}
    cents = {}
    for o in G['pieces']:
        co = np.array([v.co[:] for v in o.data.vertices]); cents[o.name] = Vector(co.mean(0))
    SP = {sp['name']: sp for sp in MA.specs(G['F'], cents, piv, hax, nose, pc)}
    # ---- altos: solo la superficie de afuera (sin cáscara ni tapa: así ningún rayo del horneado pega en un corte)
    PL = G['F']['PL']
    blo, b0, b1 = body_low(G)
    R['export']['cuerpo_bajo'] = [b0, b1]
    pieces = []
    for gname, short, bone, pid, tgt in PIECES:
        so = src[gname]
        me = so.data.copy(); me.name = 'HIGH_' + short
        if gname in BODY:
            bm = bmesh.new(); bm.from_mesh(me)
            lay = bm.faces.layers.int.get('shell')
            if lay is not None:
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] == 1], context='FACES')
            bm.to_mesh(me); bm.free()
        me.transform(so.matrix_world)
        hi = Q.link(bpy.data.objects.new('HIGH_' + short, me))
        so.hide_render = True; so.hide_set(True)
        if gname in BODY:
            lo = cut_low(blo.data, 'LOW_' + short, CUTS[gname], PL, MI['Gap'])
            n0, n1 = Q.tri_count(hi.data), Q.tri_count(lo.data)
        else:
            lo, n0, n1 = Q.decimate_copy(hi, 'LOW_' + short, tgt)
        Q.set_point_attr(lo, 'PID', float(pid))
        rest = Matrix.Translation(SP[gname]['c'])
        pieces.append(dict(g=gname, short=short, bone=bone, pid=pid, high=hi, low=lo, rest=rest))
        R['export'].setdefault('tris', {})[short] = [n0, n1]
    # ---- explotar para hornear (cada pieza lejos: las caras de corte coinciden armado)
    for p in pieces:
        e = Matrix.Translation((0.25 * p['pid'], 0, 0))
        p['high'].matrix_world = e @ p['high'].matrix_world
        p['low'].matrix_world = e @ p['low'].matrix_world
    bpy.data.objects.remove(blo, do_unlink=True)
    low = Q.join([p['low'] for p in pieces], 'SK_Mando2_R_SC')
    Q.unwrap(low)
    R['export']['tapas_uv_achicadas'] = shrink_cap_uvs(low, MI['Gap'])
    mt = Q.bake_material(low, 'M_Mando2_SC')
    highs = [p['high'] for p in pieces]
    # el color de la perla y de la luz lo pone el material en Unreal: en el color horneado van blancos
    pm, lm = G['pearl_m'], G['pring_m']
    keep_pm = tuple(bsdf(pm).inputs['Base Color'].default_value); keep_lm = tuple(bsdf(lm).inputs['Base Color'].default_value)
    bsdf(pm).inputs['Base Color'].default_value = (*srgb('#F2F4FA'), 1)
    bsdf(lm).inputs['Base Color'].default_value = (*srgb('#F7F8FC'), 1)
    t0 = time.time()
    sc.cycles.samples = 8
    img_bc = Q.new_image('T_Mando2_BC', TEX, data=False)
    Q.bake(low, highs, img_bc, 'DIFFUSE', EXTR, MAXRAY, pass_filter={'COLOR'})
    img_n = Q.new_image('T_Mando2_N', TEX)
    Q.bake(low, highs, img_n, 'NORMAL', EXTR, MAXRAY)
    bsdf(pm).inputs['Base Color'].default_value = keep_pm; bsdf(lm).inputs['Base Color'].default_value = keep_lm
    # máscara: R = cuerpo de la perla (se tiñe del pincel) · G = luz (emisor + banda de la perla) · B = gatillo
    restores = []
    blk = emis_mat('__k', (0, 0, 0)); red = emis_mat('__r', (1, 0, 0)); grn = emis_mat('__g', (0, 1, 0)); blu = emis_mat('__b', (0, 0, 1))
    for p in pieces:
        me = p['high'].data
        old = [m for m in me.materials]
        restores.append((me, old))
        for i in range(len(old)):        # slot por slot (materials.clear() borraría el material de cada cara)
            if p['g'] == 'MV2_Perla':
                me.materials[i] = red if i == 0 else grn
            elif p['g'] == 'MV2_Emisor':
                me.materials[i] = grn
            elif p['g'] == 'MV2_Gatillo':
                me.materials[i] = blu
            else:
                me.materials[i] = blk
    sc.cycles.samples = 4
    img_m = Q.new_image('T_Mando2_M', TEX)
    Q.bake(low, highs, img_m, 'EMIT', EXTR, MAXRAY)
    for me, old in restores:
        for i, m in enumerate(old):
            me.materials[i] = m
    _px = Q.pixels(img_m)
    R['export']['m_max'] = [round(float(_px[..., i].max()), 3) for i in range(3)]
    R['export']['bake_s'] = round(time.time() - t0, 1)
    bc = Q.pixels(img_bc); bc[..., 3] = 1.0
    nn = Q.pixels(img_n); nn[..., 1] = 1.0 - nn[..., 1]; nn[..., 3] = 1.0
    mm = Q.pixels(img_m); mm[..., 3] = 1.0
    gap = tuple(int(G['COL']['Gap'][k:k + 2], 16) / 255.0 for k in (1, 3, 5))
    R['export']['tapas_px'] = paint_caps(low, [(bc, gap), (nn, (0.5, 0.5, 1.0)), (mm, (0.0, 0.0, 0.0))])
    p_bc, p_n, p_m = [os.path.join(DST, f'T_Mando2_{s}.png') for s in ('BC', 'N', 'M')]
    Q.save_png(img_bc, p_bc, bc); Q.save_png(img_n, p_n, nn); Q.save_png(img_m, p_m, mm)
    # ---- volver a armar
    me = low.data
    co = Q.get_co(me); pid = Q.get_point_attr(me, 'PID')
    for p in pieces:
        co[np.abs(pid - p['pid']) < 0.5, 0] -= 0.25 * p['pid']
    Q.set_co(me, co)
    for p in pieces:
        p['high'].matrix_world = Matrix.Translation((-0.25 * p['pid'], 0, 0)) @ p['high'].matrix_world
    Q.add_piece_uv(low, pid)
    nt = mt.node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ib = nt.nodes['BAKE_IMG']; ib.image = bpy.data.images.load(p_bc, check_existing=False)
    nt.links.new(ib.outputs['Color'], bs.inputs['Base Color'])
    # ---- estáticos: reemplazo directo de las mallas de BP_QuestCtrl_SC (mismo marco y misma bisagra)
    st = {}
    st['SM_Mando2_Cuerpo_R_SC'] = sub_mesh(me, {1, 2, 3, 4, 5, 7}, 'SM_Mando2_Cuerpo_R_SC')
    st['SM_Mando2_Gatillo_R_SC'] = sub_mesh(me, {6}, 'SM_Mando2_Gatillo_R_SC', Matrix.Translation(-piv))
    qp = fwd.to_track_quat('X', 'Z')         # rota el eje de la perla (adelante) a +X
    st['SM_Mando2Perla_SC'] = sub_mesh(me, {8}, 'SM_Mando2Perla_SC', qp.to_matrix().to_4x4().inverted() @ Matrix.Translation(-pc))
    st['SM_Mando2_Cuerpo_L_SC'] = sub_mesh(me, {1, 2, 3, 4, 5, 7}, 'SM_Mando2_Cuerpo_L_SC', mirror=True)
    st['SM_Mando2_Gatillo_L_SC'] = sub_mesh(me, {6}, 'SM_Mando2_Gatillo_L_SC', Matrix.Translation(-piv), mirror=True)
    R['export']['estaticos_tris'] = {k: Q.tri_count(o.data) for k, o in st.items()}
    # ---- esqueleto R
    lowL_me = me.copy(); lowL_me.name = 'SK_Mando2_L_SC'
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.02)]
    weights = {'root': np.zeros(len(me.vertices))}
    for p in pieces:
        bones.append(dict(name=p['bone'], matrix=p['rest'], length=0.006, parent='root'))
        weights[p['bone']] = (np.abs(pid - p['pid']) < 0.5).astype(float)
    rig = Q.build_rig('SK_Mando2_R_SC_Rig', bones)
    Q.skin(low, rig, weights)
    spn = {p['bone']: SP[p['g']] for p in pieces}

    def pose(t):
        out = {'root': Matrix.Identity(4)}
        for p in pieces:
            out[p['bone']] = MA.delta(spn[p['bone']], t) @ p['rest']
        return out

    def pose_gat(f, n):
        out = {'root': Matrix.Identity(4)}
        for p in pieces:
            out[p['bone']] = p['rest']
        out['gatillo'] = MA.gatillo(piv, hax, GATILLO_DEG * f / n) @ [p for p in pieces if p['bone'] == 'gatillo'][0]['rest']
        return out

    sc.render.fps = Q.FPS
    order = [['root'], [p['bone'] for p in pieces]]
    nA, nD, nG = int(round(MA.D_ARMADO * Q.FPS)), int(round(MA.D_DESARMADO * Q.FPS)), int(round(GATILLO_S * Q.FPS))

    def make_takes(rg, suf, mir):
        f_ = (lambda d: {k: S @ v @ S for k, v in d.items()}) if mir else (lambda d: d)
        acts = [Q.key_action(rg, f'A_Mando2_Armado{suf}_SC', nA, lambda f: f_(pose(f / Q.FPS)), order),
                Q.key_action(rg, f'A_Mando2_Desarmado{suf}_SC', nD, lambda f: f_(pose(MA.t_desarmado(f / Q.FPS))), order),
                Q.key_action(rg, f'A_Mando2_Gatillo{suf}_SC', nG, lambda f: f_(pose_gat(f, nG)), order)]
        for pb in rg.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
        return acts

    def hide_all_but(keep):
        for o in list(sc.objects):
            o.hide_set(o not in keep)

    actsR = make_takes(rig, '', False)
    hide_all_but([low, rig])
    Q.export_fbx(os.path.join(DST, 'SK_Mando2_R_SC.fbx'), [rig, low], anim=True)
    # el exportador ("All Actions") toma TODAS las acciones que encajan con los huesos: sacar las R antes de exportar la L
    for a in actsR:
        bpy.data.actions.remove(a)
    # ---- esqueleto L (espejo X: malla, reposo y tomas)
    lowL_me.transform(S); lowL_me.flip_normals(); lowL_me.update()
    lowL = Q.link(bpy.data.objects.new('SK_Mando2_L_SC', lowL_me))
    bonesL = [dict(b, matrix=S @ b['matrix'] @ S) for b in bones]
    rigL = Q.build_rig('SK_Mando2_L_SC_Rig', bonesL)
    Q.skin(lowL, rigL, weights)
    actsL = make_takes(rigL, '', True)
    hide_all_but([lowL, rigL])
    Q.export_fbx(os.path.join(DST, 'SK_Mando2_L_SC.fbx'), [rigL, lowL], anim=True)
    for a in actsL:
        a.name = a.name.replace('_SC', '_L_SC')
    make_takes(rig, '', False)               # las de la R otra vez, para el .blend de revisión
    for k, o in st.items():
        hide_all_but([o])
        Q.export_fbx(os.path.join(DST, k + '.fbx'), [o], anim=False)
    # ---- datos para el Director
    info = dict(
        unidades='Blender: metros. Marco = el del Touch Plus oficial, el mismo de SM_QuestCtrl_* (Blender (x,y,z) -> Unreal cm (x,-y,z)).',
        material_slot='M_Mando2_SC', texturas=['T_Mando2_BC.png', 'T_Mando2_N.png', 'T_Mando2_M.png'],
        mascara=dict(R='cuerpo de la perla (se tiñe del color del pincel)', G='luz: emisor + banda de la perla', B='gatillo'),
        tomas=dict(armado=dict(nombre='A_Mando2_Armado_SC', s=MA.D_ARMADO, cuadros=nA),
                   desarmado=dict(nombre='A_Mando2_Desarmado_SC', s=MA.D_DESARMADO, cuadros=nD),
                   gatillo=dict(nombre='A_Mando2_Gatillo_SC', s=GATILLO_S, cuadros=nG, grados=GATILLO_DEG,
                                nota='lineal: tiempo = valor del gatillo (0..1) x 0,2 s')),
        fps=Q.FPS, luz_armado_s=list(MA.LUZ),
        bisagra_gatillo=dict(pivote_m_blender=[round(x, 6) for x in piv], eje_blender=[round(x, 5) for x in hax],
                             pivote_cm_unreal_R=[round(piv.x * 100, 3), round(-piv.y * 100, 3), round(piv.z * 100, 3)],
                             eje_unreal_R=[round(hax.x, 4), round(-hax.y, 4), round(hax.z, 4)]),
        perla=dict(centro_m_blender=[round(x, 5) for x in pc], adelante=[round(x, 4) for x in fwd],
                   nariz_m_blender=[round(x, 5) for x in nose]),
        piezas=[dict(hueso=p['bone'], piece_id=p['pid'], pieza=p['short'], pos_m=[round(x, 5) for x in p['rest'].translation],
                     tiempo_s=[SP[p['g']]['t0'], SP[p['g']]['t1']], desde_m=[round(x, 4) for x in SP[p['g']]['off']],
                     giro_grados=SP[p['g']]['deg'], tris=R['export']['tris'][p['short']][1]) for p in pieces])
    with open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    R['export']['tris_total'] = Q.tri_count(low.data)
    keep = {low, rig, lowL, rigL} | set(st.values())
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in keep:
        o.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'Mando2_Quest.blend'))
    R['export']['total_s'] = round(time.time() - t_start, 1)
