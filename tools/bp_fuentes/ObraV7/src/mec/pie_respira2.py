import json, math
# TK-20 · respiracion con INPUT REAL, v2 (MEC, 2026-11-23). Corrige el instrumento de pie_tk20.py: la mano se colgaba en
# coordenadas de MUNDO en la fase 5 y el director movia al pawn a la celda -> la mano quedaba a 2 m (GeomHoriz 194).
# Ahora el TargetPoint se cuelga de la CAMARA del pawn (offsets relativos: 10 cm al frente, 45 abajo = la panza) y la mano
# del TargetPoint, en la fase 6 (rig activo). Es solo el instrumento de prueba. MODO 'respira' o 'quieto' (control negativo).
MODO = 'respira'
AMP = 1.0
TMAX = 400.0
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/pie_tk20_'
I = '/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
DIRPAT = 'BP_ObraV7_SC_C'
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
        if 'UEDPIE' not in r: continue
        for k, pat in (('dir', DIRPAT), ('rig', 'BP_BreathRig_SC_C'), ('stage', 'BP_BreathStage_SC_C'), ('pacer', 'BP_Pacer_SC_C'), ('tool', 'BP_UserTool'), ('pawn', 'BP_VRPawn_SC_C'), ('tp', 'TargetPoint_3')):
            if pat in r and k not in out: out[k] = r
    return out
def rel(tp, x, y, z):
    T(AC + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': False})
def guia(t):
    p = t % 12.0
    return -1.0 + p / 3.0 if p < 6.0 else 1.0 - (p - 6.0) / 3.0
def run():
    out = {'modo': MODO, 'ev': [], 's': []}
    try:
        ORIG = gp(I, ['DebugStart', 'bSimulated', 'Speed']); out['orig'] = ORIG
        sp(I, {'DebugStart': 12}); sp(I, {'bSimulated': False}); sp(I, {'Speed': 1.0})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        R = {}
        for i in range(400):
            R = pie_refs()
            if 'dir' in R and 'pawn' in R and 'tp' in R and 'rig' in R and 'pacer' in R and 'stage' in R: break
        out['refs'] = R
        grip = None; cam = None
        for c in T(AC + 'get_components', {'actor': {'refPath': g(R, 'pawn', '')}}) or []:
            n = rp(c).split('.')[-1]
            if n == 'MotionControllerRightGrip': grip = rp(c)
            if cam is None and 'Camera' in n: cam = rp(c)
        tproot = T(AC + 'get_root_component', {'actor': {'refPath': g(R, 'tp', '')}})
        tproot = rp(tproot) if tproot else None
        out['cam'] = cam
        colgado = False; bx = 10.0; bz = -45.0; tpac = None; lastT = -9
        for it in range(200000):
            d = gp(g(R, 'dir', ''), ['T', 'Phase'])
            if not d: break
            t = g(d, 'T', 0)
            if t - lastT < 0.1: continue
            lastT = t
            if not colgado and g(d, 'Phase', 0) >= 6:
                sp(g(R, 'rig', ''), {'bIgnoreTracking': True})
                T(AC + 'set_parent_component', {'component': {'refPath': tproot}, 'parent': {'refPath': cam}})
                rel(g(R, 'tp', ''), bx, 0, bz)
                T(AC + 'set_parent_component', {'component': {'refPath': grip}, 'parent': {'refPath': tproot}})
                for k in range(3):
                    for w in range(6): gp(g(R, 'dir', ''), ['T'])
                    geo = gp(g(R, 'rig', ''), ['GeomHoriz', 'GeomVDrop'])
                    gh, gv = g(geo, 'GeomHoriz', None), g(geo, 'GeomVDrop', None)
                    out['ev'].append(['geo', k, gh, gv])
                    if gh is None or gv is None: break
                    bx += (10 - gh); bz += (gv - 45.0)
                    rel(g(R, 'tp', ''), bx, 0, bz)
                colgado = True
                out['ev'].append(['mano colocada', round(t, 2), [round(bx, 1), round(bz, 1)], gp(g(R, 'rig', ''), ['GeomHoriz', 'GeomVDrop', 'bZone'])])
            if colgado:
                pz = gp(g(R, 'pacer', ''), ['bRunning', 'T'])
                if g(pz, 'bRunning', False):
                    if tpac is None: tpac = t; out['ev'].append(['pacer corre', round(t, 2)])
                    if MODO == 'respira':
                        s = AMP * guia(g(pz, 'T', 0))
                        rel(g(R, 'tp', ''), bx + s, 0, bz)
                if len(out['s']) < 400:
                    rg = gp(g(R, 'rig', ''), ['bZone', 'BreathOn', 'GeomHoriz', 'GeomVDrop', 'BreathNorm'])
                    out['s'].append([round(t, 2), g(d, 'Phase', 0), rg])
                sc = gp(g(R, 'stage', ''), ['CycleScores', 'Phase'])
                if g(sc, 'Phase', 0) >= 13: out['ev'].append(['etapa cerro', round(t, 2)]); break
                if MODO == 'respira' and len(g(sc, 'CycleScores', []) or []) >= 2: out['ev'].append(['2 ciclos', round(t, 2)]); break
                if MODO == 'quieto' and tpac is not None and t - tpac > 27.0: out['ev'].append(['27 s de pacer', round(t, 2)]); break
            if t > TMAX: break
        sc = gp(g(R, 'stage', ''), ['CycleScores'])
        v = g(sc, 'CycleScores', []) or []
        on_max = max([g(x[2], 'BreathOn', 0) or 0 for x in out['s']] or [0])
        zona = sum(1 for x in out['s'] if g(x[2], 'bZone', False))
        if MODO == 'respira':
            pasa = len(v) >= 2 and sum(v) / len(v) >= 0.5 and on_max > 0.5
        else:
            pasa = on_max <= 0.5 and (len(v) == 0 or max(v) < 0.3)
        out['res'] = {'CycleScores': v, 'n': len(v), 'media': (sum(v) / len(v)) if v else None, 'BreathOn_max': on_max, 'muestras_en_zona': zona, 'muestras': len(out['s']), 'pasa': pasa}
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    O0 = g(out, 'orig', {}) or {}
    sp(I, {'DebugStart': g(O0, 'DebugStart', -1)}); sp(I, {'Speed': g(O0, 'Speed', 1.0)}); sp(I, {'bSimulated': g(O0, 'bSimulated', True)})
    out['restaurado'] = gp(I, ['DebugStart', 'bSimulated', 'Speed'])
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': OUT + MODO + '2.json', 'content': json.dumps(out)})
    return {'modo': MODO, 'ev': out['ev'][:12], 'res': g(out, 'res', None), 'cam': g(out, 'cam', None), 'err': g(out, 'err', None), 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]], 'restaurado': g(out, 'restaurado', None)}
