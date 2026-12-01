# NO USAR desde el crash de las 12:53 (regla 1: un script no arranca PIE ni espera adentro). Reemplazado por src/qa/corto/.
import json, math
# pie_respira.py (QA V7, V7-201) - Entering con INPUT REAL: la mano del pawn llevada por script, sin bAuto, sin bFakeBreath y con
# bSimulated en false durante la corrida (se restaura). Instrumento portado de MEC (src/mec/pie_respira2.py, TK-20), que ya separo
# positivo de negativo en la V7: el TargetPoint se cuelga de la CAMARA (relativo: la panza) y la mano del TargetPoint en la fase 6;
# la posicion se corrige con GeomHoriz/GeomVDrop del rig hasta 10 / 45. En 'respira' la mano sigue la guia del pacer (triangular,
# 12 s) con AMP cm; en 'quieto' no se mueve (control negativo 1); en 'afuera' queda 40 cm al costado, fuera de la zona (negativo 2).
# Lo que QA agrega: la MISMA prueba sobre la Obra original (NIVEL 'obra': la instancia se toca en memoria y NO se guarda; el nivel
# se descarta al cambiar de nivel), el negativo 'afuera', y el veredicto por CycleScores (el discriminante que midio MEC).
NIVEL = 'v7'                     # 'v7' | 'obra'
MODO = 'respira'                 # 'respira' | 'quieto' | 'afuera'
AMP = 1.0
TMAX = 400.0
CFG = {'v7': ('/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0', 'BP_ObraV7_SC_C'),
       'obra': ('/Game/SoulCharger/Obra/L_SoulCharger_Obra.L_SoulCharger_Obra:PersistentLevel.BP_Obra_SC_C_0', 'BP_Obra_SC_C_0')}
I, DIRPAT = CFG[NIVEL]
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/qa_respira_'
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


def pie_refs():
    out = {}
    for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
        r = rp(x)
        if 'UEDPIE' not in r:
            continue
        for k, pat in (('dir', DIRPAT), ('rig', 'BP_BreathRig_SC_C'), ('stage', 'BP_BreathStage_SC_C'), ('pacer', 'BP_Pacer_SC_C'),
                       ('pawn', 'BP_VRPawn_SC_C')):
            if pat in r and k not in out:
                out[k] = r
    # el rig de la mano: un TargetPoint que nadie lee en Entering (sc4_title, de Surrounding; el mismo de la prueba de cabeza)
    for x in T(SC + 'find_actors', {'name': '', 'tag': 'sc4_title', 'collision_channels': []}) or []:
        if 'UEDPIE' in rp(x):
            out['tp'] = rp(x)
    return out


