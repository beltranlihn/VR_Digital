# tk27_manos.py (MEC, 2026-11-23 12:45) · TK-27: la mano de Inner Canvas en la V7. NO termina con result=run(). Idempotente.
# COPIA de BP_ICFlow_IC (VR_Test/Saved/ClaudeScripts/InnerCanvas/ic_flow2_dsl.py: FHands FINAL v8 + EnsureHands + el bloque del
# indice de FlowTick + EnableInput de FBoot). Tracker: .claude/skills/unreal-vr/blueprints/InnerCanvas.md "Mano nueva de Inner Canvas".
# BP_ManosV7_SC (ObraV7/Blueprints), una sola responsabilidad: en RUNTIME, sobre HandRight/HandLeft del pawn, malla SKM_ICMano8_R/L,
# MI_Hand_SC y escala 0,9 (el pawn NO se toca); en cada Tick, ABP_MannequinsXR.PoseAlphaIndexCurl con FInterpTo (16) hacia
# max(IA_Shoot, IA_Hand_IndexCurl) por lado (condicion de REV: en Hall/Entering/Recognizing el pawn escribe el indice por eventos de
# IA_Hand_IndexCurl y alli IA_Shoot no llega; con el max el dedo sigue a la accion que llegue. En IC era solo IA_Shoot, porque alla
# IA_Hand_IndexCurl no llegaba: OpenXR, IMC_Weapon a 1000). type_id real (find_node_types en el turno): Input|EnhancedActionValues|IA_Hand_IndexCurl_Right/Left (sin Get).
# Regla de TURNO (12:53): cada corrida < 60 s, sin PIE ni esperas adentro. La verificacion en PIE va con StartPIE + lecturas cortas.
# FASE 'leer'    (Test_QuestCtrl, solo lectura; UNA BP por corrida: BPI 0..6, tandas con DESDE y corte a PRESUPUESTO s; los BP quedan sucios: NO guardar): quien escribe PoseAlphaIndexCurl (el pawn lo
#                hace: ¿por evento o en cada Tick? si es por Tick hay DOS escritores -> parar y ver con REV) y quien cambia la malla
#                o el material de HandRight/HandLeft (SetSkeletalMesh*/SetMaterial en los BP que los nombran).
# FASE 'crear'   (Test_QuestCtrl): el BP. BeginPlay -> ManosInit (EnableInput self PC) · Tick -> ManosTick(Dt) = EnsureHands + indice.
# FASE 'colocar' (NIVEL abierto): uno en L_SoulCharger_V7 y, con tag TestOnly (se descarta en la Obra), uno en cada celda V7_*
#                que tiene ensayo propio (BP_StageRunner_SC / HallRunner). Conteo antes/despues; guarda solo ese nivel si +1.
import json
FASE = 'leer'
BPI = 0
DESDE = 0
PRESUPUESTO = 40.0
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NIVEL = '/Game/SoulCharger/ObraV7/L_SoulCharger_V7'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
MBP = HF + '/BP_ManosV7_SC.BP_ManosV7_SC'
HM = '/Game/InnerCanvas/Hands/'
MAT = '/Game/SoulCharger/Core/Pawn/Materials/MI_Hand_SC.MI_Hand_SC'
LEER = ['/Game/SoulCharger/Core/Pawn/BP_VRPawn_SC.BP_VRPawn_SC', '/Game/SoulCharger/Shared/UserTool/BP_UserTool_SC.BP_UserTool_SC',
        '/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC', '/SC_Breath/Blueprints/BP_BreathRig_SC.BP_BreathRig_SC',
        '/Game/SoulCharger/Core/ProtoSoul/BP_SoulPicker_SC.BP_SoulPicker_SC', '/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC',
        '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_MindDirector_SC.BP_MindDirector_SC']
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def neutro():
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    return str(cur) == NEUTRO and pie is False
# ---- cuerpos: copia de ic_flow2_dsl.py (FHands FINAL = _FHANDS_SOLO con MI_Hand_SC; DS(...) = setter de HandR/HandL) ----
def _rama(lado, nombre):
    return ('        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "' + nombre + '")\n'
            '          (Variables|Default|SetHand' + lado + ' (Transformation|GetAttachParent _c))\n'
            '          (Components|SkeletalMesh|SetSkeletalMeshAsset _c "' + HM + 'SKM_ICMano8_' + lado + '.SKM_ICMano8_' + lado + '")\n'
            '          (Rendering|Material|SetMaterial _c 0 "' + MAT + '")\n'
            '          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector 0.9 0.9 0.9)))')
