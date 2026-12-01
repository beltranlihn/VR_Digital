# export_hud4.py — the HUD and the loose container (charge option B, approved by Beltrán 2026-11-23 in web/hud-lab)
# READY TO IMPORT (Quest 3) in ParaImportar/HUD3/.
#   blender -b --factory-startup -P export_hud4.py -- <dst dir> <preset.json>
# Same geometry as the lab (gen_hud4.py: analytic pieces, clean topology), a lower sampling for Quest, the approved
# offsets baked in (segments back, the ring raised), the baked shading in UV channels (no vertex colors: exact floats),
# one bone per assembly group (the lab's table), the sheet's growth as morph targets, two takes (assemble / disassemble).
import bpy, sys, os, math, json, time, traceback
import numpy as np
from mathutils import Matrix, Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CS = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(CS, 'QuestExport'))
import quest_export as Q
import gen_hud4 as GH

argv = sys.argv[sys.argv.index('--') + 1:]
DST, PRESET = os.path.abspath(argv[0]), os.path.abspath(argv[1])
os.makedirs(DST, exist_ok=True)
LP = json.load(open(PRESET, encoding='utf-8'))['P']
RC = GH.RC
R = {}
ASM_END = 1.5
T_ARM = LP.get('asmTime', 1.2); T_DES = 0.8 * T_ARM
# lower sampling for Quest (same curves)
GH.G.update(NRING=180, NTC=64, MEM_SPH=8, MEM_FIL=5, NTC_POD=40, H_BACK=0.18, SEG_NE=26, SEG_NS=2, SEG_NC=4, SEG_NR=3,
            H_CDT=0.08, NCC=128, AO_RAYS=64, ESP_WR=1, ESP_RR=3, WW_R=1, WW_RR=3, B_LIFT=0.04)
PIECES = GH.PIECES

# ---- the lab's assembly table (web/hud-lab/main.js), clock 0..1.5, cm
SEGS = lambda k: dict(t=(0.86 + 0.07 * k, 1.18 + 0.07 * k), frm=(0, 0, 1.0), axis=(0, 0, 1), ang=-30)
TABLE = {
    'hud': dict(cara_L=dict(t=(0.00, 0.50), frm=(-3, 0, 3), axis=(0, 1, 0), ang=-30), cara_R=dict(t=(0.06, 0.56), frm=(3, 0, 3), axis=(0, 1, 0), ang=30),
                marco_L=dict(t=(0.18, 0.66), frm=(-1.2, 0, 2.4), axis=(0, 1, 0), ang=-22), marco_R=dict(t=(0.22, 0.70), frm=(1.2, 0, 2.4), axis=(0, 1, 0), ang=22),
                canto_L=dict(t=(0.28, 0.76), frm=(-4, 1.2, -1.2), axis=(0, 0, 1), ang=-26), canto_R=dict(t=(0.32, 0.80), frm=(4, 1.2, -1.2), axis=(0, 0, 1), ang=26),
                espalda_L=dict(t=(0.40, 0.90), frm=(-4, -1.2, -2.5), axis=(0, 0, 1), ang=32), espalda_R=dict(t=(0.44, 0.94), frm=(4, -1.2, -2.5), axis=(0, 0, 1), ang=-32),
                membrana_L=dict(t=(0.50, 0.92), frm=(0, 0, -1.2), axis=(0, 0, 1), ang=0), membrana_R=dict(t=(0.54, 0.96), frm=(0, 0, -1.2), axis=(0, 0, 1), ang=0),
                aro_L=dict(t=(0.60, 1.02), frm=(0, 0, 0.9), axis=(0, 0, 1), ang=40), aro_R=dict(t=(0.64, 1.06), frm=(0, 0, 0.9), axis=(0, 0, 1), ang=-40),
                **{f'seg{k}': SEGS(k) for k in range(5)}),
    'cont': dict(cara=dict(t=(0.00, 0.50), frm=(0, 0.8, 1.8), axis=(1, 0, 0), ang=20), canto=dict(t=(0.12, 0.60), frm=(0, -1.0, -1.2), axis=(1, 0, 0), ang=-22),
                 espalda=dict(t=(0.24, 0.72), frm=(0, 0, -2.4), axis=(1, 0, 0), ang=28), membrana=dict(t=(0.36, 0.82), frm=(0, 0, -0.8), axis=(0, 0, 1), ang=0),
                 aro=dict(t=(0.46, 0.90), frm=(0, 0, 0.6), axis=(0, 0, 1), ang=50),
                 **{f'seg{k}': dict(t=(0.70 + 0.08 * k, 1.05 + 0.08 * k), frm=(0, 0, 0.8), axis=(0, 0, 1), ang=-30) for k in range(5)}),
}
EXTRA = {'hud': dict(sheet=(0.70, 1.15), charge=(1.20, 1.50), soul=(1.05, 1.40)), 'cont': dict(sheet=None, charge=(1.15, 1.45), soul=(0.95, 1.35))}


