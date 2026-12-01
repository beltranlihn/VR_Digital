import json, math
# pie_heart_mano2.py (cierre CORR1): Heart con la mano por script SIN tocar propiedades del pawn.
# Trampa medida: set_properties sobre un componente del pawn en PIE re-corre su construction script -> camara y mandos nuevos,
# y los que guardan el manager (CamRef/HandR) y el fluido quedan TRASH. Aca: el grip derecho se cuelga (set_parent_component) de
# un TargetPoint del persistente y se mueve el TargetPoint (set_actor_transform) al pecho: camara + 10 cm al frente, 25 abajo.
# El manager con bIgnoreTracking (sin visor no hay tracking), como en su prueba de escritorio.
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
LG = 'EditorToolset.LogsToolset.'
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/'
I = '/Game/SoulCharger/ObraV6/L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
PL = '/Game/SoulCharger/ObraV6/UEDPIE_0_L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.'
A = PL + 'BP_ObraV6_SC_C_0'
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
def V(d):
    return (g(d, 'x', 0), g(d, 'y', 0), g(d, 'z', 0)) if isinstance(d, dict) else (0, 0, 0)
def xf(r):
    tr = T(AT + 'get_actor_transform', {'actor': {'refPath': r}}) or {}
    if isinstance(tr, str):
        try: tr = json.loads(tr)
        except BaseException: tr = {}
    return V(g(tr, 'location', None) or {}), g(g(tr, 'rotation', None) or {}, 'yaw', 0)
def trash(hm):
    s = json.dumps(gp(hm, ['CamRef', 'HandR', 'HandL']))
    return ('TRASH' in s), s[-300:]
def run():
    out = {'ev': [], 's': []}
    try:
        T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': 1, 'bAuto': False, 'Speed': 1.0})})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        st = None; hm = None; pawn = None; tp = None
        for i in range(8000):
            acts = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []
            for x in acts:
                r = x['refPath']
                if 'UEDPIE' not in r: continue
                if 'BP_StageRecognizing_V6_SC' in r: st = r
                if 'BP_HeartManager' in r: hm = r
                if 'BP_VRPawn' in r: pawn = r
                if r.startswith(PL + 'TargetPoint') and (tp is None or r.endswith('TargetPoint_7')): tp = r
            if st and hm and pawn and tp: break
        grip = None
        for c in T(AT + 'get_components', {'actor': {'refPath': pawn}}) or []:
            if c['refPath'].endswith('MotionControllerRightGrip'): grip = c['refPath']
        tproot = T(AT + 'get_root_component', {'actor': {'refPath': tp}})
        tproot = g(tproot, 'refPath', None) if isinstance(tproot, dict) else tproot
        out['refs'] = [st, hm, pawn, tp, grip, tproot]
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
                T(OT + 'set_properties', {'instance': {'refPath': hm}, 'values': json.dumps({'bIgnoreTracking': True})})
                b, s = trash(hm); out['ev'].append(['tras bIgnoreTracking', b, s])
                if b: break
                cam = g(g(gp(hm, ['CamRef']), 'CamRef', {}), 'refPath', None)
                def par(c, p): T(AT + 'set_parent_component', {'component': {'refPath': c}, 'parent': ({'refPath': p} if p else None)})
                def rel(x, y, z): T(AT + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': False})
                def geo():
                    for k in range(4): gp(A, ['Fase'])
                    h = gp(hm, ['GeomHoriz', 'GeomVDrop']); return [round(g(h, 'GeomHoriz', -1), 1), round(g(h, 'GeomVDrop', -1), 1)]
                def wpos(x, y, z): T(AT + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
                par(grip, tproot)
                wpos(0, 0, -25); h0 = geo(); wpos(100, 0, -25); h1 = geo(); wpos(0, 100, -25); h2 = geo()
                cx = (h0[0] ** 2 - h1[0] ** 2 + 10000) / 200.0; cy = (h0[0] ** 2 - h2[0] ** 2 + 10000) / 200.0; cz = -25 + h0[1]
                wpos(cx + 10, cy, cz - 25); gF = geo()
                out['ev'].append(['trilateracion', h0, h1, h2, [round(cx, 1), round(cy, 1), round(cz, 1)], 'geo final', gF])
                b, s = trash(hm); out['ev'].append(['tras mover', b])
                if b: break
                chest = [round(cx, 1), round(cy, 1), round(cz, 1)]
                moved = t; out['ev'].append(['mano al pecho', round(t, 2), chest, xf(tp)[0]])
            h = gp(hm, ['bHeartZone', 'bBioOk', 'BeatCount', 'bForceZone', 'bHandSeen', 'GeomHoriz', 'GeomVDrop'])
            s = gp(st, ['bInstrReady', 'ZoneT', 'GatePh'])
            if moved is not None and zone is None and g(h, 'bHeartZone', False):
                zone = t; out['ev'].append(['zona', round(t - moved, 2), h])
            if len(out['s']) < 300 and moved is not None:
                out['s'].append([round(t, 2), F, h, s])
            if (f6 is not None and t - f6 > 2) or t > 60: break
        out['res'] = {'f5': f5, 'moved': moved, 'zona_tras_mano': (zone - moved) if (zone and moved) else None,
                      'cierre_tras_mano': (f6 - moved) if (f6 and moved) else None, 'cierre_tras_f5': (f6 - f5) if (f6 and f5) else None}
        le = T(LG + 'GetLogEntries', {'pattern': 'mano en el pecho', 'category': 'LogBlueprintUserMessages', 'maxEntries': 3})
        out['logl'] = [str(x)[-170:] for x in (le or [])][-3:] if isinstance(le, list) else str(le)[-500:]
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': False, 'Speed': 1.0})})
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/pie_heart_mano2.json', 'content': json.dumps(out)})
    return {'ev': out['ev'][:20], 'res': g(out, 'res', None), 'refs': g(out, 'refs', None), 'err': g(out, 'err', None), 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]], 'logl': g(out, 'logl', None)}
