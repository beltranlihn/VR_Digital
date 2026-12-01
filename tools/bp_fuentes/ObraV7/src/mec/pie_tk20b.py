import json, math
# TK-20 · pruebas en PIE v2 (MEC, 2026-11-23): mano colgada de la CAMARA del pawn (instrumento de pie_respira2.py).
# MODO 'corazon'    : DebugStart 22. En fase >= 5, mano al pecho (horiz 10, vdrop 25) -> bHeartZone del HeartManager y fase.
# MODO 'color_azul' : DebugStart 13. A >= 3 s de UserTool.Mode 2: Color EFECTIVO del MID del slot 0 de Body.
# MODO 'color_rojo' : DebugStart 22. A >= 3 s de la fase 5 de Recognizing: lo mismo (despues de SetSensorColor).
# MODO 'ondas'      : DebugStart 3 (Hall). A 3 s sin mano y a 3 s con la mano colgada delante de la cara: bMounted, Mode,
#                     visibilidad de Waves y AppearGlow EFECTIVO de su MID. Para el control en la Obra original: I y DIRPAT.
MODO = 'corazon'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
MI = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/pie_tk20_'
I = '/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
DIRPAT = 'BP_ObraV7_SC_C'
SUF = ''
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
        for k, pat in (('dir', DIRPAT), ('heart', 'BP_HeartManager_SC_C'), ('tool', 'BP_UserTool'), ('pawn', 'BP_VRPawn_SC_C'), ('tp', 'TargetPoint_3')):
            if pat in r and k not in out: out[k] = r
    return out
def rel(tp, x, y, z):
    T(AC + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': False})
def mano(R, cam, grip, tproot, x, z):
    T(AC + 'set_parent_component', {'component': {'refPath': tproot}, 'parent': {'refPath': cam}})
    rel(g(R, 'tp', ''), x, 0, z)
    T(AC + 'set_parent_component', {'component': {'refPath': grip}, 'parent': {'refPath': tproot}})
def mats_de(comp):
    ms = g(gp(comp, ['OverrideMaterials']), 'OverrideMaterials', []) or []
    return [rp(m) for m in ms if m]
def run():
    out = {'modo': MODO, 'ev': []}
    try:
        ds = {'corazon': 22, 'color_azul': 13, 'color_rojo': 22, 'ondas': 3}[MODO]
        ORIG = gp(I, ['DebugStart', 'bSimulated', 'Speed']); out['orig'] = ORIG
        sp(I, {'DebugStart': ds}); sp(I, {'bSimulated': False}); sp(I, {'Speed': 1.0})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        R = {}
        for i in range(400):
            R = pie_refs()
            if 'dir' in R and 'pawn' in R and 'tp' in R and 'tool' in R and ('heart' in R or MODO != 'corazon'): break
        out['refs'] = R
        grip = None; cam = None
        for c in T(AC + 'get_components', {'actor': {'refPath': g(R, 'pawn', '')}}) or []:
            n = rp(c).split('.')[-1]
            if n == 'MotionControllerRightGrip': grip = rp(c)
            if cam is None and 'Camera' in n: cam = rp(c)
        tproot = T(AC + 'get_root_component', {'actor': {'refPath': g(R, 'tp', '')}})
        tproot = rp(tproot) if tproot else None
        tool = g(R, 'tool', '')
        hecho = False; t0 = None; t1 = None; lastT = -9; zona = None
        for it in range(200000):
            d = gp(g(R, 'dir', ''), ['T', 'Phase'])
            if not d: break
            t = g(d, 'T', 0); F = g(d, 'Phase', 0)
            if t - lastT < 0.1: continue
            lastT = t
            if MODO == 'corazon':
                if not hecho and F >= 5:
                    sp(g(R, 'heart', ''), {'bIgnoreTracking': True})
                    mano(R, cam, grip, tproot, 10, -25)
                    x, z = 10.0, -25.0
                    for k in range(3):
                        for w in range(6): gp(g(R, 'dir', ''), ['T'])
                        geo = gp(g(R, 'heart', ''), ['GeomHoriz', 'GeomVDrop'])
                        gh, gv = g(geo, 'GeomHoriz', None), g(geo, 'GeomVDrop', None)
                        out['ev'].append(['geo', k, gh, gv])
                        if not gh and not gv: continue
                        x += (10 - gh); z += (gv - 25.0); rel(g(R, 'tp', ''), x, 0, z)
                    hecho = True; t0 = t; out['ev'].append(['mano al pecho', round(t, 2), F])
                if hecho:
                    h = gp(g(R, 'heart', ''), ['bHeartZone', 'GeomHoriz', 'GeomVDrop'])
                    if zona is None and g(h, 'bHeartZone', False): zona = t; out['ev'].append(['zona', round(t - t0, 2), h])
                    if zona is not None and (F >= 6 or t - zona > 15): out['ev'].append(['fase', F, round(t - t0, 2)]); break
                    if t - t0 > 40: out['ev'].append(['sin zona en 40 s', h]); break
            elif MODO.startswith('color'):
                c = gp(tool, ['Mode'])
                if t0 is None and g(c, 'Mode', 0) == 2 and F >= (6 if MODO == 'color_azul' else 5): t0 = t
                if t0 is not None and t - t0 >= 3.0:
                    ms = mats_de(tool + '.Body')
                    eff = [T(MI + 'get_vector_parameter', {'instance': {'refPath': m}, 'name': 'Color'}) for m in ms[:1]]
                    out['res'] = {'Mode': g(c, 'Mode', None), 'Fase': F, 'mat0': ms[:1], 'Color_efectivo': eff,
                                  'malla': g(gp(tool + '.Body', ['StaticMesh']), 'StaticMesh', None)}
                    break
                if t > 120: out['ev'].append(['sin Mode 2 en 120 s', c]); break
            elif MODO == 'ondas':
                if t0 is None: t0 = t
                def lee(etq):
                    st = gp(tool, ['bMounted', 'Mode'])
                    vis = gp(tool + '.Waves', ['bVisible', 'bHiddenInGame'])
                    ms = mats_de(tool + '.Waves')
                    glow = [T(MI + 'get_scalar_parameter', {'instance': {'refPath': m}, 'name': 'AppearGlow'}) for m in ms[:1]]
                    out['ev'].append([etq, round(t, 2), st, vis, ms[:1], glow])
                if t1 is None and t - t0 >= 3.0:
                    lee('sin mano'); mano(R, cam, grip, tproot, 35, -20); t1 = t
                if t1 is not None and t - t1 >= 3.0:
                    lee('con la mano'); break
        if MODO == 'corazon':
            out['res'] = {'zona_tras_mano': (zona - t0) if (zona and t0) else None, 'pasa': zona is not None}
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    O0 = g(out, 'orig', {}) or {}
    sp(I, {'DebugStart': g(O0, 'DebugStart', -1)}); sp(I, {'Speed': g(O0, 'Speed', 1.0)}); sp(I, {'bSimulated': g(O0, 'bSimulated', True)})
    out['restaurado'] = gp(I, ['DebugStart', 'bSimulated', 'Speed'])
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': OUT + MODO + SUF + '2.json', 'content': json.dumps(out)})
    return {'modo': MODO, 'ev': out['ev'][:10], 'res': g(out, 'res', None), 'err': g(out, 'err', None), 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]], 'restaurado': g(out, 'restaurado', None)}
