# export_portal.py — deja el portal V7 LISTO PARA IMPORTAR (Quest 3) en ParaImportar/Portal/.
#   blender -b --factory-startup -P export_portal.py -- <dir ParaImportar/Portal> [variante V7]
# Salida: SK_Portal_SC.fbx (6 piezas rígidas + membrana, 2 tomas) · SM_Portal_SC.fbx · SM_PortalMembrana_SC.fbx
#         piezas.json · Portal_Quest.blend. Sin texturas: el color sale de UV2.x (zona), como el contenedor v2.
import bpy, bmesh, sys, os, math, json, time, traceback
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'QuestExport')))
import portal_geo as G
import quest_export as Q

argv = sys.argv[sys.argv.index('--') + 1:]
DST = argv[0]
VAR = argv[1] if len(argv) > 1 else 'V7'
D_ARMADO, D_DESARMADO = 1.5, 1.2
SWIRL = math.radians(40)
# tiempos del armado por pieza (s). Espalda primero, después el frente (como el sensor: base, cuerpo, tapa)
TIMES = {'Espalda1': (0.05, 0.75), 'Espalda2': (0.12, 0.82), 'Espalda3': (0.19, 0.89),
         'Frente1': (0.30, 1.02), 'Frente2': (0.37, 1.09), 'Frente3': (0.44, 1.16)}
DEPTH0 = {'B': 0.30, 'F': 0.15}          # nace detrás del plano de la cara (dentro de la luz), m
MEMB = dict(semilla=(0.0, 0.20), semilla_rho=0.05, abre=(0.95, 1.45))
R = {}


def set_uv(me, name, per_loop_u):
    uv = me.uv_layers.new(name=name)
    d = np.zeros((len(me.loops), 2), dtype=np.float32)
    d[:, 0] = per_loop_u
    uv.data.foreach_set('uv', d.ravel())


