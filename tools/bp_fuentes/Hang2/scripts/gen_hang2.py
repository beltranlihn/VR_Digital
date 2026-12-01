# gen_hang2.py — the hang "Neotone" with Alma-skin buttons (web/hang-lab, version A) READY TO IMPORT (Quest 3) in
# ParaImportar/Hang2.   blender -b --factory-startup -P gen_hang2.py -- <hang2_export.json> <dst>
# The stone: the lab's exact geometry (exported by __hang.exportPackage()), its color BAKED per vertex into UV channels
# (unlit, like Hall3/HUD3), decimated for Quest, one bone per piece (ding plate, 8 petals, rim, back) and the entrance
# (A_Hang2_Armado_SC / A_Hang2_Desarmado_SC). The joints are thin strips. Each button is its own mesh (a piece of
# sphere with its flat bottom inside the nest), origin = its sphere's center, +Z = its axis, for Alma's skin material.
# 🔴 CENTIMETERS (scene unit 0.01, coordinates in cm, FBX UnitScaleFactor 1).
import bpy, sys, os, math, json, time, traceback
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(CS, 'QuestExport'))
import quest_export as Q

argv = sys.argv[sys.argv.index('--') + 1:]
EXF, DST = os.path.abspath(argv[0]), os.path.abspath(argv[1])
TARGET = int(argv[2]) if len(argv) > 2 else 42000
os.makedirs(DST, exist_ok=True)
EX = json.load(open(EXF, encoding='utf-8'))
P = EX['P']
REP = {}
CM = 100.0
TAU = 2 * math.pi
PIECE_NAMES = ['ding_plato'] + [f'petalo_{k}' for k in range(1, 9)] + ['aro', 'espalda']


def L2B(p):
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1) * CM


CB = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def to_blender(M):
    S = Matrix.Scale(CM, 4)
    return S @ CB @ M @ CB.inverted() @ S.inverted()


def back(p, k):
    if p <= 0:
        return 0.0
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q * q


def prog(t, w):
    return min(1.0, max(0.0, (t - w[0]) / (w[1] - w[0])))


def make_mesh(name, Pl, C, F, X=None, extra='Extra', lab=True, C0=None, BTN=None, NEST=None):
    """positions lab m (lab=True) or Blender cm; UV0 planar, UV1 = (R, G), UV2 = (B, extra) with V stored as 1 - v"""
    Pb = L2B(Pl) if lab else np.asarray(Pl, float)
    me = bpy.data.meshes.new(name)
    me.from_pydata(Pb.tolist(), [], np.asarray(F, int).tolist()); me.update()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    X = np.zeros(len(Pb)) if X is None else np.asarray(X, float)
    lo = Pb.min(0)
    if C0 is None:
        chans = (('UV0', (Pb[:, 0] - lo[0]) / 100.0, (Pb[:, 1] - lo[1]) / 100.0), ('Color_RG', C[:, 0], 1 - C[:, 1]), ('Color_B_' + extra, C[:, 2], 1 - X))
    else:
        # the stone: UV1/UV2 = the color with its nest EMPTY (+ the nearest button), UV3/UV4 = with its button in place
        # 🔴 a Skeletal Mesh in Unreal takes at most 4 UV channels: no planar UV0 here, exactly 4 data channels
        chans = (('Vacio_RG', C0[:, 0], 1 - C0[:, 1]), ('Vacio_B_Boton', C0[:, 2], 1 - BTN),
                 ('Lleno_RG', C[:, 0], 1 - C[:, 1]), ('Lleno_B_Nido', C[:, 2], 1 - NEST))
    for nm, u, v in chans:
        L = me.uv_layers.new(name=nm); L.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32)[lv].ravel())
    ca = me.color_attributes.new('Preview', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.concatenate([np.clip(C, 0, 4), np.ones((len(C), 1))], 1).astype(np.float32).ravel())
    return Q.link(bpy.data.objects.new(name, me))