FHANDS = ('(fn FHands ()\n  (Utilities|IsValid (Game|GetPlayerPawn 0)\n    (:"Is Valid"\n'
          '      (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")\n'
          + _rama('R', 'HandRight') + '\n' + _rama('L', 'HandLeft') + '))))')
ENSURE = '(fn EnsureHands ()\n  (Utilities|IsValid (Variables|Default|GetHandL)\n    (:"Is Not Valid"\n      (CallFunction|FHands))))'
INIT = '(fn ManosInit ()\n  (Input|EnableInput self (Game|GetPlayerController 0)))'
ABP = '(Utilities|Casting|CastToABP_MannequinsXR (Components|SkeletalMesh|GetAnimInstance _hc))'
TICK = ('(fn ManosTick (Dt)\n  (bind _dt (Math|Float|Min(Float) Dt 0.0333))\n  (CallFunction|EnsureHands)\n'
        '  (bind _shr (Math|Float|Max(Float) (select (Input|EnhancedActionValues|IA_Shoot_Right) 1.0 0.0) (Math|Float|Clamp(Float) (Input|EnhancedActionValues|IA_Hand_IndexCurl_Right))))\n'
        '  (bind _shl (Math|Float|Max(Float) (select (Input|EnhancedActionValues|IA_Shoot_Left) 1.0 0.0) (Math|Float|Clamp(Float) (Input|EnhancedActionValues|IA_Hand_IndexCurl_Left))))\n'
        '  (Utilities|IsValid (Game|GetPlayerPawn 0)\n    (:"Is Valid"\n'
        '      (for _hc (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")\n'
        '        (if (Utilities|String|Contains (Utilities|GetObjectName _hc) "Hand")\n'
        '          (Class|ABPMannequinsXR|SetPoseAlphaIndexCurl :self ' + ABP + ' :PoseAlphaIndexCurl (Math|Interpolation|FInterpTo (Class|ABPMannequinsXR|GetPoseAlphaIndexCurl ' + ABP + ') (select (Utilities|String|Contains (Utilities|GetObjectName _hc) "HandRight") _shr _shl) _dt 16.0)))))))')
FUN = [('FHands', FHANDS), ('EnsureHands', ENSURE), ('ManosInit', INIT), ('ManosTick', TICK)]
def leer():
    # UNA BP por corrida (BPI = indice en LEER) y sus grafos por tandas desde DESDE; corta sola a PRESUPUESTO s (regla de TURNO).
    import time
    t0 = time.time()
    bp = LEER[BPI]; nb = bp.split('.')[-1]
    ok, ex = T(AS + 'exists', {'path': bp.split('.')[0]})
    if not ex: return {'bp': nb, 'err': 'no existe', 'siguiente_bp': BPI + 1 if BPI + 1 < len(LEER) else None}
    ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': bp}})
    gs = [rp(g) for g in (gl or [])]
    nombre = 'tk27_leer_' + nb + '.json'
    acc = {}
    if DESDE > 0:
        ok, s = T(AS + 'read_file', {'file_path': OUT + nombre})
        try: acc = json.loads(s) if ok and s else {}
        except BaseException: acc = {}
        if not isinstance(acc, dict): acc = {}
    i = DESDE
    while i < len(gs):
        if time.time() - t0 > PRESUPUESTO: break
        for t in ('PoseAlphaIndexCurl', 'SetSkeletalMesh', 'SetSkinnedAsset', 'SetMaterial'):
            ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': gs[i]}, 'title': t})
            if ns: acc.setdefault(gs[i].split(':')[-1], []).append(t + ' x' + str(len(ns)))
        i += 1
    T(AS + 'write_file', {'file_path': OUT + nombre, 'content': json.dumps(acc)})
    out = {'bp': nb, 'grafos': len(gs), 'hechos': i, 'siguiente': (i if i < len(gs) else None),
           'siguiente_bp': (BPI + 1 if i >= len(gs) and BPI + 1 < len(LEER) else None), 'hits': acc, 'seg': round(time.time() - t0, 1)}
    if nb == 'BP_VRPawn_SC' and i >= len(gs):
        # el grafo donde el pawn escribe el indice, entero: ¿evento de input (IA_Hand_IndexCurl) o Tick?
        for gname in [k for k, v in acc.items() if any('PoseAlphaIndexCurl' in x for x in v)][:3]:
            ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + gname}})
            T(AS + 'write_file', {'file_path': OUT + 'tk27_pawn_' + gname + '.dsl.txt', 'content': str(d)})
            out['pawn_' + gname] = [l.strip()[:200] for l in str(d).split(chr(10)) if 'PoseAlphaIndexCurl' in l or l.startswith('(event') or 'EnhancedInputAction' in l][:8]
    return out
