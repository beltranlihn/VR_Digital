# TK-20 · prueba con INPUT REAL del sensor v4 (MEC, 2026-11-23). Para execute_tool_script; NO termina con `result = run()`.
# Receta de la V6 (ObraV6/src/corr1/pie_heart_mano2.py, probada): el grip derecho del pawn se CUELGA de un TargetPoint
# (set_parent_component) y se mueve el TargetPoint. Nunca set_properties sobre el pawn en PIE (deja TRASH camara y mandos).
# Corre en el persistente V7 con el director en DebugStart y bAuto false. bIgnoreTracking del rig/manager = sin visor no hay
# tracking; NO simula la respiracion ni el latido (eso seria bFakeBreath / bAuto, que quedan en false).
# MODO:
#   'respira' -> DebugStart 12 (instrucciones de Entering). Mano en la panza (horiz 10, vdrop 45 cm desde la camara, cara al
#                cuerpo) y, con el pacer corriendo, vaiven horizontal de AMP cm en fase con su guia (inhala 6 s / exhala 6 s).
#                PASA: CycleScores con >= 2 valores y su media >= 0,5.
#   'quieto'  -> control NEGATIVO de REV (R20-a): igual, mano en la panza y QUIETA. PASA: CycleScores vacio (0 ciclos).
#   'corazon' -> DebugStart 22 (instrucciones de Recognizing). Mano al pecho (horiz 10, vdrop 25). PASA: bHeartZone true
#                (debounce 1,5 s) y la etapa cierra la instruccion por la mano.
#   'color_azul' -> DebugStart 13 (mecanica de Entering): Color del MID de UserTool.Body azul a >= 3 s (R20-b).
#   'color_rojo' -> DebugStart 22 (instrucciones de Recognizing, despues de SetSensorColor): Color rojo a >= 3 s.
#   'ondas'   -> intruso de TK-23: DebugStart 3 (Hall). A >= 3 s, sin mano y despues con la mano colgada delante de la cara:
#                UserTool bMounted/Mode, visibilidad de Waves y AppearGlow EFECTIVO de su MID. Correr igual en la Obra original
#                (I = el director de L_SoulCharger_Obra, sin guardar) como control.
#   'hermana' -> intruso de TK-23 para TK-17b: DebugStart 3. A 1, 4 y 10 s: AppearT de Art (pildora) y bHidden de los actores
#                hijos de Sister y RingSoul del HUD. Antes de que nazca el HUD tienen que estar ocultos.
# Resultado a ObraV7/out/pie_tk20_<MODO>.json; al MCP vuelve un resumen.
import json, math

MODO = 'respira'
AMP = 1.0             # cm de vaiven (FakeAmpCm del rig = 1,5; con 1 queda en el rango de una respiracion normal)
TMAX = 400.0           # s de reloj del director como tope de la prueba
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/pie_tk20_'
I = '/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
DIRPAT = 'BP_ObraV7_SC_C'   # control en la Obra original: I = el BP_Obra_SC_C_n de L_SoulCharger_Obra (leer su nombre) y DIRPAT = 'BP_Obra_SC_C'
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
        for k, pat in (('dir', DIRPAT), ('rig', 'BP_BreathRig_SC_C'), ('stage', 'BP_BreathStage_SC_C'),
                       ('pacer', 'BP_Pacer_SC_C'), ('heart', 'BP_HeartManager_SC_C'), ('tool', 'BP_UserTool'),
                       ('pawn', 'BP_VRPawn_SC_C'), ('tp', 'TargetPoint_3'), ('hud', 'BP_SoulHUD3D')):
            if pat in r and k not in out: out[k] = r
    return out

def cam_xf(pawn):
    for c in T(AC + 'get_components', {'actor': {'refPath': pawn}}) or []:
        if 'Camera' in rp(c).split('.')[-1]:
            cr = rp(c)
            loc = gp(cr, ['RelativeLocation'])
            return cr
    return None

def world_of(actor):
    tr = T(AC + 'get_actor_transform', {'actor': {'refPath': actor}}) or {}
    if isinstance(tr, str):
        try: tr = json.loads(tr)
        except BaseException: tr = {}
    l = g(tr, 'location', {}) or {}
    return (g(l, 'x', 0), g(l, 'y', 0), g(l, 'z', 0)), g(g(tr, 'rotation', {}) or {}, 'yaw', 0)

def put(tp, x, y, z, yaw):
    T(AC + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z},
        'rotation': {'pitch': 0, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})

def guia(t):
    # guia del pacer 6-0-6-0: inhala -1 -> +1 en 6 s, exhala +1 -> -1 en 6 s
    p = t % 12.0
    return -1.0 + p / 3.0 if p < 6.0 else 1.0 - (p - 6.0) / 3.0

