# seco.py - prueba EN SECO de los tool scripts de MEC (sin Unreal). MEC, 2026-11-23.
# Carga el script, reemplaza execute_tool por un simulador con respuestas verosimiles (y opcionalmente fallas) y corre run().
# Atrapa los errores de Python propios (indices, claves, tipos) que en el editor abortan el script.
# Diccionarios estrictos como el sandbox: .get(k, default) da error (gotcha 337).
# Uso: python seco.py <script.py> [VAR=valor ...]     p.ej.  python seco.py pie_tk20.py MODO='quieto'
import json, sys, math, re, types

class Strict(dict):
    def get(self, k, *a):
        if a: raise TypeError('_StrictDict.get no acepta default (como el sandbox)')
        return dict.get(self, k)

def strictify(x):
    if isinstance(x, dict): return Strict({k: strictify(v) for k, v in x.items()})
    if isinstance(x, list): return [strictify(v) for v in x]
    return x

CALLS = []
STATE = {'T': 0.0, 'phase': 0, 'pie': False, 'nivel': '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl', 'file': '[]'}

def sim(name, payload):
    p = json.loads(payload)
    tool = name.split('.')[-1]
    CALLS.append(tool)
    lvl = '/Game/SoulCharger/ObraV7/UEDPIE_0_L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.'
    if tool == 'find_actors':
        if STATE['pie']:
            n = ['BP_ObraV7_SC_C_0', 'BP_BreathRig_SC_C_0', 'BP_BreathStage_SC_C_0', 'BP_Pacer_SC_C_0', 'BP_HeartManager_SC_C_0',
                 'BP_UserTool_SC_C_0', 'BP_VRPawn_SC_C_0', 'TargetPoint_3', 'SkeletalMeshActor_0']
            return {'returnValue': [{'refPath': lvl + x} for x in n]}
        return {'returnValue': [{'refPath': '/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.' + x}
                                for x in ['BP_UserTool_SC_C_0', 'TargetPoint_0', 'BP_SeqRig_SC_C_0', 'BP_SoulHUD3D_SC_C_0'] + (['PlayerStart_0', 'BP_TBDirector_NC_C_0', 'BP_ResultsArt_SC_C_0'] if STATE.get('ps') else [])]}
    if tool == 'StartPIE': STATE['pie'] = True; return {'returnValue': True}
    if tool == 'StopPIE': STATE['pie'] = False; return {'returnValue': True}
    if tool == 'get_properties':
        props = p['properties']; out = {}
        STATE['T'] += 0.15
        if STATE['T'] > 8: STATE['phase'] = 6
        elif STATE['T'] > 2: STATE['phase'] = 5
        for k in props:
            out[k] = {'T': STATE['T'], 'Phase': STATE['phase'], 'PT': STATE['T'], 'Stage': 0, 'bRunning': STATE['T'] > 10,
                      'GeomHoriz': 12.0, 'GeomVDrop': 40.0, 'bZone': True, 'BreathOn': 0.8, 'BreathNorm': 0.2,
                      'bHeartZone': STATE['T'] > 12, 'BeatCount': 3, 'CycleScores': [0.8, 0.7] if STATE['T'] > 60 else [],
                      'Mode': 2, 'ColorTo': {'r': 0.35, 'g': 0.7, 'b': 1, 'a': 1},
                      'OverrideMaterials': [{'refPath': '/Engine/Transient.MID_X'}],
                      'StaticMesh': {'refPath': '/Game/x/SM.SM'}, 'SkeletalMeshAsset': {'refPath': '/Game/x/SK.SK'},
                      'NoTrace': False, 'PivotDepth': 0.608}.get(k, 0)
        return {'returnValue': json.dumps(out)}
    if tool in ('get_components',):
        a = p['actor']['refPath']
        return {'returnValue': [{'refPath': a + '.MotionControllerRightGrip'}, {'refPath': a + '.Camera'}, {'refPath': a + '.Body'}]}
    if tool == 'get_root_component': return {'returnValue': {'refPath': p['actor']['refPath'] + '.Root'}}
    if tool == 'get_actor_transform':
        return {'returnValue': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}}
    if tool == 'exists': return {'returnValue': True}
    if tool == 'read_file': return {'returnValue': STATE['file']}
    if tool == 'get_vector_parameter': return {'returnValue': {'r': 0.35, 'g': 0.7, 'b': 1, 'a': 1}}
    if tool in ('find_assets',): return {'returnValue': [{'refPath': '/SC_Draw/Blueprints/' + p['name'] + '.' + p['name']}] if STATE.get('ps') else []}
    if tool == 'get_default_object': return {'returnValue': {'refPath': '/x/BP.Default__BP_C'}}
    if tool == 'get_parent_component': return {'returnValue': {'refPath': '/x/BP.Default__BP_C.Root'}}
    if tool == 'get_current_level': return {'returnValue': STATE['nivel']}
    if tool == 'list_properties': return {'returnValue': [{'name': 'HudScale'}, {'name': 'HudCurve'}, {'name': 'RedrawTime'}, {'name': 'RootComponent'}]}
    if tool == 'write_file': STATE['file'] = p['content']; return {'returnValue': True}
    if tool == 'get_tags': return {'returnValue': ['TOUR']}
    if tool == 'get_label': return {'returnValue': 'HUD'}
    if tool == 'add_to_scene_from_asset': return {'returnValue': [{'refPath': '/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.' + p['name']}]}
    if tool == 'IsPIERunning': return {'returnValue': False}
    if tool == 'list_graphs': return {'returnValue': [{'refPath': '/x.BP:EventGraph'}, {'refPath': '/x.BP:ApplyHudCurve'}, {'refPath': '/x.BP:FinalLook'}]}
    if tool == 'list_variables': return {'returnValue': [{'name': 'QCtrlR', 'type': 'BP_QuestCtrl_SC_C'}]}
    if tool == 'read_graph_dsl': return {'returnValue': '(fn X ())'}
    if tool == 'find_node_types':
        f = p['type_id_filter']
        if f.startswith('Get') and STATE.get('ps'): return {'returnValue': [{'type_id': 'Variables|Estado|' + f}]}
        return {'returnValue': [{'type_id': 'Rendering|Material|' + f}, {'type_id': 'Class|MaterialInstanceDynamic|' + f}, {'type_id': 'Utilities|Casting|' + f}]}
    if tool == 'find_nodes': return {'returnValue': [{'refPath': '/x.BP:EventGraph.K2Node_' + str(k)} for k in range(10)]}
    if tool in ('add_event', 'create_node'): return {'returnValue': {'refPath': '/x.BP:EventGraph.K2Node_' + str(len(CALLS))}}
    if tool == 'get_node_infos':
        ns = p['nodes'] if isinstance(p['nodes'], list) else [p['nodes']]
        tipos = ['Class|BPCTBToolNC|Setup', 'AddEvent|EventMountPalette', 'AddEvent|EventFinalLook', 'AddEvent|EventNormalLook', '|V7Final', '|V7Normal', '|Parent:Tick', '|Parent:ConstructionScript', '|V7HudApply', '|V7FxApply', 'AddEvent|EventTick', '|Parent:BeginPlay']
        return {'returnValue': [{'node': n, 'type_id': STATE.get('tipo_forzado') or tipos[i % len(tipos)], 'position': {'x': 100 * i, 'y': 0},
                                 'input_pins': [{'name': 'execute', 'type_id': 'Exec', 'pin_id': 'i1', 'connected_pins': []}, {'name': 'bL', 'type_id': 'bool', 'pin_id': 'i2', 'connected_pins': []},
                                                {'name': 'self', 'type_id': 'obj', 'pin_id': 'i3', 'connected_pins': []}, {'name': 'On', 'type_id': 'bool', 'pin_id': 'i4', 'connected_pins': []}],
                                 'output_pins': [{'name': 'then', 'type_id': 'Exec', 'pin_id': 'o1', 'connected_pins': []}, {'name': 'bL', 'type_id': 'bool', 'pin_id': 'o2', 'connected_pins': []},
                                                 {'name': 'On', 'type_id': 'bool', 'pin_id': 'o4', 'connected_pins': []}, {'name': 'Output_Get', 'type_id': 'obj', 'pin_id': 'o5', 'connected_pins': []}]} for i, n in enumerate(ns)]}
    return {'returnValue': True}

def main():
    path = sys.argv[1]
    src = open(path, encoding='utf-8').read()
    for a in sys.argv[2:]:
        if a.startswith('@nivel='): STATE['nivel'] = a[7:]; continue
        if a == '@ps': STATE['ps'] = True; continue
        if a.startswith('@file='): STATE['file'] = open(a[6:], encoding='utf-8').read(); continue
        k, v = a.split('=', 1)
        src = re.sub(r'(?m)^' + re.escape(k) + r'\s*=.*$', k + ' = ' + v, src, count=1)
    g = {'__name__': 'seco', 'execute_tool': lambda n, p: strictify(sim(n, p))}
    exec(compile(src, path, 'exec'), g)
    r = g['run']()
    print(json.dumps(r, default=str)[:900])
    print('llamadas:', len(CALLS), '| errores del script:', r.get('err') if isinstance(r, dict) else None)

main()
