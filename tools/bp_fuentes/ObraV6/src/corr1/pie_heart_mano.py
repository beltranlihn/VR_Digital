import json
# pie_heart_mano.py (cierre CORR1): PIE DebugStage 1, SIN bAuto, Speed 1, con el BioHub en el persistente. En la fase 5, a PT >= 6 s,
# lleva el grip derecho a la zona del pecho (10 cm al frente y 25 cm bajo la camara) y mide cuando abre la zona y cuando cierra
# la instruccion (fase 6), contra el tope (Instr_Tope[1] 20 s, HeartForceAt 14 s).
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
LG = 'EditorToolset.LogsToolset.'
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/'
I = '/Game/SoulCharger/ObraV6/L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
A = '/Game/SoulCharger/ObraV6/UEDPIE_0_L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
LOG = []
def g(d, k, df):
    try:
        return d[k] if (d is not None and k in d) else df
    except BaseException: return df
def T(n, p):
    try: return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return None
def gp(r, props):
    v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props})
    try: return json.loads(v) if isinstance(v, str) else (v or {})
    except BaseException: return {}
def run():
    out = {'ev': [], 's': []}
    try:
        T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': 1, 'bAuto': False, 'Speed': 1.0})})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        st = None; hm = None; pawn = None; bio = []
        for i in range(8000):
            acts = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []
            for x in acts:
                r = x['refPath']
                if 'UEDPIE' not in r: continue
                if 'BP_StageRecognizing_V6_SC' in r: st = r
                if 'BP_HeartManager' in r: hm = r
                if 'BP_VRPawn' in r: pawn = r
                if 'BP_BioHub' in r and r not in bio: bio.append(r)
            if st and hm and pawn: break
        out['refs'] = [st, hm, pawn, bio]
        grip = None
        for c in T(AT + 'get_components', {'actor': {'refPath': pawn}}) or []:
            if c['refPath'].endswith('MotionControllerRightGrip'): grip = c['refPath']
        out['grip'] = grip
        out['grip0'] = gp(grip, ['RelativeLocation'])
        lastT = -9; moved = None; zone = None; f5 = None; f6 = None; lastF = None
        for it in range(3000000):
            d = gp(A, ['Fase', 'T', 'PT', 'K'])
            if not d: break
            t = g(d, 'T', 0); F = g(d, 'Fase', 0)
            if F != lastF:
                out['ev'].append(['fase', F, g(d, 'K', None), round(t, 2)]); lastF = F
                if F == 5 and f5 is None: f5 = t
                if F == 6 and f6 is None: f6 = t
            if t - lastT < 0.1: continue
            lastT = t
            if F == 5 and moved is None and g(d, 'PT', 0) >= 6.0:
                T(OT + 'set_properties', {'instance': {'refPath': grip}, 'values': json.dumps({'RelativeLocation': '(X=10,Y=0,Z=-25)'})})
                moved = t; out['ev'].append(['mano al pecho', round(t, 2), gp(grip, ['RelativeLocation'])])
            h = gp(hm, ['bHeartZone', 'bAutoHand', 'bBioOk', 'BeatCount', 'bForceZone', 'bHandSeen'])
            s = gp(st, ['bInstrReady', 'ZoneT', 'GatePh'])
            if moved is not None and zone is None and g(h, 'bHeartZone', False):
                zone = t; out['ev'].append(['zona', round(t - moved, 2)])
            if len(out['s']) < 400 and moved is not None:
                out['s'].append([round(t, 2), F, h, s])
            if (f6 is not None and t - f6 > 3) or t > 90: break
        out['res'] = {'f5': f5, 'moved': moved, 'zona_tras_mano': (zone - moved) if (zone and moved) else None,
                      'cierre_tras_mano': (f6 - moved) if (f6 and moved) else None, 'cierre_tras_f5': (f6 - f5) if (f6 and f5) else None}
        le = T(LG + 'GetLogEntries', {'pattern': 'StageRecognizing', 'category': 'LogBlueprintUserMessages', 'maxEntries': 30})
        out['logl'] = [str(x)[-170:] for x in (le or [])][-12:] if isinstance(le, list) else str(le)[-1500:]
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': False, 'Speed': 1.0})})
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/pie_heart_mano.json', 'content': json.dumps(out)})
    return {'ev': out['ev'][:20], 'res': g(out, 'res', None), 'refs': g(out, 'refs', None), 'err': g(out, 'err', None), 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]]}
