# export_panel.py — V7-008: deja el panel de instrucciones APROBADO listo para importar (Quest 3) en ParaImportar/PanelInstr/.
#   blender -b --factory-startup -P export_panel.py -- <dir ParaImportar/PanelInstr>
# 🔴 No abre ni guarda Panel_APROBADO.blend: toma la geometría y el armado de su fuente (PanelInstr/scripts/gen_panel.py:
# contorno, perfiles, pose_params, build_positions, bend) TAL CUAL, y solo baja el muestreo (contorno, anillos y puntos
# de cada tramo del perfil). La topología es fija, así que el armado viaja como morph targets (cuadros clave), como el
# contenedor v2: un hueso `root`, morphs `armado_00..NN` movidos por las dos tomas.
import bpy, sys, os, math, json, time, traceback
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(CS, 'QuestExport'))
import quest_export as Q

argv = sys.argv[sys.argv.index('--') + 1:]
DST = argv[0]
SRC = os.path.join(CS, 'PanelInstr', 'scripts', 'gen_panel.py')
NS_LOW, NRING_W_LOW, NRING_B_LOW = 128, 8, 8
BACK_PUSH = 0.004    # m: en el armado la espalda corre casi en el plano de la ventana; con la malla baja se asomaba por delante
D_ARM, D_DES = 1.6, 1.2              # el armado aprobado dura 1,6 s (como el contenedor); el desarmado, 1,2 s
# cuadros clave del armado (s): más densos al principio, donde cambia la forma
T_KEYS = [0.0, 0.03, 0.06, 0.10, 0.14, 0.19, 0.24, 0.30, 0.36, 0.42, 0.48, 0.55, 0.62, 0.70, 0.78, 0.87,
          0.96, 1.05, 1.15, 1.25, 1.36, 1.48]
# bajar el muestreo de los tramos del perfil (mismas curvas, menos puntos)
PATCH = [
    ("for q in np.linspace(0, 1, 5):                      # línea fina", "for q in np.linspace(0, 1, 3):                      # línea fina"),
    ("for q in np.linspace(0, 1, 11)[1:]:                 # derrame", "for q in np.linspace(0, 1, 6)[1:]:                 # derrame"),
    ("for q in np.linspace(0, 1, 5)[1:]:                  # labio", "for q in np.linspace(0, 1, 3)[1:]:                  # labio"),
    ("for q in np.linspace(0, 1, 6)[1:]:                  # frente", "for q in np.linspace(0, 1, 3)[1:]:                  # frente"),
    ("for a in np.linspace(90, -90, 17)[1:]:", "for a in np.linspace(90, -90, 9)[1:]:"),
]
ZONA = dict(marco=0, junta=1, losa=3)
R = {}


def load_geometry():
    src = open(SRC, encoding='utf-8').read()
    cut = src.index('# ------------------------------------------------------------------ materiales y escena')
    geo = src[:cut]
    for a, b in PATCH:
        if a not in geo:
            raise RuntimeError('parche no encontrado: ' + a[:40])
        geo = geo.replace(a, b)
    ns = {'__name__': 'panel_geo_low'}
    exec(compile(geo, SRC + ' (geometría, muestreo bajo)', 'exec'), ns)
    ns['NS'], ns['NRING_W'], ns['NRING_B'] = NS_LOW, NRING_W_LOW, NRING_B_LOW
    return ns