def group_of(name):
    g = name.replace('pod_', 'espalda_') if name.startswith('pod_') else name
    if '_seg' in g:
        return 'seg' + g.split('_seg')[1]
    return g


def clamp01(x):
    return min(1.0, max(0.0, x))


def back(p, k):
    return 0.0 if p <= 0 else 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2


def smooth(a, b, x):
    t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t)


def pill(dx, dy, rr, hx):
    t1 = rr / max(abs(dy), 1e-4)
    if abs(t1 * dx) <= hx:
        return t1
    ex = math.copysign(hx, dx) if dx != 0 else hx
    de = dx * ex
    return de + math.sqrt(max(de * de - ex * ex + rr * rr, 0.0))


def build(mode):
    GH.ISL.clear(); GH.MODE['m'] = mode
    if mode == 'hud':
        GH.build_hud('B')
    else:
        GH.build_container('B')
    # the approved offsets (lab): the uncharged segments sit back, the ring is raised, the floor goes with it
    dseg = (LP['hEmpty'] - LP['segSink']) * 0.1 / RC          # mm → RC
    dfloor = -LP['segSink'] * 0.1 / RC
    for isl in GH.ISL:
        if isl['piece'] == 'segmento':
            isl['P'] = isl['P'] + np.array([0, 0, dseg])
        elif isl['piece'] == 'piso':
            isl['P'] = isl['P'] + np.outer(isl['lm'], [0, 0, dfloor])
    GH.bake_ao()
    return list(GH.ISL)


