import json, math
# pie_hall_ring.py (cierre CORR1): PIE del Hall de la V6 (DebugStage -1, bAuto, Speed 1). Mide donde esta la elegida respecto de
# hall_soul_present cuando nace el alma con su anillo (BornObra), y la pose del alma V6 despues. No toca el pawn.
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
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
    return [round(x, 1) for x in V(g(tr, 'location', None) or {})], round(g(g(tr, 'scale', None) or {}, 'x', 0), 3)
def run():
    out = {'ev': [], 's': []}
    try:
        T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': True, 'Speed': 1.0})})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        hd = None; sh = None; soul = None; tp = None
        for i in range(8000):
            for x in T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
                r = x['refPath']
                if 'UEDPIE' not in r: continue
                if 'BP_HallDirector_SC' in r: hd = r
                if 'BP_StageHall_V6_SC' in r: sh = r
                if 'BP_SoulV6_SC' in r: soul = r
            if hd and sh and soul: break
        for x in T(ST + 'find_actors', {'name': '', 'tag': 'hall_soul_present', 'collision_channels': []}) or []:
            tp = x['refPath']
        out['refs'] = [hd, sh, soul, tp]
        out['cfg'] = gp(sh, ['RingFrom', 'RingUntil', 'RingForce', 'RingNearCm'])
        out['tp'] = xf(tp) if tp else None
        lastT = -9; lastStep = None; born = None
        for it in range(3000000):
            d = gp(A, ['Fase', 'T'])
            if not d: break
            t = g(d, 'T', 0)
            if t - lastT < 0.2: continue
            lastT = t
            h = gp(hd, ['Step', 'ChosenSoul', 'Souls'])
            stp = g(h, 'Step', -1); ci = g(h, 'ChosenSoul', -1)
            r = gp(sh, ['RingNear', 'RingDone'])
            ch = None
            if ci is not None and ci >= 0:
                ss = g(h, 'Souls', []) or []
                if ci < len(ss): ch = g(ss[ci], 'refPath', None)
            if stp != lastStep:
                out['ev'].append(['paso', stp, round(t, 2), ci, xf(ch) if ch else None]); lastStep = stp
            if stp is not None and stp >= 14 and len(out['s']) < 200:
                out['s'].append([round(t, 2), stp, g(r, 'RingNear', None), g(r, 'RingDone', None), xf(ch) if ch else None, xf(soul)])
            if g(r, 'RingDone', False) and born is None:
                born = t; out['ev'].append(['RingDone', round(t, 2), 'elegida', xf(ch) if ch else None, 'alma', xf(soul)])
            if born is not None and t - born > 6: out['ev'].append(['6 s despues', xf(ch) if ch else None, xf(soul)]); break
            if t > 200: break
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': False, 'Speed': 1.0})})
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/pie_hall_ring.json', 'content': json.dumps(out)})
    return {'ev': out['ev'][-12:], 'cfg': g(out, 'cfg', None), 'tp': g(out, 'tp', None), 'err': g(out, 'err', None), 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]]}