def rel(tp, x, y, z):
    T(AC + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': False})


def guia(t):
    p = t % 12.0
    return -1.0 + p / 3.0 if p < 6.0 else 1.0 - (p - 6.0) / 3.0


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
    out = {'nivel': NIVEL, 'modo': MODO, 'ev': [], 's': []}
    try:
        ORIG = gp(I, ['DebugStart', 'bSimulated', 'Speed']); out['orig'] = ORIG
        sp(I, {'DebugStart': 12}); sp(I, {'bSimulated': False}); sp(I, {'Speed': 1.0})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        R = {}
        for i in range(400):
            R = pie_refs()
            if all(k in R for k in ('dir', 'pawn', 'tp', 'rig', 'pacer', 'stage')):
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
        colgado = False; bx = 10.0; by = 0.0; bz = -45.0; tpac = None; lastT = -9
        for it in range(200000):
            d = gp(g(R, 'dir', ''), ['T', 'Phase'])
            if not d:
                break
            t = g(d, 'T', 0)
            if t - lastT < 0.1:
                continue
            lastT = t
            if not colgado and g(d, 'Phase', 0) >= 6:
                sp(g(R, 'rig', ''), {'bIgnoreTracking': True})
                T(AC + 'set_parent_component', {'component': {'refPath': tproot}, 'parent': {'refPath': cam}})
                rel(g(R, 'tp', ''), bx, by, bz)
                T(AC + 'set_parent_component', {'component': {'refPath': grip}, 'parent': {'refPath': tproot}})
                for k in range(3):
                    for w in range(6):
                        gp(g(R, 'dir', ''), ['T'])
                    geo = gp(g(R, 'rig', ''), ['GeomHoriz', 'GeomVDrop'])
                    gh, gv = g(geo, 'GeomHoriz', None), g(geo, 'GeomVDrop', None)
                    out['ev'].append(['geo', k, gh, gv])
                    if gh is None or gv is None:
                        break
                    bx += (10 - gh); bz += (gv - 45.0)
                    rel(g(R, 'tp', ''), bx, by, bz)
                if MODO == 'afuera':
                    by = 40.0
                    rel(g(R, 'tp', ''), bx, by, bz)
                colgado = True
                out['ev'].append(['mano colocada', round(t, 2), [round(bx, 1), round(by, 1), round(bz, 1)], gp(g(R, 'rig', ''), ['GeomHoriz', 'GeomVDrop', 'bZone'])])
            if colgado:
                pz = gp(g(R, 'pacer', ''), ['bRunning', 'T'])
                if g(pz, 'bRunning', False):
                    if tpac is None:
                        tpac = t; out['ev'].append(['pacer corre', round(t, 2)])
                    if MODO == 'respira':
                        rel(g(R, 'tp', ''), bx + AMP * guia(g(pz, 'T', 0)), by, bz)
                if len(out['s']) < 400:
                    rg = gp(g(R, 'rig', ''), ['bZone', 'BreathOn', 'GeomHoriz', 'GeomVDrop', 'BreathNorm'])
                    out['s'].append([round(t, 2), g(d, 'Phase', 0), rg])
                sc = gp(g(R, 'stage', ''), ['CycleScores', 'Phase'])
                if g(sc, 'Phase', 0) >= 13:
                    out['ev'].append(['etapa cerro', round(t, 2)]); break
                if MODO == 'respira' and len(g(sc, 'CycleScores', []) or []) >= 2:
                    out['ev'].append(['2 ciclos', round(t, 2)]); break
                if MODO != 'respira' and tpac is not None and t - tpac > 27.0:
                    out['ev'].append(['27 s de pacer', round(t, 2)]); break
            if t > TMAX:
                break
        v = g(gp(g(R, 'stage', ''), ['CycleScores']), 'CycleScores', []) or []
        zona = sum(1 for x in out['s'] if g(x[2], 'bZone', False))
        media = (sum(v) / len(v)) if v else 0.0
        if MODO == 'respira':
            ver = 'PASA' if (len(v) >= 2 and media >= 0.5 and zona > 0.8 * max(1, len(out['s']))) else 'FALLA'
        elif MODO == 'quieto':
            ver = 'PASA (negativo)' if (len(v) == 0 or max(v) < 0.3) else 'FALLA (negativo)'
        else:
            ver = 'PASA (negativo)' if (zona < 0.2 * max(1, len(out['s'])) and (len(v) == 0 or max(v) < 0.3)) else 'FALLA (negativo)'
        out['res'] = {'CycleScores': v, 'media': round(media, 3), 'muestras_en_zona': zona, 'muestras': len(out['s']), 'veredicto': ver}
        out['sensor'] = sensor_estado()
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    O0 = g(out, 'orig', {}) or {}
    sp(I, {'DebugStart': g(O0, 'DebugStart', -1)}); sp(I, {'Speed': g(O0, 'Speed', 1.0)}); sp(I, {'bSimulated': g(O0, 'bSimulated', True)})
    out['restaurado'] = gp(I, ['DebugStart', 'bSimulated', 'Speed'])
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': OUT + NIVEL + '_' + MODO + '.json', 'content': json.dumps(out)})
    return {'nivel': NIVEL, 'modo': MODO, 'ev': out['ev'][:10], 'res': g(out, 'res', None), 'sensor': g(out, 'sensor', None), 'err': g(out, 'err', None),
            'restaurado': out['restaurado'], 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]]}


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