def make_mesh(name, V, F, zone_per_face, smooth_per_face, pid, rho=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F); me.update()
    for i, f in enumerate(me.polygons):
        f.use_smooth = bool(smooth_per_face[i])
    me.attributes.new('zona_f', 'FLOAT', 'FACE').data.foreach_set('value', np.asarray(zone_per_face, dtype=np.float32))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(me); bm.free()
    zf = np.zeros(len(me.polygons), dtype=np.float32); me.attributes['zona_f'].data.foreach_get('value', zf)
    lt = np.zeros(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('loop_total', lt)
    loop_face = np.repeat(np.arange(len(me.polygons)), lt)
    lv = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    co = Q.get_co(me)
    # UV0: planar en el plano del aro (x, z), 1 unidad = 2,6 m. Para ruido o grano si MAT lo quiere; no hay texturas.
    uv0 = me.uv_layers.new(name='UV0')
    d0 = np.stack([0.5 + co[lv, 0] / 2.6, 0.5 + co[lv, 2] / 2.6], axis=1).astype(np.float32)
    uv0.data.foreach_set('uv', d0.ravel())
    set_uv(me, 'PieceId', np.full(len(me.loops), pid, dtype=np.float32))
    set_uv(me, 'Zona', zf[loop_face])
    set_uv(me, 'Rho', np.zeros(len(me.loops), dtype=np.float32) if rho is None else np.asarray(rho, dtype=np.float32)[lv])
    me.attributes.remove(me.attributes['zona_f'])
    ob = Q.link(bpy.data.objects.new(name, me))
    return ob


try:
    t_start = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    os.makedirs(DST, exist_ok=True)
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    P = G.VARIANTS[VAR]
    pieces = G.build_all(P, ncol_full=128)
    m_stone = bpy.data.materials.new('M_Portal_SC')
    m_memb = bpy.data.materials.new('M_PortalMembrana_SC')
    info_p = []
    obs = []
    for i, p in enumerate(pieces):
        pid = i + 1
        ob = make_mesh('LOW_' + p['name'], p['V'], p['F'], p['Z'], p['S'], pid)
        ob.data.materials.append(m_stone); ob.data.materials.append(m_memb)
        for f in ob.data.polygons:
            f.material_index = 0
        c = Vector(np.mean(Q.get_co(ob.data), axis=0))
        t0, t1 = TIMES[p['name']]
        info_p.append(dict(name=p['name'], layer=p['layer'], pid=pid, c=c, t0=t0, t1=t1,
                           bone='pieza_' + p['name'].lower(), tris=Q.tri_count(ob.data), a=(p['a0'], p['a1'])))
        obs.append(ob)
    V, F, RHO, UV = G.membrane(P)
    mb = make_mesh('LOW_Membrana', V, F, [0] * len(F), [True] * len(F), 0, rho=RHO)
    mb.data.materials.append(m_stone); mb.data.materials.append(m_memb)
    for f in mb.data.polygons:
        f.material_index = 1
    R['tris'] = {ip['name']: ip['tris'] for ip in info_p}; R['tris']['Membrana'] = Q.tri_count(mb.data)
    # estáticos
    bpy.context.view_layer.update()
    st = Q.join([Q.link(bpy.data.objects.new('cp_' + o.name, o.data.copy())) for o in obs], 'SM_Portal_SC')
    st.data.materials.clear(); st.data.materials.append(m_stone)
    sm = Q.link(bpy.data.objects.new('SM_PortalMembrana_SC', mb.data.copy())); sm.data.name = 'SM_PortalMembrana_SC'
    sm.data.materials.clear(); sm.data.materials.append(m_memb)
    # malla con esqueleto
    pid_v = np.concatenate([np.full(len(o.data.vertices), ip['pid'], dtype=np.float32) for o, ip in zip(obs, info_p)]
                           + [np.zeros(len(mb.data.vertices), dtype=np.float32)])
    sk = Q.join(obs + [mb], 'SK_Portal_SC')
    # Q.join conserva los slots del primero: los dos materiales ya están en ese orden en todos
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.1)]
    weights = {'root': (pid_v < 0.5).astype(float)}
    for ip in info_p:
        bones.append(dict(name=ip['bone'], matrix=Matrix.Translation(ip['c']), length=0.05, parent='root'))
        weights[ip['bone']] = (np.abs(pid_v - ip['pid']) < 0.5).astype(float)
    rig = Q.build_rig('SK_Portal_SC_Rig', bones)
    Q.skin(sk, rig, weights)
    back, prog = Q.back, Q.prog

    def rot_y(a):
        return Matrix.Rotation(a, 4, 'Y')

    def pose(t):
        out = {'root': Matrix.Identity(4)}
        for ip in info_p:
            pp = prog(t, ip['t0'], ip['t1'])
            if pp <= 0.0:
                out[ip['bone']] = Matrix.Translation((0, DEPTH0[ip['layer']], 0)) @ Matrix.Diagonal((1e-4, 1e-4, 1e-4, 1)); continue
            q = back(pp, 0.45)                  # recorrido radial: del centro a su lugar
            r = back(pp, 0.9)                   # giro alrededor del eje del portal
            s = max(1e-4, back(prog(pp, 0.0, 0.5), 1.0))   # la pieza toma su tamaño cerca del centro, después solo viaja
            sg = 1.0 if ip['layer'] == 'F' else -1.0
            a = sg * SWIRL * (1.0 - r)
            dy = DEPTH0[ip['layer']] * (1.0 - q)
            out[ip['bone']] = Matrix.Translation((0, dy, 0)) @ rot_y(a) @ Matrix.Translation(ip['c'] * q) @ Matrix.Diagonal((s, s, s, 1))
        return out

    sc.render.fps = Q.FPS
    order = [['root'], [ip['bone'] for ip in info_p]]
    nA, nD = int(round(D_ARMADO * Q.FPS)), int(round(D_DESARMADO * Q.FPS))
    Q.key_action(rig, 'A_Portal_Armado_SC', nA, lambda f: pose(f / Q.FPS), order)
    Q.key_action(rig, 'A_Portal_Desarmado_SC', nD, lambda f: pose(D_ARMADO * (1.0 - f / nD)), order)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    # FBX
    for o in list(sc.objects):
        o.hide_set(o not in (sk, rig, st, sm))
    Q.export_fbx(os.path.join(DST, 'SK_Portal_SC.fbx'), [rig, sk], anim=True)
    Q.export_fbx(os.path.join(DST, 'SM_Portal_SC.fbx'), [st], anim=False)
    Q.export_fbx(os.path.join(DST, 'SM_PortalMembrana_SC.fbx'), [sm], anim=False)
    co = Q.get_co(st.data); cm = Q.get_co(sm.data)
    R['caja_cm'] = [round(float(x) * 100, 1) for x in (co.max(0) - co.min(0))]
    R['caja_min_cm'] = [round(float(x) * 100, 1) for x in co.min(0)]
    R['caja_max_cm'] = [round(float(x) * 100, 1) for x in co.max(0)]
    R['membrana_cm'] = [round(float(x) * 100, 1) for x in (cm.max(0) - cm.min(0))]
    R['tris_total'] = Q.tri_count(sk.data)
    info = dict(
        unidades='Blender: metros. Unreal: cm (el FBX ya convierte). Origen = centro de la abertura.',
        ejes='Blender: aro en el plano XZ, la CARA mira a -Y. En Unreal (la Y se espeja): la cara mira a +Y; X horizontal, Z arriba.',
        variante=VAR, parametros={k: v for k, v in P.items() if not isinstance(v, list)},
        cortes_grados=dict(frente=P['cutsF'], espalda=P['cutsB']),
        materiales=dict(slot0='M_Portal_SC (piedra, opaco)', slot1='M_PortalMembrana_SC (membrana, unlit)'),
        canales_uv=dict(UV0='planar (x, z)/2,6 m + 0,5', UV1='U = PieceId (1-6 piedra, 0 membrana)',
                        UV2='U = Zona (0 cara, 1 junta, 2 espalda) constante por cara', UV3='U = rho (membrana: 0 centro, 1 borde; piedra 0)'),
        colores=dict(cara=G.COL['cara'], junta=G.COL['junta'], espalda=G.COL['espalda']),
        duraciones_s=dict(armado=D_ARMADO, desarmado=D_DESARMADO), fps=Q.FPS,
        membrana=MEMB, giro_grados=math.degrees(SWIRL), profundidad_inicial_m=DEPTH0,
        tris=R['tris'], tris_total=R['tris_total'], caja_cm=R['caja_cm'], membrana_cm=R['membrana_cm'],
        piezas=[dict(hueso=ip['bone'], piece_id=ip['pid'], estrato='frente' if ip['layer'] == 'F' else 'espalda',
                     arco_grados=list(ip['a']), pos_m=[round(x, 4) for x in ip['c']], tiempo_s=[ip['t0'], ip['t1']],
                     tris=ip['tris']) for ip in info_p])
    with open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    keep = {sk, rig, st, sm}
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in keep:
        o.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'Portal_Quest.blend'))
    R['total_s'] = round(time.time() - t_start, 1)
    R['ok'] = True
except BaseException as ex:
    R['error'] = repr(ex); R['tb'] = traceback.format_exc()
print('REPORT', json.dumps(R, ensure_ascii=False)[:3000])
