# NO USAR desde el crash de las 12:53 (regla 1: un script no arranca PIE ni espera adentro). Reemplazado por src/qa/corto/.
import json
# pie_corazon.py (QA V7, V7-201) - Recognizing con INPUT REAL (mano llevada por script; sin bAuto; bSimulated false durante la
# corrida y restaurado). Mismo instrumento que pie_respira.py (TP colgado de la CAMARA, mano del TP), con la mano al pecho
# (objetivo GeomHoriz 10 / GeomVDrop 25, la zona de la V6) o lejos (60 cm al frente, control negativo).
# Por que existe: en TK-20 (MEC) el HeartManager de V7_Recognizing quedo con la geometria en 0 y bHandSeen false, y la zona la abrio
# el respaldo a los 36 s. Aca se corre IGUAL en la Obra original (NIVEL 'obra', sin guardar): si la Obra tambien da geometria 0,
# es el instrumento; si la Obra ve la mano y la V7 no, es la V7. Se leen ademas las refs del manager (CamRef, HandR, HandL).
NIVEL = 'v7'                     # 'v7' | 'obra'
MANO = 'pecho'                   # 'pecho' | 'lejos'
DEBUG_START = 22                 # Recognizing, instrucciones (la tabla de DebugStart del tracker BP_Obra_SC)
TOPE_S = 60.0                    # segundos despues de la fase 6 de la etapa 1
CFG = {'v7': ('/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0', 'BP_ObraV7_SC_C'),
       'obra': ('/Game/SoulCharger/Obra/L_SoulCharger_Obra.L_SoulCharger_Obra:PersistentLevel.BP_Obra_SC_C_0', 'BP_Obra_SC_C_0')}
I, DIRPAT = CFG[NIVEL]
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
LG = 'EditorToolset.LogsToolset.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/qa_corazon_'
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


