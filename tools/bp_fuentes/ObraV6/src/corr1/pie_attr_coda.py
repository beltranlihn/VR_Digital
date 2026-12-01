import json, math
# pie_attr_coda.py (cierre CORR1): PIE DebugStage 3 + bAuto. En la coda mide la casa de los cometas de la melodia
# (EyePos + HangOff, lo que SAtHome escribe al polvo) contra sc3_melody, y hace la PRUEBA DE CABEZA sin tocar propiedades del pawn:
# la camara se cuelga de un TargetPoint puesto en EyePos (set_parent_component; queda con su relativo 0) y se gira/mueve el
# TargetPoint (+-40 grados, +-20 cm).
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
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
def xfull(r):
    tr = T(AT + 'get_actor_transform', {'actor': {'refPath': r}}) or {}
    if isinstance(tr, str):
        try: tr = json.loads(tr)
        except BaseException: tr = {}
    return V(g(tr, 'location', None) or {}), g(g(tr, 'rotation', None) or {}, 'yaw', 0)
def r1(v): return [round(x, 1) for x in v]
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
def run():
    out = {'ev': [], 's': [], 'head': []}
    try:
        T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': 3, 'bAuto': True, 'Speed': 1.0})})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        st = None; pawn = None; tp = None
        for i in range(8000):
            if i % 50 == 0: closelog()
            for x in T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
                r = x['refPath']
                if 'UEDPIE' not in r: continue
                if 'BP_StageAttracting_V6_SC' in r: st = r
                if 'BP_VRPawn' in r: pawn = r
                if r.startswith(PL + 'TargetPoint') and (tp is None or r.endswith('TargetPoint_7')): tp = r
            if st and pawn and tp: break
        mel = None
        for x in T(ST + 'find_actors', {'name': '', 'tag': 'sc3_melody', 'collision_channels': []}) or []:
            if 'UEDPIE' in x['refPath']: mel = x['refPath']
        cam = None
        for c in T(AT + 'get_components', {'actor': {'refPath': pawn}}) or []:
            n = c['refPath'].split('.')[-1]
            if n == 'Camera' or ('Camera' in n and 'Manager' not in n and 'Proxy' not in n): cam = c['refPath']
        tproot = T(AT + 'get_root_component', {'actor': {'refPath': tp}})
        tproot = g(tproot, 'refPath', None) if isinstance(tproot, dict) else tproot
        s0 = gp(st, ['AW', 'Hang', 'HomeBlend'])
        aw = g(g(s0, 'AW', {}), 'refPath', None); hang = g(g(s0, 'Hang', {}), 'refPath', None); hb = g(s0, 'HomeBlend', 1.5)
        out['refs'] = [st, aw, hang, mel, cam, tp]
        def target():
            s = gp(st, ['CodaT', 'HomeFrom', 'bHomeOn', 'bMelodyIn', 'bHangGone', 'Ph'])
            e = V(g(gp(aw, ['EyePos']), 'EyePos', {}))
            m = xfull(mel)[0] if mel else (0, 0, 0)
            hf = V(g(s, 'HomeFrom', {})); to = [m[j] - e[j] for j in range(3)]
            k0 = max(0.0, min(1.0, g(s, 'CodaT', 0) / max(hb, 0.1))); k = k0 * k0 * (3 - 2 * k0)
            tg = [e[j] + hf[j] + (to[j] - hf[j]) * k for j in range(3)]
            dist = math.sqrt(sum((tg[j] - m[j]) ** 2 for j in range(3)))
            return s, e, m, tg, dist
        lastT = -9; f0 = None; headDone = False; t0 = None
        for it in range(3000000):
            d = gp(A, ['Fase', 'T'])
            if not d: break
            t = g(d, 'T', 0); F = g(d, 'Fase', 0)
            if t - lastT < 0.25: continue
            lastT = t
            s, e, m, tg, dist = target()
            ct = g(s, 'CodaT', 0)
            if ct > 0:
                if t0 is None: t0 = t; out['ev'].append(['coda', round(t, 2), 'eye', r1(e), 'melody', r1(m), 'desde', r1(V(g(s, 'HomeFrom', {})))])
                if len(out['s']) < 200: out['s'].append([round(t, 2), F, round(ct, 2), g(s, 'bMelodyIn', None), g(s, 'bHangGone', None), round(dist, 1), r1(tg), r1(xfull(hang)[0]) if hang else None])
            if ct >= hb + 0.3 and not headDone:
                headDone = True
                T(AT + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': e[0], 'y': e[1], 'z': e[2]}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
                T(AT + 'set_parent_component', {'component': {'refPath': cam}, 'parent': {'refPath': tproot}})
                for k in range(5): gp(A, ['Fase'])
                tl, ty = xfull(tp)
                b = {'melody': r1(m), 'casa': r1(tg), 'eye': r1(e), 'hang': r1(xfull(hang)[0]) if hang else None}
                cap('attr_cabeza_0')
                res = {'antes': b}
                for sg in (1, -1):
                    T(AT + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': tl[0], 'y': tl[1] + 20 * sg, 'z': tl[2]}, 'rotation': {'pitch': 0, 'yaw': ty + 40 * sg, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
                    for k in range(5): gp(A, ['Fase'])
                    s2, e2, m2, tg2, d2 = target()
                    res['cabeza%+d' % sg] = {'melody': r1(m2), 'casa': r1(tg2), 'eye': r1(e2), 'hang': r1(xfull(hang)[0]) if hang else None, 'codaT': round(g(s2, 'CodaT', 0), 2)}
                    cap('attr_cabeza_%s' % ('p40' if sg > 0 else 'm40'))
                T(AT + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': tl[0], 'y': tl[1], 'z': tl[2]}, 'rotation': {'pitch': 0, 'yaw': ty, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
                out['head'].append(res)
            if g(s, 'bHangGone', False) and 'gone' not in [x[0] for x in out['ev']]:
                out['ev'].append(['gone', round(t, 2), round(ct, 2), round(dist, 1)])
            if F >= 7 or t > 240: break
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    T(OT + 'set_properties', {'instance': {'refPath': I}, 'values': json.dumps({'DebugStage': -1, 'bAuto': False, 'Speed': 1.0})})
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/pie_attr_coda.json', 'content': json.dumps(out)})
    return {'ev': out['ev'], 'head': out['head'], 'refs': g(out, 'refs', None), 'err': g(out, 'err', None), 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]], 'last': out['s'][-1] if out['s'] else None}
