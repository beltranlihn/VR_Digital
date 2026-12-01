# NO USAR desde el crash de las 12:53 (regla 1: un script no arranca PIE ni espera adentro). Reemplazado por src/qa/corto/.
import json, math
# pie_laser.py (QA V7, V7-202) - el laser del mando con la MANO llevada por script (sin bAuto; bSimulated false y restaurado).
# Attracting, DebugStart 43 (mecanica). Los componentes de la mano derecha (Grip y Aim del pawn) se cuelgan de un TP y el TP se
# orienta hacia un objetivo (una esfera del secuenciador, BP_SoundOrb_SC visible) desde un punto de la mano (camara + 30 adelante,
# 20 a la derecha, 25 abajo). Pasa si BP_SeqRig*.BeamHitActor = el objetivo, sostenido >= 1 s. Negativo: el mismo punto apuntando
# 60 grados arriba (cielo) -> BeamHitActor vacio. Se lee ademas la clase del mando montado (BP_QuestCtrlV7_SC en la V7) y su malla.
# TK-16: el rig de la V7 es BP_SeqRigV7_SC (hija; el patron 'BP_SeqRig' lo encuentra). SIN VALIDAR en el editor (11-23 12:10): los nombres de los componentes del aim y de la esfera se confirman al empezar el turno.
NIVEL = 'v7'                     # 'v7' | 'obra'
MODO = 'objetivo'                # 'objetivo' | 'cielo'
DEBUG_START = 43
CFG = {'v7': ('/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0', 'BP_ObraV7_SC_C'),
       'obra': ('/Game/SoulCharger/Obra/L_SoulCharger_Obra.L_SoulCharger_Obra:PersistentLevel.BP_Obra_SC_C_0', 'BP_Obra_SC_C_0')}
I, DIRPAT = CFG[NIVEL]
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/qa_laser_'
LOG = []


def g(d, k, df):
    try:
        return d[k] if (d is not None and k in d) else df
    except BaseException:
        return df


def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return None


def gp(r, props):
    v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props})
    try:
        return json.loads(v) if isinstance(v, str) else (v or {})
    except BaseException:
        return {}