try:
    T0 = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    os.makedirs(DST, exist_ok=True)
    G = load_geometry()
    NS, NW, NB = NS_LOW, NRING_W_LOW, NRING_B_LOW
    fe, fz, ft = G['frame_profile'](1, 1)
    le, lz, lt = G['slab_profile'](fe[-1], 1, 1, 1)
    nF, nL = len(fe), len(le)
    ORIG = np.array([0.0, G['DIST'], G['EYE'] - G['BELOW']])

    # ---- topología: ventana (centro único + anillos) · marco (filas) · losa (filas + anillos de la espalda → centro único)
    rows_w, rows_f, rows_l = NW, nF, nL + NB
    def grid(row0_vidx, nrows, first_center=False, last_center=False):
        """Índices de vértice por (fila, muestra); las filas que son un punto (centro) comparten un solo vértice."""
        idx, nxt = [], row0_vidx
        for i in range(nrows):
            if (i == 0 and first_center) or (i == nrows - 1 and last_center):
                idx.append([nxt] * NS); nxt += 1
            else:
                idx.append(list(range(nxt, nxt + NS))); nxt += NS
        return idx, nxt

    iw, n1 = grid(0, rows_w, first_center=True)
    if_, n2 = grid(n1, rows_f)
    il, n3 = grid(n2, rows_l, last_center=True)
    faces, slot, zona = [], [], []

    def add_faces(idx, zone_of_row, sl):
        for i in range(len(idx) - 1):
            for j in range(NS):
                jn = (j + 1) % NS
                q = [idx[i][j], idx[i][jn], idx[i + 1][jn], idx[i + 1][j]]
                q2 = []
                for v in q:
                    if v not in q2:
                        q2.append(v)
                if len(q2) < 3:
                    continue
                faces.append(tuple(q2)); slot.append(sl); zona.append(zone_of_row(i))

    add_faces(iw, lambda i: ZONA['losa'], 1)
    add_faces(if_, lambda i: ZONA['junta'] if (ft[i] == 'J' and ft[i + 1] == 'J') else ZONA['marco'], 0)
    lt2 = list(lt) + ['L'] * NB
    add_faces(il, lambda i: ZONA['junta'] if (lt2[i] == 'J' and lt2[i + 1] == 'J') else ZONA['losa'], 0)
    NV = n3

    def positions(t):
        pp = G['pose_params'](t)
        pos, _, _, _ = G['build_positions'](pp)
        P = np.zeros((NV, 3))
        for key, idx in (('Ventana', iw), ('Marco', if_), ('Losa', il)):
            A = pos[key].reshape(len(idx), NS, 3)
            for i, row in enumerate(idx):
                if row[0] == row[-1]:                  # fila-punto: un vértice
                    P[row[0]] = A[i].mean(0)
                else:
                    P[row] = A[i]
        # espalda (anillos interiores, no el borde): 4 mm más atrás mientras la losa no tomó su hondura (sd < 1).
        # En la malla alta la separación de 0,5 mm alcanzaba; con anillos más largos la cuerda de la curva la cruzaba.
        push = BACK_PUSH * (1.0 - pp['sd'])
        if push > 0:
            for row in il[nL + 1:]:
                P[sorted(set(row)), 1] += push
        return P - ORIG[None, :]

    # la orientación de las caras: la ventana y el frente miran al ojo (−Y). Se arreglan con recalc sobre la malla armada
    rest = positions(99.0)
    me = bpy.data.meshes.new('SK_PanelInstr_SC')
    me.from_pydata(rest.tolist(), [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    # sentido: que la ventana mire a −Y (al ojo)
    lt_ = np.zeros(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('loop_total', lt_)
    win_f = [i for i, s in enumerate(slot) if s == 1]
    ny = np.mean([me.polygons[i].normal.y for i in win_f])
    if ny > 0:
        me.flip_normals()
    m_body = bpy.data.materials.new('M_PanelInstr_SC'); m_lam = bpy.data.materials.new('M_PanelInstrLamina_SC')
    me.materials.append(m_body); me.materials.append(m_lam)
    me.polygons.foreach_set('material_index', np.asarray(slot, dtype=np.int32))
    # UV: UV0 = en la ventana, el rectángulo de la ventana armada sin curvar (0..1) para la textura del texto;
    #           en el cuerpo, planar (x, z). UV1.x = PieceId (0). UV2.x = Zona.
    lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    lf = np.repeat(np.arange(len(me.polygons)), lt_)
    Cw, _ = G['contour'](G['AW'], G['BW'], G['BW'], 1.0)
    u = np.linspace(0, 1, NW)
    flat = np.zeros((NV, 2))
    for i, row in enumerate(iw):
        if row[0] == row[-1]:
            flat[row[0]] = 0.0
        else:
            flat[row] = Cw * u[i]
    uv0 = np.stack([0.5 + rest[lv, 0] / 1.40, 0.5 + rest[lv, 2] / 0.80], 1)
    wl = np.asarray(slot)[lf] == 1
    uv0[wl, 0] = 0.5 + flat[lv[wl], 0] / (2 * G['AW'])
    uv0[wl, 1] = 0.5 + flat[lv[wl], 1] / (2 * G['BW'])
    for name, data in (('UV0', uv0), ('PieceId', np.zeros((len(lv), 2))),
                       ('Zona', np.stack([np.asarray(zona, dtype=np.float32)[lf], np.zeros(len(lv))], 1))):
        L = me.uv_layers.new(name=name); L.data.foreach_set('uv', np.asarray(data, dtype=np.float32).ravel())
    ob = Q.link(bpy.data.objects.new('SK_PanelInstr_SC', me))
    R['tris'] = dict(total=Q.tri_count(me), lamina=int(sum(len(me.polygons[i].vertices) - 2 for i in win_f)))
    R['tris']['cuerpo'] = R['tris']['total'] - R['tris']['lamina']
    co = rest
    R['caja_cm'] = [round(float(x) * 100, 1) for x in (co.max(0) - co.min(0))]
    R['centro_caja_cm'] = [round(float(x) * 50, 1) for x in (co.max(0) + co.min(0))]
    R['ojo_cm'] = [round(float(x) * 100, 1) for x in (np.array([0.0, 0.0, G['EYE']]) - ORIG)]
    # estático (antes de agregar formas)
    st = Q.link(bpy.data.objects.new('SM_PanelInstr_SC', me.copy())); st.data.name = 'SM_PanelInstr_SC'
    # esqueleto + morphs manejados por propiedades del esqueleto (como el contenedor v2)
    rig = Q.build_rig('SK_PanelInstr_SC_Rig', [dict(name='root', matrix=Matrix.Identity(4), length=0.1)])
    Q.skin(ob, rig, {'root': np.ones(NV)})
    ob.shape_key_add(name='Basis', from_mix=False)
    names = []
    for k, tk in enumerate(T_KEYS):
        nm = f'armado_{k:02d}'
        sk = ob.shape_key_add(name=nm, from_mix=False)
        sk.data.foreach_set('co', positions(tk).astype(np.float32).ravel())
        sk.slider_min, sk.slider_max = 0.0, 1.0
        drv = sk.driver_add('value').driver; drv.type = 'AVERAGE'
        var = drv.variables.new(); var.name = 'w'; var.type = 'SINGLE_PROP'
        var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig; var.targets[0].data_path = f'["{nm}"]'
        rig[nm] = 0.0
        names.append(nm)
    me.shape_keys.use_relative = True
    # error de la mezcla lineal entre cuadros clave contra la forma exacta (a mitad de cada intervalo)
    errs = []
    TT = T_KEYS + [D_ARM]
    for k in range(len(T_KEYS)):
        tm = 0.5 * (TT[k] + TT[k + 1])
        a = positions(TT[k]); b = positions(TT[k + 1]) if k + 1 < len(T_KEYS) else rest
        ex = positions(tm)
        errs.append(float(np.max(np.linalg.norm(0.5 * (a + b) - ex, axis=1))))
    R['error_mezcla_mm'] = dict(max=round(max(errs) * 1000, 1), donde_s=TT[int(np.argmax(errs))],
                                desde_0_3s=round(max(errs[k] for k in range(len(errs)) if TT[k] >= 0.3) * 1000, 1))

    def props_at(t):
        ws = np.zeros(len(T_KEYS))
        if t < D_ARM:
            j = max(q for q in range(len(T_KEYS)) if TT[q] <= max(t, 0.0))
            a_ = (t - TT[j]) / (TT[j + 1] - TT[j])
            ws[j] = 1 - a_
            if j + 1 < len(T_KEYS):
                ws[j + 1] = a_
        return {nm: float(w) for nm, w in zip(names, ws)}

    bpy.context.scene.render.fps = Q.FPS
    order = [['root']]
    ident = lambda f: {'root': Matrix.Identity(4)}
    nA, nD = int(round(D_ARM * Q.FPS)), int(round(D_DES * Q.FPS))
    Q.key_action(rig, 'A_PanelInstr_Armado_SC', nA, ident, order, lambda f: props_at(f / Q.FPS))
    Q.key_action(rig, 'A_PanelInstr_Desarmado_SC', nD, ident, order, lambda f: props_at(D_ARM * (1 - f / nD)))
    for nm in names:
        rig[nm] = 0.0
    for o in list(bpy.context.scene.objects):
        o.hide_set(o not in (ob, rig, st))
    Q.export_fbx(os.path.join(DST, 'SK_PanelInstr_SC.fbx'), [rig, ob], anim=True)
    Q.export_fbx(os.path.join(DST, 'SM_PanelInstr_SC.fbx'), [st], anim=False)
    info = dict(
        fuente='PanelInstr/scripts/gen_panel.py (diseño aprobado 2026-11-22; Panel_APROBADO.blend sin tocar)',
        muestreo=dict(contorno=NS, anillos_ventana=NW, anillos_espalda=NB, perfil_marco=nF, perfil_losa=nL,
                      original=dict(contorno=512, anillos_ventana=36, anillos_espalda=14, perfil_marco=27, perfil_losa=22)),
        unidades='Blender: metros. Unreal: cm. Origen = centro de la ventana (en la superficie de la lámina).',
        ejes='Blender: el panel mira a -Y (al ojo); X a lo ancho, Z arriba. Unreal (espeja Y): mira a +Y.',
        ojo_cm=R['ojo_cm'], radio_curva_m=G['R_CURVE'], caja_cm=R['caja_cm'], centro_caja_cm=R['centro_caja_cm'],
        ventana_cm=[round(2 * G['AW'] * 100, 1), round(2 * G['BW'] * 100, 1)],
        materiales=dict(slot0='M_PanelInstr_SC (marco y losa, opaco)', slot1='M_PanelInstrLamina_SC (lámina, translúcida)'),
        canales_uv=dict(UV0='lámina: rectángulo de la ventana armada, sin curvar, 0..1 (para la textura del texto); cuerpo: planar',
                        UV1='U = PieceId (0)', UV2='U = Zona (0 marco, 1 junta, 3 losa)'),
        colores=dict(marco='#F2F0EC', junta='#4A4744', losa='#E4E0D9', lamina='#F7F6F3', lamina_opacidad=0.62),
        duraciones_s=dict(armado=D_ARM, desarmado=D_DES), fps=Q.FPS, morphs=names, morph_tiempos_s=T_KEYS,
        tris=R['tris'], error_mezcla_mm=R['error_mezcla_mm'],
        cambio_de_exportacion='la espalda (anillos interiores) va 4 mm más atrás mientras la losa no tomó su hondura; en reposo, igual al aprobado')
    with open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    keep = {ob, rig, st}
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in keep:
        o.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'PanelInstr_Quest.blend'))
    R['morphs'] = len(names); R['s'] = round(time.time() - T0, 1); R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('REPORT', json.dumps(R, ensure_ascii=False)[:3000])