def crear():
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_ManosV7_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_ManosV7_SC', 'asset_type': {'refPath': '/Script/Engine.Actor'}})[0]
    B = {'refPath': MBP}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    for n in ('HandR', 'HandL'):
        if n not in sv: T(BT + 'add_object_variable', {'blueprint': B, 'name': n, 'object_class': '/Script/Engine.SceneComponent'})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for f, _ in FUN:
        if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': MBP + ':ManosTick'}})
    if '(Dt)' not in str(d): T(BT + 'add_function_param', {'graph': {'refPath': MBP + ':ManosTick'}, 'param_name': 'Dt', 'param_type': 'float', 'input_param': True})
    T(BT + 'compile_blueprint', {'blueprint': B})
    for f, code in FUN:
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': MBP + ':' + f}})
        if str(d).count('(') > 2: out[f] = 'ya'; continue
        ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': MBP + ':' + f}, 'code': code}); out[f] = ok
        if not ok: out['code'] = code[:500]; return out
        T(BT + 'compile_blueprint', {'blueprint': B})
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': MBP + ':EventGraph'}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf or []
    for ev, fn in (('AddEvent|EventBeginPlay', 'ManosInit'), ('AddEvent|EventTick', 'ManosTick')):
        if any(i['type_id'] in ('|' + fn, 'CallFunction|' + fn) for i in inf): out[fn + '_wire'] = 'ya'; continue
        e = [i for i in inf if i['type_id'] == ev]
        if e: ei = e[0]
        else:
            ok, en = T(BT + 'add_event', {'blueprint': B, 'event_name': ev.split('|')[-1].replace('Event', '', 1)})
            ok, ei = T(BT + 'get_node_infos', {'nodes': [en]})
            if not ok or not ei: out[fn + '_wire'] = 'sin ' + ev; continue
            ei = ei[0]
        eo = [q for q in ei['output_pins'] if q['type_id'] == 'Exec'][0]
        ok, cn = T(BT + 'create_node', {'graph': {'refPath': MBP + ':EventGraph'}, 'type_id': 'CallFunction|' + fn, 'pos': {'x': ei['position']['x'] + 300, 'y': ei['position']['y']}})
        ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
        w = [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
        if fn == 'ManosTick':
            so = [q for q in ei['output_pins'] if q['name'] == 'DeltaSeconds']; ti = [q for q in ci['input_pins'] if q['name'] == 'Dt']
            w.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin Dt')
        out[fn + '_wire'] = w
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': MBP + ':EventGraph'}}); out['eventgraph'] = str(eg)[:400]
    if out['compile_0'] and 'ManosTick' in str(eg) and 'ManosInit' in str(eg):
        out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_ManosV7_SC']})[0]
    return out
def colocar():
    out = {}
    ok, cur = T(SC + 'get_current_level', {})
    if str(cur) != NIVEL: return {'err': 'abrir ' + NIVEL + ' (is_dirty antes)', 'cur': str(cur)}
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); acts = [rp(x) for x in (a or [])]
    out['antes'] = len(acts)
    if any('BP_ManosV7_SC' in x for x in acts): out['ya'] = True; return out
    persist = NIVEL.endswith('L_SoulCharger_V7')
    if not persist and not any(('StageRunner' in x or 'HallRunner' in x) for x in acts):
        out['salta'] = 'la celda no tiene ensayo propio'; return out
    xf = {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
    ok, n = T(SC + 'add_to_scene_from_asset', {'asset_path': HF + '/BP_ManosV7_SC', 'name': 'BP_ManosV7_SC_C_0', 'xform': xf})
    if not ok: out['err'] = 'no se coloco'; return out
    nr = rp(n[0] if isinstance(n, list) else n)
    T(AC + 'set_label', {'actor': {'refPath': nr}, 'label': 'ManosV7'})
    if not persist: T(AC + 'add_tag', {'actor': {'refPath': nr}, 'tag': 'TestOnly'})
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); out['despues'] = len(a or [])
    out['tags'] = T(AC + 'get_tags', {'actor': {'refPath': nr}})[1]
    if out['despues'] == out['antes'] + 1: out['saved'] = T(AS + 'save_assets', {'asset_paths': [NIVEL]})[0]
    return out
def plano(d):
    # regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples; lo demas va como texto JSON
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def run():
  return plano(_run())
def _run():
  try:
    if FASE in ('leer', 'crear') and not neutro(): return {'err': 'no neutro o PIE'}
    r = leer() if FASE == 'leer' else crear() if FASE == 'crear' else colocar() if FASE == 'colocar' else {'err': 'FASE'}
    r['fase'] = FASE; r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