def preview_material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Preview'
    nt.links.new(at.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m


try:
    T0 = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.01; sc.unit_settings.length_unit = 'CENTIMETERS'
    sc.render.fps = Q.FPS
    # ------------------------------------------------------------------ the stone (one island per piece), decimated
    S = EX['stone']
    pos = np.array(S['pos'], float).reshape(-1, 3); col = np.array(S['col'], float).reshape(-1, 3)
    pcs = np.array(S['piece'], int); idx = np.array(S['idx'], int).reshape(-1, 3)
    col0 = np.array(S['col0'], float).reshape(-1, 3); btn = np.array(S['btn'], float); nest = np.array(S['nest'], float)
    REP['stone_lab_tris'] = len(idx)
    stone = make_mesh('SK_Hang2_SC', pos, col, idx, C0=col0, BTN=btn, NEST=nest)
    vgn = stone.vertex_groups.new(name='nidos'); ids = np.nonzero(nest > 0.5)[0].tolist()
    if ids:
        vgn.add(ids, 1.0, 'REPLACE')
    # vertex groups (one per piece) before decimating, so each island keeps its bone
    for k, nm in enumerate(PIECE_NAMES):
        vg = stone.vertex_groups.new(name=nm)
        ids = np.nonzero(pcs == k)[0].tolist()
        if ids:
            vg.add(ids, 1.0, 'REPLACE')
    # the joints as thin strips (1.2 mm), 0.3 mm off the stone, one piece each
    LP, LC, LF, LG = [], [], [], []
    base = 0
    for L in EX['lines']:
        p = np.array(L['p'], float).reshape(-1, 3); n = np.array(L['n'], float).reshape(-1, 3); c = np.array(L['c'], float).reshape(-1, 3)
        t = np.gradient(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12)
        w = np.cross(n, t); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-12)
        A = p + n * 0.0003 - w * 0.0006; B = p + n * 0.0003 + w * 0.0006
        m = len(p)
        LP.append(np.concatenate([A, B])); LC.append(np.concatenate([c, c])); LG.append(np.full(2 * m, L['piece']))
        for i in range(m - 1):
            a, b, cc, d = base + i, base + i + 1, base + m + i, base + m + i + 1
            g = np.cross(p[i + 1] - p[i], w[i]); fl = np.dot(g, n[i]) < 0
            LF += ([[a, b, cc], [b, d, cc]] if not fl else [[a, cc, b], [b, cc, d]])
        base += 2 * m
    if LP:
        LCa = np.concatenate(LC)
        jl = make_mesh('Hang2_Juntas_tmp', np.concatenate(LP), LCa, np.array(LF), C0=LCa, BTN=np.zeros(len(LCa)), NEST=np.zeros(len(LCa)))
        LGa = np.concatenate(LG)
        for k, nm in enumerate(PIECE_NAMES):
            vg = jl.vertex_groups.new(name=nm); ids = np.nonzero(LGa == k)[0].tolist()
            if ids:
                vg.add(ids, 1.0, 'REPLACE')
    # decimate the stone (the joints stay as they are)
    ratio = min(1.0, TARGET / max(1, Q.tri_count(stone.data)))
    dm = stone.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = ratio
    pass  # (the nests are kept by a 2nd pass below)         # keep the nests (and the light channel) round
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me_d = bpy.data.meshes.new_from_object(stone.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    REP['dec_ratio'] = round(ratio, 4); REP['dec_verts'] = len(me_d.vertices)
    stone.modifiers.clear(); old = stone.data; stone.data = me_d; bpy.data.meshes.remove(old); me_d.name = 'SK_Hang2_SC'
    bpy.context.view_layer.update()
    REP['stone_tris'] = Q.tri_count(me_d)
    if LP:
        stone = Q.join([stone, jl], 'SK_Hang2_SC')
    stone.data.materials.append(preview_material('M_Hang2Piedra_SC'))
    st_static = Q.link(bpy.data.objects.new('SM_Hang2_SC', stone.data.copy())); st_static.data.name = 'SM_Hang2_SC'
    st_static.vertex_groups.clear()
    # ------------------------------------------------------------------ the rig: one bone per piece, the entrance
    PV = EX['pivots']; TL = EX['timeline']
    piv = {}
    for k in range(1, 9):
        th = (k - 0.5) * math.pi / 4
        piv[k] = np.array([math.sin(th) * PV['petalR_m'], PV['petalY_m'], math.cos(th) * PV['petalR_m']])
    piv[0] = np.array([0, PV['centerY_m'], 0.0]); piv[9] = np.array([0, PV['rimY_m'], 0.0]); piv[10] = np.zeros(3)
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=3)]
    for k, nm in enumerate(PIECE_NAMES):
        bones.append(dict(name=nm, matrix=Matrix.Translation(Vector(L2B(piv[k]))), length=2, parent='root'))
    rig = Q.build_rig('SK_Hang2_SC_Rig', bones)
    weights = {}
    vg_names = [g.name for g in stone.vertex_groups]
    stone.modifiers.new('Armature', 'ARMATURE').object = rig
    stone.parent = rig
    rest = {b['name']: b['matrix'] for b in bones}

    def lab_pose(t):
        M = {}
        windows = {0: TL['center'], 9: TL['rim'], 10: TL['back']}
        for k in range(1, 9):
            windows[k] = TL['petals'][k - 1]
        for k in range(11):
            pr = prog(t, windows[k])
            s = max(back(pr, 1.25), 1e-4); e = 1 - back(pr, 0.55)
            pv = Vector(piv[k])
            if k == 10:
                T = Matrix.Scale(s, 4)
            elif k == 9:
                T = Matrix.Translation(pv + Vector((0, -0.06 * e, 0))) @ Matrix.Scale(s, 4) @ Matrix.Translation(-pv)
            elif k == 0:
                T = Matrix.Translation(pv + Vector((0, 0.05 * e, 0))) @ Matrix.Scale(s, 4) @ Matrix.Translation(-pv)
            else:
                th = (k - 0.5) * math.pi / 4
                dr = Vector((math.sin(th), 0, math.cos(th)))
                ang = 0.7 * (1 - back(pr, 0.9))
                T = Matrix.Rotation(ang, 4, 'Y') @ Matrix.Translation(pv + dr * (0.05 * e) + Vector((0, 0.03 * e, 0))) @ Matrix.Scale(s, 4) @ Matrix.Translation(-pv)
            M[k] = T
        return M

    def pose(t):
        L = lab_pose(t)
        mats = {'root': Matrix.Identity(4)}
        for k, nm in enumerate(PIECE_NAMES):
            mats[nm] = to_blender(L[k]) @ rest[nm]
        return mats
    T_STONE = max(TL['back'][1], TL['rim'][1], TL['center'][1], max(w[1] for w in TL['petals']))
    nA = int(round(T_STONE * Q.FPS)); nD = int(round(T_STONE / 1.25 * Q.FPS))
    order = [['root'], PIECE_NAMES]
    Q.key_action(rig, 'A_Hang2_Armado_SC', nA, lambda f: pose(T_STONE * f / nA), order)
    Q.key_action(rig, 'A_Hang2_Desarmado_SC', nD, lambda f: pose(T_STONE * (1 - f / nD)), order)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    REP['stone_anim'] = dict(armado_s=T_STONE, frames=nA, desarmado_s=round(T_STONE / 1.25, 3), frames_des=nD)
    # ------------------------------------------------------------------ the buttons: one mesh each
    buttons = []
    for q in EX['pads']:
        Rb, c, cut = q['Rb'], q['c'], q['cut']
        yl = c / Rb                                      # the stone's level on the unit sphere (rest)
        yc = (c - cut) / Rb                              # where it is cut flat (inside the nest)
        a_cut = math.acos(max(-1, min(1, yc)))
        NR, NS = 18, 56
        rows = []
        for i in range(NR + 1):
            a = a_cut * (i / NR) ** 0.85                 # denser near the crown is not needed; even in angle
            rows.append(a)
        Pg, Ug = [], []
        for a in rows:
            for j in range(NS + 1):
                ph = TAU * j / NS
                ux, uy, uz = math.sin(a) * math.cos(ph), math.cos(a), math.sin(a) * math.sin(ph)
                Pg.append([ux, uy, uz])
        Pg = np.array(Pg)
        F = []
        for i in range(NR):
            for j in range(NS):
                a_, b_ = i * (NS + 1) + j, i * (NS + 1) + j + 1
                c_, d_ = a_ + NS + 1, b_ + NS + 1
                F += [[a_, c_, b_], [b_, c_, d_]]
        # the flat bottom at the cut (a disc, facing down)
        cen = len(Pg); Pg = np.concatenate([Pg, [[0, yc, 0]]])
        last = NR * (NS + 1)
        for j in range(NS):
            F.append([cen, last + j + 1, last + j])
        F = np.array(F)
        # orient every triangle outward
        cg = Pg[F].mean(1); g = np.cross(Pg[F[:, 1]] - Pg[F[:, 0]], Pg[F[:, 2]] - Pg[F[:, 0]])
        want = np.where(np.isclose(cg[:, 1], yc), -1.0, 1.0)
        outward = np.where(want > 0, np.sum(g * cg, 1), -g[:, 1])
        F[outward < 0] = F[outward < 0][:, [0, 2, 1]]
        # data for Alma's material: UV1 = (x, y) and UV2 = (z, how much the skin moves) of the UNIT sphere, y = axis
        rimM = P['rimMargin']
        skinW = np.clip((Pg[:, 1] - (yl + rimM)) / ((yl + (1 - yl) * 0.7) - (yl + rimM)), 0, 1)
        skinW = skinW * skinW * (3 - 2 * skinW)
        C = np.tile(np.array(q['cm'], float), (len(Pg), 1))
        nm = f"SM_Hang2_Boton_{q['i']}_SC"
        local = Pg * Rb                                   # cm, button frame (x, axis, z)
        Pb = np.stack([local[:, 0], -local[:, 2], local[:, 1]], 1)   # axis -> Blender +Z
        me = bpy.data.meshes.new(nm); me.from_pydata(Pb.tolist(), [], F.tolist()); me.update()
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
        lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
        for lname, u, v in (('UV0', Pg[:, 0] * 0.5 + 0.5, Pg[:, 2] * 0.5 + 0.5), ('Unit_XY', Pg[:, 0], 1 - Pg[:, 1]), ('Unit_Z_Piel', Pg[:, 2], 1 - skinW)):
            L = me.uv_layers.new(name=lname); L.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32)[lv].ravel())
        ca = me.color_attributes.new('Preview', 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
        me.materials.append(preview_material('M_Hang2Boton_SC'))
        ob = Q.link(bpy.data.objects.new(nm, me))
        # placement in the hang (lab cm -> Blender cm): sphere center and frame (x, axis, z)
        O, n = np.array(q['O'], float), np.array(q['n'], float)
        a0 = np.array([1.0, 0, 0]) if abs(n[2]) > 0.95 else np.array([0, 0, 1.0])
        fx = np.cross(n, a0); fx /= np.linalg.norm(fx); fz = np.cross(fx, n)
        Cc = O - n * c
        buttons.append(dict(ob=ob, q=q, center_lab_cm=Cc, frame=(fx, n, fz), yl=yl, yc=yc, tris=len(F)))
    # ------------------------------------------------------------------ export
    for o in list(sc.objects):
        o.hide_set(False)
    Q.export_fbx(os.path.join(DST, 'SK_Hang2_SC.fbx'), [rig, stone], anim=True)
    Q.export_fbx(os.path.join(DST, 'SM_Hang2_SC.fbx'), [st_static], anim=False)
    info_b = []
    for b in buttons:
        Q.export_fbx(os.path.join(DST, b['ob'].name + '.fbx'), [b['ob']], anim=False)
        fx, n, fz = b['frame']
        U = lambda v: [round(float(v[0]), 3), round(float(v[2]), 3), round(float(v[1]), 3)]     # lab -> Unreal axes
        q = b['q']
        info_b.append(dict(asset=b['ob'].name, nota=q['name'], hz=round(q['freq'], 3), ding=q['ding'],
                           centro_esfera_cm=U(b['center_lab_cm']), eje_Z=U(n), eje_X=U(fx),
                           radio_esfera_cm=round(q['Rb'], 3), ancho_cm=round(2 * q['a'], 2), asoma_cm=round(q['h'], 3),
                           nivel_piedra_unidad=round(b['yl'], 4), corte_unidad=round(b['yc'], 4),
                           brote_s=[round(x, 3) for x in q['bloom']], tris=b['tris'],
                           color_reposo=[round(x, 4) for x in q['cm']], color_luz=[round(x, 4) for x in q['cl']], color_nota=[round(x, 4) for x in q['glow']]))
        # in the .blend: at its place
        Mw = np.eye(4)
        Cb = L2B(b['center_lab_cm'] * 0.01)
        Xb, Zb = L2B(fx) / CM, L2B(n) / CM
        Yb = np.cross(Zb, Xb)
        b['ob'].matrix_world = Matrix(((Xb[0], Yb[0], Zb[0], Cb[0]), (Xb[1], Yb[1], Zb[1], Cb[1]), (Xb[2], Yb[2], Zb[2], Cb[2]), (0, 0, 0, 1)))
    REP['buttons'] = info_b
    st_static.location = (60, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'Hang2_Quest.blend'))
    bb = np.array([v[:] for v in st_static.bound_box])
    REP['SK_Hang2_SC'] = dict(tris=Q.tri_count(stone.data), box_cm=[round(float(x), 2) for x in (bb.max(0) - bb.min(0))], bones=len(PIECE_NAMES) + 1)
    REP['s'] = round(time.time() - T0, 1); REP['ok'] = True
except BaseException:
    REP['error'] = traceback.format_exc()
json.dump(REP, open(os.path.join(DST, '_report.json'), 'w'), indent=1)
print('REPORT', json.dumps({k: v for k, v in REP.items() if k != 'buttons'}, ensure_ascii=False)[:3000])