def rel(tp, x, y, z):
    T(AC + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': False})


def n_log(pat):
    le = T(LG + 'GetLogEntries', {'pattern': pat, 'category': 'LogBlueprintUserMessages', 'maxEntries': 1000})
    return len(le) if isinstance(le, list) else 0


HM = ['bReady', 'bHandSeen', 'bHeartZone', 'GeomHoriz', 'GeomVDrop', 'BeatCount', 'CamRef', 'HandR', 'HandL', 'bIgnoreTracking']


def sensor_estado():
    """Color efectivo del MID de Body y AppearGlow de Waves del UserTool (V7: BP_UserToolV7_SC; Obra: BP_UserTool_SC)."""
    res = {}
    for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
        r = rp(x)
        if 'UEDPIE' not in r or not r.split('.')[-1].startswith('BP_UserTool'):
            continue
        for c in T(AC + 'get_components', {'actor': {'refPath': r}}) or []:
            cn = rp(c).split('.')[-1]
            if cn not in ('Body', 'Waves'):
                continue
            mats = g(gp(rp(c), ['OverrideMaterials', 'StaticMesh']), 'OverrideMaterials', []) or []
            for m in mats[:1]:
                mid = rp(m) if m else None
                if not mid:
                    continue
                pv = gp(mid, ['VectorParameterValues', 'ScalarParameterValues', 'Parent'])
                vec = {}
                for p in g(pv, 'VectorParameterValues', []) or []:
                    info = g(p, 'parameterInfo', {}) or {}
                    vec[g(info, 'name', '?')] = g(p, 'parameterValue', None)
                for p in g(pv, 'ScalarParameterValues', []) or []:
                    info = g(p, 'parameterInfo', {}) or {}
                    if g(info, 'name', '') in ('AppearGlow', 'Flash'):
                        vec[g(info, 'name', '?')] = g(p, 'parameterValue', None)
                res[r.split('.')[-1] + '.' + cn] = {'mid': mid.split('.')[-1], 'padre': str(g(pv, 'Parent', ''))[-60:], 'params': vec}
            res[r.split('.')[-1] + '.' + cn + '.malla'] = str(g(gp(rp(c), ['StaticMesh']), 'StaticMesh', ''))[-60:]
    return res


def _run():
    out = {'nivel': NIVEL, 'mano': MANO, 'ev': [], 's': []}
    try:
        resp0 = n_log('latido de respaldo')
        ORIG = gp(I, ['DebugStart', 'bSimulated', 'Speed']); out['orig'] = ORIG
        sp(I, {'DebugStart': DEBUG_START}); sp(I, {'bSimulated': False}); sp(I, {'Speed': 1.0})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        R = {}
        for i in range(400):
            for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
                r = rp(x)
                if 'UEDPIE' not in r:
                    continue
                for k, pat in (('dir', DIRPAT), ('hm', 'BP_HeartManager_SC_C'), ('pawn', 'BP_VRPawn_SC_C')):
                    if pat in r and k not in R:
                        R[k] = r
            for x in T(SC + 'find_actors', {'name': '', 'tag': 'sc4_title', 'collision_channels': []}) or []:
                if 'UEDPIE' in rp(x):
                    R['tp'] = rp(x)
            if all(k in R for k in ('dir', 'hm', 'pawn', 'tp')):
                break
        out['refs'] = R
        grip = None; cam = None
        for c in T(AC + 'get_components', {'actor': {'refPath': g(R, 'pawn', '')}}) or []:
            n = rp(c).split('.')[-1]
            if n == 'MotionControllerRightGrip':
                grip = rp(c)
            if cam is None and 'Camera' in n:
                cam = rp(c)
        tproot = T(AC + 'get_root_component', {'actor': {'refPath': g(R, 'tp', '')}})
        tproot = rp(tproot) if tproot else None
        sp(tproot, {'Mobility': 'Movable'})
        colgado = False; bx = 10.0; bz = -25.0; t6 = None; t_mano = None; t_zona = None; t7 = None; lastT = -9
        for it in range(200000):
            d = gp(g(R, 'dir', ''), ['T', 'Phase', 'Stage', 'TourT'])
            if not d:
                break
            t = float(g(d, 'TourT', 0)); F = g(d, 'Phase', 0); K = g(d, 'Stage', -1)
            if t - lastT < 0.1:
                continue
            lastT = t
            if K == 1 and F == 6 and t6 is None:
                t6 = t; out['ev'].append(['fase 6', round(t, 2), gp(g(R, 'hm', ''), HM)])
            if K == 1 and F >= 7 and t7 is None:
                t7 = t; out['ev'].append(['fase 7 (salida)', round(t, 2)])
            if not colgado and K == 1 and F >= 5:
                sp(g(R, 'hm', ''), {'bIgnoreTracking': True})
                T(AC + 'set_parent_component', {'component': {'refPath': tproot}, 'parent': {'refPath': cam}})
                rel(g(R, 'tp', ''), bx, 0, bz)
                T(AC + 'set_parent_component', {'component': {'refPath': grip}, 'parent': {'refPath': tproot}})
                for k in range(3):
                    for w in range(6):
                        gp(g(R, 'dir', ''), ['T'])
                    geo = gp(g(R, 'hm', ''), ['GeomHoriz', 'GeomVDrop'])
                    gh, gv = g(geo, 'GeomHoriz', None), g(geo, 'GeomVDrop', None)
                    out['ev'].append(['geo', k, gh, gv])
                    if not gh and not gv:
                        break      # geometria en 0: el manager no ve la mano (lo que vio MEC); se registra y se sigue
                    bx += (10 - gh); bz += (gv - 25.0)
                    rel(g(R, 'tp', ''), bx, 0, bz)
                if MANO == 'lejos':
                    bx += 60.0
                    rel(g(R, 'tp', ''), bx, 0, bz)
                colgado = True; t_mano = t
                out['ev'].append(['mano colocada', round(t, 2), [round(bx, 1), round(bz, 1)], gp(g(R, 'hm', ''), HM)])
            if colgado:
                h = gp(g(R, 'hm', ''), ['bReady', 'bHandSeen', 'bHeartZone', 'GeomHoriz', 'GeomVDrop', 'BeatCount'])
                if t_zona is None and g(h, 'bHeartZone', False):
                    t_zona = t; out['ev'].append(['zona', round(t, 2), h])
                if len(out['s']) < 500:
                    out['s'].append([round(t, 2), F, K, h])
            if t7 is not None or (t6 is not None and t - t6 > TOPE_S):
                break
        resp = n_log('latido de respaldo') - resp0
        out['res'] = {'mano_en': t_mano, 'fase6': t6, 'zona': t_zona, 'fase7': t7, 'respaldo_lineas': resp,
                      'zona_tras_fase6': round(t_zona - t6, 2) if (t_zona and t6) else None,
                      'vio_la_mano': any(g(x[3], 'bHandSeen', False) for x in out['s']),
                      'geom_max': max([abs(g(x[3], 'GeomHoriz', 0) or 0) + abs(g(x[3], 'GeomVDrop', 0) or 0) for x in out['s']] or [0])}
        r_ = out['res']
        if MANO == 'pecho':
            r_['veredicto'] = 'PASA' if (r_['vio_la_mano'] and t_zona is not None and resp == 0) else 'FALLA'
        else:
            r_['veredicto'] = 'PASA (negativo)' if (t_zona is None or resp > 0) else 'FALLA (negativo)'
        out['sensor'] = sensor_estado()
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    O0 = g(out, 'orig', {}) or {}
    sp(I, {'DebugStart': g(O0, 'DebugStart', -1)}); sp(I, {'Speed': g(O0, 'Speed', 1.0)}); sp(I, {'bSimulated': g(O0, 'bSimulated', True)})
    out['restaurado'] = gp(I, ['DebugStart', 'bSimulated', 'Speed'])
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': OUT + NIVEL + '_' + MANO + '.json', 'content': json.dumps(out)})
    return {'nivel': NIVEL, 'mano': MANO, 'ev': out['ev'][:10], 'res': g(out, 'res', None), 'sensor': g(out, 'sensor', None), 'err': g(out, 'err', None),
            'restaurado': out['restaurado'], 'log0': [l[:150] for l in LOG[:3]]}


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
