# tk42_aplicar.py (MEC 01:40) · TK-42 modo goma en el lab. NO termina con result=run(). Neutro abierto, sin PIE, < 50 s por fase.
#  'estructura': variables bModoGoma (bool) y BrushAntes (int); componentes OrbR/OrbL (SM_Mando2Perla_SC x1,6, MI_OrbGoma_SC de MAT,
#                hijos de Punta/PuntaL, ocultos al empezar); compila; resuelve el id del getter/setter de bModoGoma (los bool pierden la 'b'
#                en el id, visto con bShowInkArc) -> out/tk42_ids.json; vacia y escribe PerlaTinte; compila.
#  'paleta'    : vacia y escribe Paleta con los ids resueltos; compila; guarda BP_ObjetosLab_SC (mirar el log del compile).
import json, time
FASE = 'estructura'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LBP = '/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
B = {'refPath': LBP}
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
PERLA = '/Game/SoulCharger/ObraV7/Modelos/MandoV2/SM_Mando2Perla_SC.SM_Mando2Perla_SC'
MI_ORB = '/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_OrbGoma_SC.MI_OrbGoma_SC'
MI_PLACEHOLDER = '/SC_Draw/Materials/MI_TB_Tip.MI_TB_Tip'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:250]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def escribir(n, code):
    G = {'refPath': LBP + ':' + n}
    ok, ns = T(BT + 'find_nodes', {'graph': G, 'title': ''})
    for nd in (ns or []): T(BT + 'delete_node', {'node': nd})
    ok, d = T(BT + 'read_graph_dsl', {'graph': G})
    if str(d).count('(') > 3: return 'ya tiene nodos'
    return T(BT + 'write_graph_dsl', {'graph': G, 'code': code})[0]
def sustituir(code, I):
    return code.replace('Variables|Default|GetbModoGoma', I['get']).replace('Variables|Default|SetbModoGoma', I['set'])
def estructura():
    out = {}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    if '"bModoGoma"' not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': 'bModoGoma', 'type_name': 'bool'})
    if '"BrushAntes"' not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': 'BrushAntes', 'type_name': 'int'})
    ok, ex = T(AS + 'exists', {'path': MI_ORB.split('.')[0]})
    mat = MI_ORB if ex else MI_PLACEHOLDER; out['material_orb'] = mat.split('/')[-1]
    ok, cdo = T(BT + 'get_default_object', {'blueprint': B}); CDO = rp(cdo)
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': CDO}})
    ya = {rp(c).split(':')[-1].replace('_GEN_VARIABLE', ''): rp(c) for c in (cs or [])}
    for orb, padre in (('OrbR', 'Punta'), ('OrbL', 'PuntaL')):
        if orb in ya or padre not in ya: out[orb] = 'ya' if orb in ya else 'sin ' + padre; continue
        ok, c = T(AC + 'add_component', {'owner': {'refPath': CDO}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': orb})
        if not ok: out[orb] = 'fallo'; continue
        c = rp(c); T(AC + 'set_parent_component', {'component': {'refPath': c}, 'parent': {'refPath': ya[padre]}})
        T(OT + 'set_properties', {'instance': {'refPath': c}, 'values': json.dumps({'staticMesh': {'refPath': PERLA}, 'overrideMaterials': [{'refPath': mat}],
                                  'relativeScale3D': '(X=1.600000,Y=1.600000,Z=1.600000)', 'castShadow': False, 'bVisible': False})})
        out[orb] = T(AC + 'get_parent_component', {'component': {'refPath': c}})[0]
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, c = T(BT + 'find_node_types', {'graph': {'refPath': LBP + ':PerlaTinte'}, 'type_id_filter': 'ModoGoma', 'context_pins': []})
    tids = [tid(x) for x in (c if isinstance(c, list) else [])]
    I = {'get': ([x for x in tids if '|Get' in x] or [None])[0], 'set': ([x for x in tids if '|Set' in x] or [None])[0]}
    out['ids'] = I
    if not (I['get'] and I['set']): out['err'] = 'id de bModoGoma sin resolver'; return out
    T(AS + 'write_file', {'file_path': O + 'tk42_ids.json', 'content': json.dumps(I)})
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk42_dsl.json'}); D = {n: c for n, c, _ in json.loads(s)['funcs']}
    out['PerlaTinte'] = escribir('PerlaTinte', sustituir(D['PerlaTinte'], I))
    T(BT + 'compile_blueprint', {'blueprint': B})
    return out
def paleta():
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk42_ids.json'}); I = json.loads(s)
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk42_dsl.json'}); D = {n: c for n, c, _ in json.loads(s)['funcs']}
    out = {'Paleta': escribir('Paleta', sustituir(D['Paleta'], I))}
    T(BT + 'compile_blueprint', {'blueprint': B})
    out['saved'] = T(AS + 'save_assets', {'asset_paths': ['/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC']})[0]
    return out
def run():
    return plano(_run())
def _run():
    t0 = time.time()
    try:
        ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
        r = {'estructura': estructura, 'paleta': paleta}.get(FASE, lambda: {'err': 'FASE'})()
        r['fase'] = FASE; r['seg'] = round(time.time() - t0, 1); r['log'] = LOG[:6]
        return r
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
