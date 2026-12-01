# tk38_crear_desde_json.py (MEC 16:00) · TK-38 'crear' en el editor: lee out/tk38_dsl.json (generado por tk38_gen_json.py) y arma
# BP_ObjetosLab_SC. Idempotente; corta a los 45 s (volver a correr: sigue donde quedo). NO termina con result=run().
import json, time
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
LBP = HF + '/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def plano(d):
    # regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples; lo demas va como texto JSON
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def run():
  return plano(_run())
def _run():
  T0[0] = time.time()
  try:
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk38_dsl.json'}); D = json.loads(s)
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_ObjetosLab_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_ObjetosLab_SC', 'asset_type': {'refPath': '/Script/Engine.Actor'}})[0]
    B = {'refPath': LBP}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    nv = 0
    for n, t in D['vars']:
        if ('"' + n + '"') in sv: continue
        if t == 'Transform': T(BT + 'add_struct_variable', {'blueprint': B, 'name': n, 'struct_type': '/Script/CoreUObject.Transform'})
        elif t == 'Vector': T(BT + 'add_struct_variable', {'blueprint': B, 'name': n, 'struct_type': '/Script/CoreUObject.Vector'})
        elif t == 'String': T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': 'string'})
        else: T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': t})
        nv += 1
    for n, c in D['objs']:
        if ('"' + n + '"') not in sv: T(BT + 'add_object_variable', {'blueprint': B, 'name': n, 'object_class': c}); nv += 1
    out['vars_nuevas'] = nv
    T(BT + 'compile_blueprint', {'blueprint': B})
    if nv:
        for n in D['ie']: T(BT + 'set_variable_instance_editable', {'blueprint': B, 'variable_name': n, 'instance_editable': True})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for n, code, ps in D['funcs']:
        if (':' + n + '"') not in sg:
            T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': n})
            for p, t in ps: T(BT + 'add_function_param', {'graph': {'refPath': LBP + ':' + n}, 'param_name': p, 'param_type': t, 'input_param': True})
    T(BT + 'compile_blueprint', {'blueprint': B})
    orden = sorted(D['funcs'], key=lambda x: 0 if x[0][:4] == 'Pose' else 2 if x[0] in ('LabInit', 'LabTick') else 1)
    escritas = []
    for n, code, _ in orden:
        if time.time() - T0[0] > 45: out['corte'] = n; out['escritas'] = escritas; out['log'] = LOG[:4]; return out
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': LBP + ':' + n}})
        if str(d).count('(') > 3: continue
        ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': LBP + ':' + n}, 'code': code})
        if not ok: out['falla'] = n; out['escritas'] = escritas; out['log'] = LOG[:4]; return out
        escritas.append(n)
    out['escritas'] = escritas
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': LBP + ':EventGraph'}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf if isinstance(inf, list) else []
    w = {}
    for ev, fn in (('AddEvent|EventBeginPlay', 'LabInit'), ('AddEvent|EventTick', 'LabTick')):
        if any(x['type_id'] in ('|' + fn, 'CallFunction|' + fn) for x in inf): w[fn] = 'ya'; continue
        e = [x for x in inf if x['type_id'] == ev]
        if e: ei = e[0]
        else:
            ok, en = T(BT + 'add_event', {'blueprint': B, 'event_name': ev.split('|')[-1].replace('Event', '', 1)})
            ok, ei = T(BT + 'get_node_infos', {'nodes': [en]}); ei = ei[0] if isinstance(ei, list) and ei else None
            if not ei: w[fn] = 'sin ' + ev; continue
        eo = [q for q in ei['output_pins'] if q['type_id'] == 'Exec'][0]
        ok, cn = T(BT + 'create_node', {'graph': {'refPath': LBP + ':EventGraph'}, 'type_id': 'CallFunction|' + fn, 'pos': {'x': ei['position']['x'] + 300, 'y': ei['position']['y']}})
        ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
        r = [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
        if fn == 'LabTick':
            so = [q for q in ei['output_pins'] if q['name'] == 'DeltaSeconds']; ti = [q for q in ci['input_pins'] if q['name'] == 'Dt']
            r.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin Dt')
        w[fn] = r
    out['wire'] = w
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    ok_w = all(x == 'ya' or (isinstance(x, list) and all(y is True for y in x)) for x in w.values())
    if out['compile_0'] and ok_w: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_ObjetosLab_SC']})[0]
    else: out['no_guardado'] = 'compilado o conexiones'
    out['seg'] = round(time.time() - T0[0], 1); out['log'] = LOG[:6]
    return out
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
