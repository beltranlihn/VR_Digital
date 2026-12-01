import json
# pie_test.py (agente Unreal, CORRECCIONES-1): PIE de L_SoulCharger_V6 con DebugStage/bAuto/Speed; en cada disparo (fase, PT
# minimo, nombre) hace la PRUEBA DE CABEZA (gira la camara +40 de yaw y la corre 20 cm; despues -40 y -20) y lee la pose de
# mundo del velo, el titulo, el alma, el lider y el pawn antes y despues; con cap=True saca una captura. Para en la fase STOP.
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/'
I = '/Game/SoulCharger/ObraV6/L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
PL = '/Game/SoulCharger/ObraV6/UEDPIE_0_L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.'
A = PL + 'BP_ObraV6_SC_C_0'
DS = __DS__
SPEED = __SPEED__
TRIG = __TRIG__
STOP = __STOP__
NM = '__NM__'
LOG = []
def T(n, p):
    try: return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:160]); return None
def gp(r, props):
    v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props})
    try: return json.loads(v)
    except BaseException: return {}
def r1(d):
    if not isinstance(d, dict): return []
    return [round(d.get(k, 0), 1) for k in ('x', 'y', 'z', 'pitch', 'yaw', 'roll') if k in d]
def cap(nm):
    img = T(EA + 'CaptureEditorImage', {})
    if img: T(AS + 'write_file', {'file_path': R0 + 'caps/raw/' + nm + '.txt', 'content': img['data']})
def poses(R):
    o = {}
    for k, r in R.items():
        if not r: continue
        d = gp(r, ['RelativeLocation', 'RelativeRotation'])
        o[k] = r1(d.get('RelativeLocation')) + r1(d.get('RelativeRotation'))
    v = gp(A, ['TravT', 'PawnV', 'LeadV', 'VeilLoc'])
    o['dir'] = [round(v.get('TravT', 0), 2), round(v.get('PawnV', 0), 1), round(v.get('LeadV', 0), 1), r1(v.get('VeilLoc'))]
    return o
def run():
    out = {'tr': [], 'head': [], 'caps': []}
    try:
        T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': DS, 'bAuto': True, 'Speed': SPEED})})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        acts = []
        for i in range(3000):
            acts = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []
            if any(x['refPath'] == A for x in acts): break
        R = {}
        for x in acts:
            r = x['refPath']
            if 'BP_VRPawn' in r: R['pawnA'] = r
            if 'BP_SoulV6' in r: R['soul'] = r + '.DefaultSceneRoot'
        R['lead'] = PL + 'TargetPoint_7.SceneComp'
        R['veil'] = A + '.Veil'
        R['title'] = A + '.Title'
        cam = None
        cs = T(AT + 'get_components', {'actor': {'refPath': R.get('pawnA', '')}}) or []
        for c in cs:
            n = c['refPath'].split('.')[-1]
            if 'Camera' in n and 'Manager' not in n and 'Proxy' not in n: cam = c['refPath']
            if n in ('DefaultSceneRoot', 'Root', 'VROrigin') and 'pawn' not in R: R['pawn'] = c['refPath']
        R['cam'] = cam
        out['R'] = {k: (v or '').split('.')[-1] for k, v in R.items()}
        pawnA = R.pop('pawnA', None)
        last = None; j = 0
        for i in range(900000):
            v = gp(A, ['Fase', 'PT', 'T', 'K', 'TravT', 'bTravOn'])
            if not v: break
            key = (v.get('Fase'), v.get('K'))
            if key != last:
                out['tr'].append([v.get('Fase'), v.get('K'), round(v.get('T', 0), 1)]); last = key
            if j < len(TRIG):
                f, pt, nm, docap, travt = TRIG[j]
                if v.get('Fase') == f and v.get('PT', 0) >= pt and v.get('TravT', 0) >= travt:
                    b = poses(R)
                    if docap: cap(nm); out['caps'].append(nm)
                    c0 = gp(cam, ['RelativeLocation', 'RelativeRotation']) if cam else {}
                    l0 = c0.get('RelativeLocation', {'x': 0, 'y': 0, 'z': 0}); y0 = c0.get('RelativeRotation', {}).get('yaw', 0)
                    res = {'nm': nm, 'antes': b, 'cam0': r1(l0) + [round(y0, 1)]}
                    for sgn in (1, -1):
                        T(OT + 'set_properties', {'instance': {'refPath': cam}, 'values': json.dumps({'RelativeRotation': '(Pitch=0,Yaw=%f,Roll=0)' % (y0 + 40 * sgn)})})
                        T(OT + 'set_properties', {'instance': {'refPath': cam}, 'values': json.dumps({'RelativeLocation': '(X=%f,Y=%f,Z=%f)' % (l0['x'], l0['y'] + 20 * sgn, l0['z'])})})
                        for k in range(25): gp(A, ['Fase'])
                        cc = gp(cam, ['RelativeLocation', 'RelativeRotation'])
                        res['cam%+d' % sgn] = r1(cc.get('RelativeLocation')) + [round(cc.get('RelativeRotation', {}).get('yaw', 0), 1)]
                        res['desp%+d' % sgn] = poses(R)
                        if docap and sgn == 1: cap(nm + '_cabeza'); out['caps'].append(nm + '_cabeza')
                    T(OT + 'set_properties', {'instance': {'refPath': cam}, 'values': json.dumps({'RelativeRotation': '(Pitch=0,Yaw=%f,Roll=0)' % y0})})
                    T(OT + 'set_properties', {'instance': {'refPath': cam}, 'values': json.dumps({'RelativeLocation': '(X=%f,Y=%f,Z=%f)' % (l0['x'], l0['y'], l0['z'])})})
                    out['head'].append(res); j += 1
            if v.get('Fase') in STOP: break
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': False, 'Speed': 1.0})})
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/pie_' + NM + '.json', 'content': json.dumps(out, indent=1)})
    return {'tr': out['tr'][-12:], 'caps': out['caps'], 'err': out.get('err'), 'nlog': len(LOG), 'R': out.get('R')}
