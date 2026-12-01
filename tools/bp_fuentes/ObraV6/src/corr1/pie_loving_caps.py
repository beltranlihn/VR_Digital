import json, math
# pie_loving_caps.py (cierre CORR1): PIE DebugStage 2 + bAuto. Pone la camara a la altura de la ameba central mirandola y saca
# el par foco si (con una amebita entregando a ~60 cm) / foco no. Sin visor la camara queda en la altura del pawn: por eso se sube.
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/'
I = '/Game/SoulCharger/ObraV6/L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
A = '/Game/SoulCharger/ObraV6/UEDPIE_0_L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
NM = '__NM__'
GAP = __GAP__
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
def closelog():
    w = T(SL + 'Windows', {'action': 'list'})
    try:
        for x in json.loads(w):
            if x['title'] == 'Message Log': T(SL + 'Windows', {'action': 'close', 'index': x['index']})
    except BaseException: pass
def cap(nm):
    closelog()
    img = T(EA + 'CaptureEditorImage', {})
    if img: T(AS + 'write_file', {'file_path': R0 + 'caps/raw/' + nm + '.txt', 'content': img['data']})
def V(d):
    return (g(d, 'x', 0), g(d, 'y', 0), g(d, 'z', 0)) if isinstance(d, dict) else (0, 0, 0)
def xf(r):
    tr = T(AT + 'get_actor_transform', {'actor': {'refPath': r}}) or {}
    if isinstance(tr, str):
        try: tr = json.loads(tr)
        except BaseException: tr = {}
    return V(g(tr, 'location', None) or {}), g(g(tr, 'rotation', None) or {}, 'yaw', 0)
def run():
    out = {'ev': []}
    cam = None; c0 = None
    try:
        T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': 2, 'bAuto': True, 'Speed': 1.0})})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        lf = None; pawn = None
        for i in range(6000):
            if i % 50 == 0: closelog()
            acts = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []
            for x in acts:
                r = x['refPath']
                if 'BP_LovingFocus_V6_SC' in r and 'UEDPIE' in r: lf = r
                if 'BP_VRPawn' in r and 'UEDPIE' in r: pawn = r
            if lf and pawn: break
        cs = T(AT + 'get_components', {'actor': {'refPath': pawn}}) or []
        for c in cs:
            n = c['refPath'].split('.')[-1]
            if 'Camera' in n and 'Manager' not in n and 'Proxy' not in n: cam = c['refPath']
        main = g(g(gp(lf, ['Main']), 'Main', {}), 'refPath', None)
        if GAP > 0: T(OT + 'set_properties', {'instance': {'refPath': lf}, 'values': json.dumps({'MergeGap': GAP})})
        out['gap'] = gp(lf, ['MergeGap'])
        out['s'] = []; mind = {}; bnd = {}
        c0 = gp(cam, ['RelativeLocation', 'RelativeRotation'])
        out['cam0'] = c0
        lastT = -9; done = set()
        for it in range(2000000):
            d = gp(A, ['Fase', 'T'])
            if not d: break
            t = g(d, 'T', 0)
            if t - lastT < 0.25: continue
            lastT = t
            v = gp(lf, ['bBegun', 'Focus', 'MLaunched', 'Merged', 'Charge', 'MState', 'MPos', 'Phase'])
            f = g(v, 'Focus', 0)
            ml, _ = xf(main)
            ds = []
            for k, p in enumerate(g(v, 'MPos', None) or []):
                q = V(p); dd = math.sqrt(sum((q[j] - ml[j]) ** 2 for j in range(3))); ds.append(round(dd, 1))
                if (g(v, 'MState', None) or [0] * 99)[k] == 1: mind[k] = min(g(mind, k, 1e9), dd)
            if int(t) % 2 == 0 and t - int(t) < 0.3:
                out['s'].append([round(t, 1), g(d, 'Fase', None), g(v, 'Phase', None), round(f, 2), g(v, 'Merged', None), round(g(v, 'Charge', 0), 3), g(v, 'MState', None), ds])
            for lab, cond in (('b0', t > 20 and 'b0' not in bnd), ('b1', g(d, 'Fase', 0) >= 8 and 'b1' not in bnd)):
                if cond:
                    bb = T(AT + 'get_actor_bounds', {'actor': {'refPath': main}})
                    bnd[lab] = [round(t, 1), round(g(v, 'Charge', 0), 3), str(bb)[:300]]
            dl = any(0 < (x or 0) < 12 for x in (g(v, 'MLaunched', None) or []))
            want = None
            if 'si' not in done and g(v, 'bBegun', None) and f > 0.9 and dl and t > 60: want = 'si'
            elif 'si' in done and 'no' not in done and f < 0.1: want = 'no'
            if want:
                pl, pyaw = xf(pawn); ml, _ = xf(main)
                rl = V(g(c0, 'RelativeLocation', {}))
                a = math.radians(pyaw)
                cw = (pl[0] + rl[0] * math.cos(a) - rl[1] * math.sin(a), pl[1] + rl[0] * math.sin(a) + rl[1] * math.cos(a))
                dx, dy = ml[0] - cw[0], ml[1] - cw[1]
                yaw = math.degrees(math.atan2(dy, dx)) - pyaw
                T(OT + 'set_properties', {'instance': {'refPath': cam}, 'values': json.dumps({'RelativeLocation': '(X=%f,Y=%f,Z=%f)' % (rl[0], rl[1], ml[2] - pl[2] + 10), 'RelativeRotation': '(Pitch=-3,Yaw=%f,Roll=0)' % yaw})})
                for k in range(6): gp(A, ['Fase'])
                cap(NM + '_foco_' + want); done.add(want)
                out['ev'].append([want, round(f, 2), round(t, 1), g(v, 'Merged', None), g(v, 'MLaunched', None), [round(x) for x in pl], round(pyaw, 1), [round(x) for x in ml]])
            if (g(d, 'Fase', 0) >= 8 and 'b1' in bnd) or t > 150: break
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': False, 'Speed': 1.0})})
    out['log'] = LOG[:20]
    try:
        out['mind'] = {str(k): round(x, 1) for k, x in mind.items()}; out['bnd'] = bnd
    except BaseException: pass
    T(AS + 'write_file', {'file_path': R0 + 'out/pie_' + NM + '.json', 'content': json.dumps(out)})
    return {'ev': out['ev'], 'gap': g(out, 'gap', None), 'mind': g(out, 'mind', None), 'bnd': g(out, 'bnd', None), 'err': g(out, 'err', None), 'log': [l[:150] for l in LOG[:4]], 'last': out['s'][-1] if g(out, 's', None) else None}