def sp(r, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': r}, 'values': json.dumps(vals)})


def rp(x):
    return x['refPath'] if isinstance(x, dict) else str(x)


def xf(r):
    tr = T(AC + 'get_actor_transform', {'actor': {'refPath': r}}) or {}
    if isinstance(tr, str):
        try:
            tr = json.loads(tr)
        except BaseException:
            tr = {}
    l = g(tr, 'location', None) or {}; o = g(tr, 'rotation', None) or {}
    return [float(g(l, 'x', 0)), float(g(l, 'y', 0)), float(g(l, 'z', 0))], [float(g(o, 'pitch', 0)), float(g(o, 'yaw', 0)), float(g(o, 'roll', 0))]


def setw(r, loc, rot):
    T(AC + 'set_actor_transform', {'actor': {'refPath': r}, 'xform': {'location': {'x': loc[0], 'y': loc[1], 'z': loc[2]},
      'rotation': {'pitch': rot[0], 'yaw': rot[1], 'roll': rot[2]}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})


def _run():
    out = {'nivel': NIVEL, 'modo': MODO, 'ev': [], 's': []}
    try:
        ORIG = gp(I, ['DebugStart', 'bSimulated', 'Speed']); out['orig'] = ORIG
        sp(I, {'DebugStart': DEBUG_START}); sp(I, {'bSimulated': False}); sp(I, {'Speed': 1.0})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        R = {}
        for i in range(400):
            for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
                r = rp(x)
                if 'UEDPIE' not in r:
                    continue
                n = r.split('.')[-1]
                for k, pat in (('dir', DIRPAT), ('rig', 'BP_SeqRig'), ('pawn', 'BP_VRPawn_SC_C'), ('pcm', 'PlayerCameraManager')):
                    if pat in r and k not in R:
                        R[k] = r
                if n.startswith('BP_QuestCtrl'):
                    R.setdefault('mandos', []).append(r)
            for x in T(SC + 'find_actors', {'name': '', 'tag': 'sc4_title', 'collision_channels': []}) or []:
                if 'UEDPIE' in rp(x):
                    R['tp'] = rp(x)
            if all(k in R for k in ('dir', 'rig', 'pawn', 'tp', 'pcm')):
                break
        out['refs'] = R
        for it in range(300000):
            d = gp(g(R, 'dir', ''), ['Phase', 'Stage', 'PT'])
            if g(d, 'Phase', -1) == 6 and g(d, 'Stage', -1) == 3 and g(d, 'PT', 0) >= 3.0:
                break
        orbs = [rp(x) for x in (T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or [])
                if 'UEDPIE' in rp(x) and rp(x).split('.')[-1].startswith('BP_SoundOrb')]
        vis = [o for o in orbs if g(gp(o, ['bHidden']), 'bHidden', True) is False]
        target = (vis or orbs or [None])[0]
        out['objetivo'] = target; out['n_esferas'] = [len(orbs), len(vis)]
        comps = [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': g(R, 'pawn', '')}}) or [])]
        mano = [c for c in comps if c.split('.')[-1] in ('MotionControllerRightGrip', 'MotionControllerRightAim')]
        out['mano_comps'] = [c.split('.')[-1] for c in mano]
        tproot = T(AC + 'get_root_component', {'actor': {'refPath': g(R, 'tp', '')}})
        tproot = rp(tproot) if tproot else None
        sp(tproot, {'Mobility': 'Movable'})
        cl, cr = xf(g(R, 'pcm', ''))
        y = math.radians(cr[1])
        f = [math.cos(y), math.sin(y), 0.0]; ri = [-math.sin(y), math.cos(y), 0.0]
        p0 = [cl[i] + 30 * f[i] + 20 * ri[i] for i in range(2)] + [cl[2] - 25]
        if MODO == 'objetivo' and target:
            tl, _ = xf(target)
            dv = [tl[i] - p0[i] for i in range(3)]
            rot = [math.degrees(math.atan2(dv[2], math.hypot(dv[0], dv[1]))), math.degrees(math.atan2(dv[1], dv[0])), 0.0]
        else:
            rot = [60.0, cr[1], 0.0]
        setw(g(R, 'tp', ''), p0, rot)
        for c in mano:
            T(AC + 'set_parent_component', {'component': {'refPath': c}, 'parent': {'refPath': tproot}})
        out['apunta'] = {'desde': [round(v, 1) for v in p0], 'rot': [round(v, 1) for v in rot]}
        t0 = None; ok_desde = None; sostenido = 0.0; lastT = -9
        for it in range(300000):
            t = float(g(gp(g(R, 'dir', ''), ['TourT']), 'TourT', 0) or 0)
            if t0 is None:
                t0 = t
            if t - lastT < 0.1:
                continue
            lastT = t
            hit = g(gp(g(R, 'rig', ''), ['BeamHitActor']), 'BeamHitActor', None)
            hit_s = rp(hit) if isinstance(hit, dict) else str(hit)
            es = bool(target) and target.split('.')[-1] in hit_s
            if es:
                ok_desde = ok_desde or t
                sostenido = t - ok_desde
            else:
                ok_desde = None
            if len(out['s']) < 100:
                out['s'].append([round(t - t0, 2), hit_s[-60:]])
            if t - t0 > 6.0 or sostenido >= 1.0:
                break
        hits = [x[1] for x in out['s']]
        vacios = sum(1 for h in hits if h in ('None', '', 'null', '{}'))
        # TK-16 (MEC, variante B): no hay BP_QuestCtrlV7_SC; BP_SeqRigV7_SC viste en su Tick al BP_QuestCtrl_SC que monta el padre.
        # Se lee la malla efectiva de Body y Trigger de cada mando vivo (tiene que ser SM_Mando2_*).
        mds = []
        for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
            m = rp(x)
            if 'UEDPIE' in m and m.split('.')[-1].startswith('BP_QuestCtrl'):
                cs = {}
                for c in T(AC + 'get_components', {'actor': {'refPath': m}}) or []:
                    cn = rp(c).split('.')[-1]
                    if cn in ('Body', 'Trigger'):
                        cs[cn] = str(g(gp(rp(c), ['StaticMesh']), 'StaticMesh', ''))[-45:]
                mds.append([m.split('.')[-1], cs])
        out['mandos'] = mds
        if MODO == 'objetivo':
            out['veredicto'] = 'PASA' if sostenido >= 1.0 else ('SIN OBJETIVO' if not target else 'FALLA')
        else:
            out['veredicto'] = 'PASA (negativo)' if vacios >= 0.9 * max(1, len(hits)) else 'FALLA (negativo)'
        out['sostenido_s'] = round(sostenido, 2)
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    O0 = g(out, 'orig', {}) or {}
    sp(I, {'DebugStart': g(O0, 'DebugStart', -1)}); sp(I, {'Speed': g(O0, 'Speed', 1.0)}); sp(I, {'bSimulated': g(O0, 'bSimulated', True)})
    out['restaurado'] = gp(I, ['DebugStart', 'bSimulated', 'Speed'])
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': OUT + NIVEL + '_' + MODO + '.json', 'content': json.dumps(out)})
    return {'veredicto': g(out, 'veredicto', None), 'sostenido': g(out, 'sostenido_s', None), 'objetivo': g(out, 'objetivo', None),
            'esferas': g(out, 'n_esferas', None), 'mano': g(out, 'mano_comps', None), 'mandos': g(out, 'mandos', None),
            'hits': out['s'][-5:], 'err': g(out, 'err', None), 'restaurado': out['restaurado'], 'log0': [l[:150] for l in LOG[:3]]}


def _plano(r):
    """Regla 4 del director (crash de las 15:57): el return lleva solo claves de texto y valores simples. Lo anidado va como texto
    JSON corto; el detalle completo esta en el .json que escribe el script."""
    if not isinstance(r, dict):
        r = {'resultado': r}
    o = {}
    for k, v in r.items():
        if v is None or isinstance(v, (str, bool, int, float)):
            o[str(k)] = v[:1500] if isinstance(v, str) else v
        else:
            try:
                o[str(k)] = json.dumps(v, ensure_ascii=True)[:1500]
            except BaseException:
                o[str(k)] = str(v)[:1500]
    return o


def run():
    return _plano(_run())
