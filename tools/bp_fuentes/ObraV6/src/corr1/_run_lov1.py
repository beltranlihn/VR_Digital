import json, math
# pie_loving_merge.py (cierre CORR1): PIE DebugStage 2 + bAuto; muestrea Merged, distancia de cada amebita al centro y la carga.
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/'
I = '/Game/SoulCharger/ObraV6/L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
A = '/Game/SoulCharger/ObraV6/UEDPIE_0_L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
NM = 'lov1'
CAPS = ['si','no','merge']
TMAX = 200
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
def run():
    out = {'s': [], 'ev': [], 'caps': []}
    try:
        T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': 2, 'bAuto': True, 'Speed': 1.0})})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        lf = None; main = None
        for i in range(6000):
            if i % 50 == 0: closelog()
            acts = T(ST + 'find_actors', {'name': 'LovingFocus', 'tag': '', 'collision_channels': []}) or []
            for x in acts:
                if 'BP_LovingFocus_V6_SC' in x['refPath'] and 'UEDPIE' in x['refPath']: lf = x['refPath']
            if lf: break
        out['lf'] = lf
        if not lf: raise Exception('sin LovingFocus')
        m = gp(lf, ['Main', 'MergeGap', 'bWords', 'ApproachTime', 'ScatterTime', 'MergeTime', 'FocusNeed', 'FillMotes', 'Packets'])
        out['cfg'] = m
        main = g(m, 'Main', None)
        if isinstance(main, dict): main = g(main, 'refPath', None)
        lastT = -9; mind = {}; lastMerged = 0; done = set(); lastst = None
        for it in range(2000000):
            d = gp(A, ['Fase', 'T', 'PT'])
            if not d: break
            t = g(d, 'T', 0)
            if t - lastT < 0.5: continue
            lastT = t
            v = gp(lf, ['Phase', 'bBegun', 'bEndAsk', 'Focus', 'Merged', 'Charge', 'ChargeT', 'StillLeft', 'StillNext', 'MState', 'MApproach', 'MEnergy', 'MPos', 'MLaunched', 'MArrived'])
            tr = (T(AT + 'get_actor_transform', {'actor': {'refPath': main}}) if main else None) or {}
            if isinstance(tr, str):
                try: tr = json.loads(tr)
                except BaseException: tr = {}
            mc = V(g(tr, 'location', None) or g(tr, 'translation', None) or {})
            if 'trraw' not in out: out['trraw'] = str(tr)[:200]
            ds = []
            for k, p in enumerate(g(v, 'MPos', None) or []):
                q = V(p); dd = math.sqrt(sum((q[j] - mc[j]) ** 2 for j in range(3)))
                ds.append(round(dd, 1))
                st = (g(v, 'MState', None) or [0] * 99)[k]
                if st == 1: mind[k] = min(g(mind, k, 1e9), dd)
            row = [round(t, 1), g(d, 'Fase', None), g(v, 'Phase', None), g(v, 'bBegun', None), g(v, 'bEndAsk', None), round(g(v, 'Focus', 0), 2), g(v, 'Merged', None),
                   round(g(v, 'Charge', 0), 3), round(g(v, 'ChargeT', 0), 3), g(v, 'StillLeft', None), g(v, 'StillNext', None), g(v, 'MState', None),
                   [round(x, 2) for x in (g(v, 'MApproach', None) or [])], [round(x, 2) for x in (g(v, 'MEnergy', None) or [])], ds, g(v, 'MLaunched', None), g(v, 'MArrived', None)]
            out['s'].append(row)
            f = g(v, 'Focus', 0)
            if 'si' in CAPS and 'si' not in done and g(v, 'bBegun', None) and f > 0.8: cap(NM + '_foco_si'); done.add('si'); out['ev'].append(['foco si', f, t])
            if 'no' in CAPS and 'no' not in done and 'si' in done and g(v, 'bBegun', None) and f < 0.12: cap(NM + '_foco_no'); done.add('no'); out['ev'].append(['foco no', f, t])
            mn = min([x for k, x in enumerate(ds) if (g(v, 'MState', None) or [0] * 99)[k] == 1] or [999])
            if 'merge' in CAPS and 'merge' not in done and any((x or 0) > 0 for x in (g(v, 'MLaunched', None) or [])):
                cap(NM + '_fusion'); done.add('merge'); out['ev'].append(['fusion', mn, t])
            if (g(v, 'Merged', None) or 0) != lastMerged: out['ev'].append(['Merged', g(v, 'Merged', None), t]); lastMerged = g(v, 'Merged', None) or 0
            if g(d, 'Fase', 0) >= 8 or t > TMAX: break
        out['mind'] = {str(k): round(x, 1) for k, x in mind.items()}
        out['mc'] = mc
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': False, 'Speed': 1.0})})
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/pie_' + NM + '.json', 'content': json.dumps(out)})
    return {'n': len(out['s']), 'ev': out['ev'][:20], 'mind': g(out, 'mind', None), 'err': g(out, 'err', None), 'nlog': len(LOG), 'cfg': g(out, 'cfg', None), 'last': out['s'][-1][:10] if out['s'] else None}