def make_asset(mode, tag):
    isls = build(mode)
    # ---------------------------------------------------------------- one mesh: every island, its group, its data
    P, N, F, AO, JD, PZ, GU, MK, GRP, MAT = [], [], [], [], [], [], [], [], [], []
    names = []
    base = 0
    for isl in isls:
        n = len(isl['P'])
        g = group_of(isl['name'])
        if g not in names:
            names.append(g)
        P.append(isl['P'] * RC * 0.01); N.append(isl['N']); AO.append(isl['ao']); JD.append(isl['jd'] * RC)
        PZ.append(np.full(n, PIECES.index(isl['piece']), float)); GU.append(isl['gu'])
        MK.append(np.where(isl['piece'] == 'segmento', isl['lm'], 0.0) if isl['piece'] == 'segmento' else np.zeros(n))
        GRP.append(np.full(n, names.index(g)))
        F.append(isl['F'] + base); MAT.append(np.full(len(isl['F']), 1 if isl['piece'] == 'lamina' else 0))
        base += n
    P = np.concatenate(P); N = np.concatenate(N); AO = np.concatenate(AO); JD = np.concatenate(JD); PZ = np.concatenate(PZ)
    GU = np.concatenate(GU); MK = np.concatenate(MK); GRP = np.concatenate(GRP); F = np.concatenate(F); MAT = np.concatenate(MAT)
    me = bpy.data.meshes.new(f'SK_{tag}_SC')
    me.from_pydata(P.tolist(), [], F.tolist()); me.update()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    me.polygons.foreach_set('material_index', MAT.astype(np.int32))
    lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    lo, hi = P.min(0), P.max(0)
    isL = PZ == PIECES.index('lamina')
    if isL.any():                                                      # UV0: the window, 0..1 (for a texture or the widget)
        wl, wh = P[isL].min(0), P[isL].max(0)
    else:
        wl, wh = lo, hi
    uv0 = np.stack([(P[:, 0] - wl[0]) / max(wh[0] - wl[0], 1e-6), (P[:, 1] - wl[1]) / max(wh[1] - wl[1], 1e-6)], 1)
    # 🔴 Unreal reads every V as 1 − V: we store 1 − value so it reads the value itself
    chans = [('UV0', uv0[:, 0], uv0[:, 1]),
             ('Junta_Pieza', JD, 1 - PZ),
             ('Carga_Cinta', GU, 1 - MK),
             ('AO_Nx', AO, 1 - N[:, 0]),
             ('Ny_Nz', N[:, 1], 1 - N[:, 2])]
    for nm, u, v in chans:
        L = me.uv_layers.new(name=nm)
        L.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32)[lv].ravel())
    me.normals_split_custom_set_from_vertices([tuple(x) for x in N])
    me.materials.append(bpy.data.materials.new(f'M_{tag}_SC'))
    if isL.any():
        me.materials.append(bpy.data.materials.new(f'M_{tag}Lamina_SC'))
    ob = Q.link(bpy.data.objects.new(f'SK_{tag}_SC', me))
    st = Q.link(bpy.data.objects.new(f'SM_{tag}_SC', me.copy())); st.data.name = f'SM_{tag}_SC'
    # ---------------------------------------------------------------- rig: root + one bone per group (pivot = its center)
    piv = {}
    for gi, g in enumerate(names):
        m = GRP == gi; piv[g] = 0.5 * (P[m].min(0) + P[m].max(0))
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.02)]
    for g in names:
        bones.append(dict(name=g, matrix=Matrix.Translation(Vector(piv[g])), length=0.01, parent='root'))
    rig = Q.build_rig(f'SK_{tag}_SC_Rig', bones)
    Q.skin(ob, rig, {g: (GRP == gi).astype(float) for gi, g in enumerate(names)})
    TB = TABLE[mode]

    def pose(T):
        mats = {'root': Matrix.Identity(4)}
        for g in names:
            e = TB.get(g)
            if e is None:
                mats[g] = Matrix.Translation(Vector(piv[g])); continue
            p = clamp01((T - e['t'][0]) / (e['t'][1] - e['t'][0])); k = 1 - back(p, 0.55)
            q = Quaternion(Vector(e['axis']).normalized(), math.radians(e['ang'] * (1 - back(p, 0.9))))
            off = Vector(e['frm']) * 0.01 * k
            mats[g] = Matrix.Translation(Vector(piv[g]) + off) @ q.to_matrix().to_4x4() @ Matrix.Scale(max(back(p, 1.25), 1e-4), 4)
        return mats
    # ---------------------------------------------------------------- the sheet grows like the panel's window (morphs)
    names_m, props = [], None
    sheet = EXTRA[mode]['sheet']
    if sheet and isL.any():
        idx = np.nonzero(isL)[0]
        Pl = P[idx] * 100.0                                          # cm

        def sheet_at(pp):
            R0 = 2.6 * back(clamp01(pp / 0.38), 0.8); e_ = clamp01((pp - 0.32) / 0.38); HX = 3.0 * (1 - (1 - e_) ** 3)
            cz, sh = smooth(0.62, 1.0, pp), smooth(0.0, 0.25, pp)
            out = P.copy()
            q = Pl.copy()
            for i in range(len(q)):
                x, y = q[i, 0], q[i, 1]; L = math.hypot(x, y)
                if L < 1e-4:
                    continue
                dx, dy = x / L, y / L
                Fv = (1 - cz) * pill(dx, dy, R0, HX) + cz * 1e4
                Lp = min(L, Fv); q[i, 0] = dx * Lp; q[i, 1] = dy * Lp
            q[:, 2] -= (1 - sh) * 0.3
            out[idx] = q * 0.01
            return out
        keys = [0.0, 0.03, 0.07, 0.12, 0.18, 0.25, 0.32, 0.40, 0.48, 0.56, 0.64, 0.72, 0.80, 0.88, 0.95]
        cache = {}
        at = lambda pp: cache.setdefault(pp, sheet_at(pp))
        err = lambda a, b: float(np.max(np.linalg.norm(0.5 * (at(a) + at(b)) - at(0.5 * (a + b)), axis=1)))
        while len(keys) < 40:
            KK = keys + [1.0]; es = [err(KK[k], KK[k + 1]) for k in range(len(keys))]; w = int(np.argmax(es))
            if es[w] < 0.0006:
                break
            keys.insert(w + 1, round(0.5 * (KK[w] + KK[w + 1]), 5))
        ob.shape_key_add(name='Basis', from_mix=False)
        for k, pp in enumerate(keys):
            nm = f'lamina_{k:02d}'
            sk = ob.shape_key_add(name=nm, from_mix=False)
            sk.data.foreach_set('co', at(pp).astype(np.float32).ravel())
            drv = sk.driver_add('value').driver; drv.type = 'AVERAGE'
            var = drv.variables.new(); var.name = 'w'; var.type = 'SINGLE_PROP'
            var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig; var.targets[0].data_path = f'["{nm}"]'
            rig[nm] = 0.0; names_m.append(nm)
        me.shape_keys.use_relative = True
        KK = keys + [1.0]
        R[f'{tag}_lamina_error_mm'] = round(max(err(KK[k], KK[k + 1]) for k in range(len(keys))) * 1000, 2)

        def props(T):
            pp = clamp01((T - sheet[0]) / (sheet[1] - sheet[0]))
            ws = np.zeros(len(keys))
            if pp < 1:
                j = max(q for q in range(len(keys)) if KK[q] <= pp); a_ = (pp - KK[j]) / (KK[j + 1] - KK[j])
                ws[j] = 1 - a_
                if j + 1 < len(keys):
                    ws[j + 1] = a_
            return {nm: float(w) for nm, w in zip(names_m, ws)}
    bpy.context.scene.render.fps = Q.FPS
    order = [['root'], names]
    nA, nD = int(round(T_ARM * Q.FPS)), int(round(T_DES * Q.FPS))
    Q.key_action(rig, f'A_{tag}_Armado_SC', nA, lambda f: pose(ASM_END * f / nA), order, (lambda f: props(ASM_END * f / nA)) if props else None)
    Q.key_action(rig, f'A_{tag}_Desarmado_SC', nD, lambda f: pose(ASM_END * (1 - f / nD)), order, (lambda f: props(ASM_END * (1 - f / nD))) if props else None)
    for nm in names_m:
        rig[nm] = 0.0
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    for o in list(bpy.context.scene.objects):
        o.hide_set(o not in (ob, rig, st))
    Q.export_fbx(os.path.join(DST, f'SK_{tag}_SC.fbx'), [rig, ob], anim=True)
    Q.export_fbx(os.path.join(DST, f'SM_{tag}_SC.fbx'), [st], anim=False)
    for o in list(bpy.context.scene.objects):
        o.hide_set(False)
    tris = int(sum(len(p.vertices) - 2 for p in me.polygons))
    R[tag] = dict(tris=tris, bones=len(names) + 1, morphs=len(names_m), box_cm=[round(float(x) * 100, 2) for x in (P.max(0) - P.min(0))],
                  per_piece={p: int(sum(len(isl['F']) for isl in isls if isl['piece'] == p)) for p in PIECES if any(isl['piece'] == p for isl in isls)})
    info = dict(groups={g: dict(pivote_cm=[round(float(c) * 100, 3) for c in piv[g]], **({k: v for k, v in TB[g].items()} if g in TB else {})) for g in names},
                extra=EXTRA[mode], morphs=names_m, frames=dict(armado=nA, desarmado=nD, fps=Q.FPS), duracion_s=dict(armado=T_ARM, desarmado=T_DES))
    return ob, rig, st, info


try:
    T0 = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    infos = {}
    for mode, tag in (('hud', 'HUD3'), ('cont', 'Contenedor3')):
        ob, rig, st, info = make_asset(mode, tag)
        infos[tag] = info
        if mode == 'hud':
            for o in (ob, rig, st):
                o.location.x -= 0.0
        else:
            for o in (rig, st):
                o.location.y -= 0.15                                # side by side in the .blend
    json.dump(dict(fuente='web/hud-lab (gen_hud4.py) + preset ' + os.path.basename(PRESET), preset=LP, assets=infos, report=R),
              open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'HUD3_Quest.blend'))
    R['s'] = round(time.time() - T0, 1); R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('REPORT', json.dumps(R, ensure_ascii=False)[:3000])
