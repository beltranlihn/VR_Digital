# seco.py (INT): prueba en seco de los scripts de execute_tool_script, sin editor. Simula execute_tool con respuestas plausibles
# (y un modo "todo falla") y corre run(): el script tiene que devolver un dict y no levantar. No prueba Unreal: prueba el Python.
# Uso: python seco.py <script.py> [...]
import json, sys, os, types
SRC_TXT = {}


def fake_factory(modo):
    def execute_tool(name, payload):
        p = json.loads(payload)
        t = name.split('.')[-1]
        if modo == 'falla':
            raise RuntimeError('simulado: ' + t)
        if t == 'get_current_level':
            return {'returnValue': '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl' if 'QC' in modo else (
                '/Game/SoulCharger/ObraV7/Maps/V7_Hall' if 'HALL' in modo else '/Game/SoulCharger/ObraV7/L_SoulCharger_V7')}
        if t == 'IsPIERunning':
            return {'returnValue': False}
        if t == 'exists':
            return {'returnValue': True}
        if t == 'read_file':
            f = p['file_path']
            return {'returnValue': open(f, encoding='utf-8').read() if os.path.exists(f) else '(fn X ())'}
        if t in ('list_variables', 'list_graphs', 'get_components', 'find_nodes'):
            return {'returnValue': []}
        if t == 'find_actors':
            return {'returnValue': [{'refPath': '/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.StaticMeshActor_3'},
                                    {'refPath': '/Game/SoulCharger/ObraV7/UEDPIE_0_L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'}]}
        if t == 'get_properties':
            props = p.get('properties', [])
            d = {}
            for k in props:
                d[k] = {'overrideMaterials': [{'refPath': '/Game/X/MI_CreditStar_2.MI_CreditStar_2'}]}.get(k, 20.0 if k == 'TourT' else -1)
                if k == 'overrideMaterials':
                    d[k] = [{'refPath': '/Game/X/MI_CreditStar_2.MI_CreditStar_2'}]
            return {'returnValue': json.dumps(d)}
        if t == 'read_graph_dsl':
            return {'returnValue': '(fn X ()\n  (CallFunction|V7Panel))'}
        if t == 'get_root_component':
            return {'returnValue': {'refPath': '/Game/X.X:PersistentLevel.A.DefaultSceneRoot'}}
        if t in ('add_to_scene_from_asset', 'add_component', 'create', 'add_function_graph'):
            return {'returnValue': {'refPath': '/Game/X.X:PersistentLevel.Nuevo'}}
        return {'returnValue': True}
    return execute_tool


def correr(path):
    src = open(path, encoding='utf-8').read()
    res = {}
    for modo in ['QC', 'HALL', 'PERSIST', 'falla']:
        g = {'__name__': 'seco'}
        g['execute_tool'] = fake_factory(modo)
        try:
            exec(compile(src, path, 'exec'), g)
            r = g['run']()
            res[modo] = 'dict' if isinstance(r, dict) else 'NO DICT: ' + type(r).__name__
        except BaseException as e:
            res[modo] = 'LEVANTA: ' + repr(e)[:160]
    return res


if __name__ == '__main__':
    bad = 0
    for f in sys.argv[1:]:
        r = correr(f)
        okk = all(v == 'dict' for v in r.values())
        bad += 0 if okk else 1
        print(('OK   ' if okk else 'FALLA') + ' ' + os.path.basename(f) + ' ' + json.dumps(r))
    sys.exit(1 if bad else 0)
