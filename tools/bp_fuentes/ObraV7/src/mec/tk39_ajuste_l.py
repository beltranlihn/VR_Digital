# tk39_ajuste_l.py (MEC 01:00) · TK-39: aplicar fase 8 (correccion por mano en mando L y sensor L + PrintString LAB GRIP).
# NO termina con result=run(). Neutro abierto (cambio de BP), sin PIE. Una fase por corrida, < 45 s.
#  'ids'     : resuelve <ROT2STR>, <APPEND>, <GETWROT> con find_node_types (en el grafo GripPrint, que crea si falta) -> out/tk39_ids_f8.json.
#  'poses'   : vacia y reescribe PoseDe1 y PoseDe3 (out/tk39_dsl_f8.json); compila.
#  'print'   : variable GripT; escribe GripPrint con los ids resueltos; la engancha en el EventGraph DESPUES de |PerlaTinte; compila; guarda
#              BP_ObjetosLab_SC si el enganche quedo. (Mirar el log del compile: no avisa por aqui.)
import json, time
FASE = 'ids'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LBP = '/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
B = {'refPath': LBP}
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
BUSCAR = {'<ROT2STR>': ['ToString(Rotator)', 'Conv_RotatorToString', 'RotatorToString'], '<APPEND>': ['String|Append', 'Append'],
          '<GETWROT>': ['GetWorldRotation']}
PREFIERE = {'<ROT2STR>': 'Rotator', '<APPEND>': 'String|Append', '<GETWROT>': 'Transformation|GetWorldRotation'}
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:250]); return False, None
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def grafo(n):
    ok, gl = T(BT + 'list_graphs', {'blueprint': B})
    if (':' + n + '"') not in json.dumps(gl): T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': n})
def ids():
    grafo('GripPrint')
    out, elegidos = {}, {}
    for marca, filtros in BUSCAR.items():
        todos = []
        for f in filtros:
            ok, c = T(BT + 'find_node_types', {'graph': {'refPath': LBP + ':GripPrint'}, 'type_id_filter': f, 'context_pins': []})
            todos += [tid(x) for x in (c if isinstance(c, list) else [])]
        out[marca] = todos[:8]
        pref = [x for x in todos if PREFIERE[marca] in x]
        elegidos[marca] = (pref or todos or [None])[0]
    out['elegidos'] = elegidos
    T(AS + 'write_file', {'file_path': O + 'tk39_ids_f8.json', 'content': json.dumps(elegidos)})
    return out
def escribir(n, code, vaciar):
    G = {'refPath': LBP + ':' + n}
    if vaciar:
        ok, ns = T(BT + 'find_nodes', {'graph': G, 'title': ''})
        for nd in (ns or []): T(BT + 'delete_node', {'node': nd})
    ok, d = T(BT + 'read_graph_dsl', {'graph': G})
    if str(d).count('(') > 3: return 'ya tiene nodos'
    return T(BT + 'write_graph_dsl', {'graph': G, 'code': code})[0]
def poses():
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk39_dsl_f8.json'}); D = {n: c for n, c, _ in json.loads(s)['funcs']}
    out = {n: escribir(n, D[n], True) for n in ('PoseDe1', 'PoseDe3')}
    T(BT + 'compile_blueprint', {'blueprint': B})
    return out
def imprimir():
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk39_ids_f8.json'}); I = json.loads(s)
    if not all(I.values()): return {'err': 'ids sin resolver', 'ids': I}
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk39_dsl_f8.json'}); D = {n: c for n, c, _ in json.loads(s)['funcs']}
    code = D['GripPrint']
    for k, v in I.items(): code = code.replace(k, v)
    ok, vs = T(BT + 'list_variables', {'blueprint': B})
    if '"GripT"' not in json.dumps(vs): T(BT + 'add_variable', {'blueprint': B, 'name': 'GripT', 'type_name': 'float'})
    grafo('GripPrint'); T(BT + 'compile_blueprint', {'blueprint': B})
    out = {'GripPrint': escribir('GripPrint', code, False)}
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': LBP + ':EventGraph'}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf or []
    if any(i['type_id'] in ('|GripPrint', 'CallFunction|GripPrint') for i in inf): out['enganche'] = 'ya'
    else:
        p = [i for i in inf if i['type_id'] == '|PerlaTinte']
        if not p: out['enganche'] = 'sin |PerlaTinte'
        else:
            p = p[0]; eo = [q for q in p['output_pins'] if q['type_id'] == 'Exec'][0]
            ok, cn = T(BT + 'create_node', {'graph': {'refPath': LBP + ':EventGraph'}, 'type_id': 'CallFunction|GripPrint', 'pos': {'x': p['position']['x'] + 400, 'y': p['position']['y']}})
            ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
            out['enganche'] = T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]
    T(BT + 'compile_blueprint', {'blueprint': B})
    if out['enganche'] in ('ya', True) and out['GripPrint'] in (True, 'ya tiene nodos'):
        out['saved'] = T(AS + 'save_assets', {'asset_paths': ['/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC']})[0]
    return out
def run():
    return plano(_run())
def _run():
    t0 = time.time()
    try:
        ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
        r = {'ids': ids, 'poses': poses, 'print': imprimir}.get(FASE, lambda: {'err': 'FASE'})()
        r['fase'] = FASE; r['seg'] = round(time.time() - t0, 1); r['log'] = LOG[:6]
        return r
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