def run():
    out = {'modo': MODO, 'ev': [], 's': []}
    try:
        ds = {'respira': 12, 'quieto': 12, 'corazon': 22, 'color_azul': 13, 'color_rojo': 22, 'ondas': 3, 'hermana': 3}[MODO]
        ORIG = gp(I, ['DebugStart', 'bSimulated', 'Speed']); out['orig'] = ORIG
        sp(I, {'DebugStart': ds}); sp(I, {'bSimulated': False}); sp(I, {'Speed': 1.0})
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        R = {}
        for i in range(400):
            R = pie_refs()
            if 'dir' in R and 'pawn' in R and 'tp' in R and (('rig' in R and 'pacer' in R and 'stage' in R) or MODO in ('corazon', 'color_azul', 'color_rojo', 'ondas', 'hermana')):
                break
        out['refs'] = R
        grip = None
        for c in T(AC + 'get_components', {'actor': {'refPath': g(R, 'pawn', '')}}) or []:
            if rp(c).endswith('MotionControllerRightGrip'): grip = rp(c)
        tproot = T(AC + 'get_root_component', {'actor': {'refPath': g(R, 'tp', '')}})
        tproot = rp(tproot) if tproot else None
        colgado = False; base = None; t0 = None; t1 = 0; tpac = None; lastT = -9; color_azul = None; color_rojo = None; zona = None
        for it in range(200000):
            d = gp(g(R, 'dir', ''), ['T', 'Phase', 'PT', 'Stage'])
            if not d: break
            t = g(d, 'T', 0)
            if t - lastT < 0.1: continue
            lastT = t
            if MODO == 'hermana':
                if t0 is None: t0 = t
                for marca in (1.0, 4.0, 10.0):
                    if t - t0 >= marca and marca not in [e[1] for e in out['ev']]:
                        hud = g(R, 'hud', '')
                        fila = [round(t, 2), marca]
                        for comp in ('Art', 'Sister', 'RingSoul'):
                            ca = g(gp(hud + '.' + comp, ['ChildActor']), 'ChildActor', None)
                            car = rp(ca) if ca else None
                            fila.append([comp, car.split('.')[-1] if car else None, gp(car, ['bHidden']) if car else None])
                        ap = g(gp(hud + '.Art', ['ChildActor']), 'ChildActor', None)
                        fila.append(['AppearT', gp(rp(ap) + '.Appear', ['AppearT']) if ap else None])
                        out['ev'].append([fila[0], marca] + fila[2:])
                if t - t0 > 10.5: break
                continue
            if MODO == 'ondas':
                if t0 is None: t0 = t
                def lee_ondas(etq):
                    tool = g(R, 'tool', '')
                    w = tool + '.Waves'
                    st = gp(tool, ['bMounted', 'Mode'])
                    vis = gp(w, ['bVisible', 'bHiddenInGame'])
                    mats = g(gp(w, ['OverrideMaterials']), 'OverrideMaterials', []) or []
                    glow = [T('editor_toolset.toolsets.material_instance.MaterialInstanceTools.get_scalar_parameter', {'instance': m, 'name': 'AppearGlow'}) for m in mats if m]
                    out['ev'].append([etq, round(t, 2), st, vis, mats, glow])
                if not colgado and t - t0 >= 3.0:
                    lee_ondas('sin mano')
                    T(AC + 'set_parent_component', {'component': {'refPath': grip}, 'parent': {'refPath': tproot}})
                    (cx, cy, cz), yaw = world_of(g(R, 'pawn', ''))
                    fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                    put(g(R, 'tp', ''), cx + 35 * fx, cy + 35 * fy, cz + 100, yaw)
                    colgado = True; t1 = t
                if colgado and t - t1 >= 3.0:
                    lee_ondas('con la mano'); break
                continue
            if not colgado and not MODO.startswith('color') and g(d, 'Phase', 0) >= 5:
                if MODO in ('respira', 'quieto'):
                    sp(g(R, 'rig', ''), {'bIgnoreTracking': True})
                else:
                    sp(g(R, 'heart', ''), {'bIgnoreTracking': True})
                T(AC + 'set_parent_component', {'component': {'refPath': grip}, 'parent': {'refPath': tproot}})
                (cx, cy, cz), yaw = world_of(g(R, 'pawn', ''))
                quien = g(R, 'rig', '') if MODO in ('respira', 'quieto') else g(R, 'heart', '')
                drop = 45.0 if MODO in ('respira', 'quieto') else 25.0
                fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                bx, by, bz = cx + 10 * fx, cy + 10 * fy, cz + 120 - drop     # primera estimacion (ojos ~ pawn + 120)
                put(g(R, 'tp', ''), bx, by, bz, yaw)
                for k in range(3):   # correccion con la geometria que mide el propio rig/manager (camara -> grip)
                    for w in range(6): gp(g(R, 'dir', ''), ['T'])           # deja pasar unos cuadros
                    geo = gp(quien, ['GeomHoriz', 'GeomVDrop'])
                    gh, gv = g(geo, 'GeomHoriz', None), g(geo, 'GeomVDrop', None)
                    out['ev'].append(['geo', k, gh, gv])
                    if gh is None or gv is None: break
                    bz += (gv - drop)                  # VDrop crece hacia abajo: si es mayor que el objetivo, subir
                    bx += (10 - gh) * fx; by += (10 - gh) * fy
                    put(g(R, 'tp', ''), bx, by, bz, yaw)
                base = (bx, by, bz, yaw)
                colgado = True; t0 = t
                out['ev'].append(['mano colocada', round(t, 2), [round(v, 1) for v in base], gp(quien, ['GeomHoriz', 'GeomVDrop'])])
            if colgado and MODO == 'respira':
                pz = gp(g(R, 'pacer', ''), ['bRunning', 'T'])
                if g(pz, 'bRunning', False):
                    s = AMP * guia(g(pz, 'T', 0))
                    put(g(R, 'tp', ''), base[0] + s * math.cos(math.radians(base[3])), base[1] + s * math.sin(math.radians(base[3])), base[2], base[3])
            if colgado and MODO in ('respira', 'quieto') and len(out['s']) < 400:
                rg = gp(g(R, 'rig', ''), ['bZone', 'BreathOn', 'GeomHoriz', 'GeomVDrop', 'BreathNorm'])
                out['s'].append([round(t, 2), g(d, 'Phase', 0), rg])
            if colgado and MODO == 'corazon':
                h = gp(g(R, 'heart', ''), ['bHeartZone', 'GeomHoriz', 'GeomVDrop', 'BeatCount'])
                if zona is None and g(h, 'bHeartZone', False):
                    zona = t; out['ev'].append(['zona', round(t - t0, 2), h])
                if len(out['s']) < 300: out['s'].append([round(t, 2), g(d, 'Phase', 0), h])
            if MODO.startswith('color'):
                c = gp(g(R, 'tool', ''), ['Mode', 'ColorTo'])
                if t0 is None and g(c, 'Mode', 0) == 2 and g(d, 'Phase', 0) >= 5: t0 = t
                if t0 is not None and t - t0 >= 3.0:
                    body = g(R, 'tool', '') + '.Body'
                    mats = g(gp(body, ['OverrideMaterials']), 'OverrideMaterials', []) or []
                    eff = None
                    for m in mats:
                        if m:
                            eff = T('editor_toolset.toolsets.material_instance.MaterialInstanceTools.get_vector_parameter', {'instance': m, 'name': 'Color'})
                    out['res'] = {'Mode': g(c, 'Mode', None), 'ColorTo': g(c, 'ColorTo', None), 'mats': mats, 'Color_efectivo': eff}
                    break
            if t > TMAX: break
            if MODO in ('respira', 'quieto') and colgado:
                sc = gp(g(R, 'stage', ''), ['CycleScores', 'Phase'])
                if g(sc, 'Phase', 0) >= 13: out['ev'].append(['etapa cerro', round(t, 2)]); break
                if MODO == 'respira' and len(g(sc, 'CycleScores', []) or []) >= 2: out['ev'].append(['2 ciclos', round(t, 2)]); break
                if tpac is None and g(gp(g(R, 'pacer', ''), ['bRunning']), 'bRunning', False): tpac = t; out['ev'].append(['pacer corre', round(t, 2)])
                if MODO == 'quieto' and tpac is not None and t - tpac > 27.0: out['ev'].append(['27 s de pacer', round(t, 2)]); break
        if not MODO.startswith('color'): out['res'] = {}
        if MODO in ('respira', 'quieto'):
            sc = gp(g(R, 'stage', ''), ['CycleScores'])
            v = g(sc, 'CycleScores', []) or []
            on_max = max([g(x[2], 'BreathOn', 0) or 0 for x in out['s']] or [0])
            if MODO == 'respira':
                pasa = len(v) >= 2 and sum(v) / len(v) >= 0.5 and on_max > 0.5
            else:
                pasa = on_max <= 0.5 and (len(v) == 0 or max(v) < 0.3)
            out['res'] = {'CycleScores': v, 'n': len(v), 'media': (sum(v) / len(v)) if v else None, 'BreathOn_max': on_max, 'pasa': pasa}
        if MODO == 'corazon':
            out['res'] = {'zona_tras_mano': (zona - t0) if (zona and t0) else None, 'pasa': zona is not None}
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    O0 = g(out, 'orig', {}) or {}
    sp(I, {'DebugStart': g(O0, 'DebugStart', -1)}); sp(I, {'Speed': g(O0, 'Speed', 1.0)}); sp(I, {'bSimulated': g(O0, 'bSimulated', True)})
    out['restaurado'] = gp(I, ['DebugStart', 'bSimulated', 'Speed'])
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': OUT + MODO + ('' if DIRPAT == 'BP_ObraV7_SC_C' else '_obra') + '.json', 'content': json.dumps(out)})
    return {'modo': MODO, 'ev': out['ev'][:12], 'res': g(out, 'res', None), 'refs': list(g(out, 'refs', {}).keys()),
            'err': g(out, 'err', None), 'nlog': len(LOG), 'log0': [l[:150] for l in LOG[:3]], 'orig': g(out, 'orig', None), 'restaurado': g(out, 'restaurado', None)}
