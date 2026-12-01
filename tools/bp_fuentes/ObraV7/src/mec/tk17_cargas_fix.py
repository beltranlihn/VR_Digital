# tk17_cargas_fix.py (MEC, 2026-11-23 12:40) · correccion CANDIDATA del contenedor de 5 cargas en BP_ChargeFxV7_SC.
# Problema (TK-17b, PIE 62): FinalLook/NormalLook cambian el material de Ring -> MID nuevo -> se pierden Charge_* anteriores
# (queda solo la ultima carga). Se aplica SOLO si QA confirma que en la Obra el anillo grande muestra las 5.
# Arreglo: V7Guardar (lee las 5 Charge_* del MID actual de Ring a 5 variables) ANTES de V7Final/V7Normal, y V7Reponer (las
# vuelve a escribir con SetScalarParameterValueOnMaterials) DESPUES. Cirugia en EventFinalLook / EventNormalLook:
#   Event -> V7Guardar -> V7Final|V7Normal -> V7Reponer.  Los grafos V7Final/V7Normal no se tocan.
# FASE 'sondear': solo lectura; devuelve los type_id reales del getter de MID y del cast (no escribe nada). OJO: el
#   'Rendering|Material|GetScalarParameterValue' es el de la MPC (gotcha 338): elegir el de MaterialInstanceDynamic.
#   Si el sondeo no lo muestra con nombre propio, poner GET_FORZADO con el type_id correcto y correr 'aplicar'.
# FASE 'aplicar' : idempotente (no duplica variables, funciones ni nodos). Con Test_QuestCtrl abierto y sin PIE.
# Despues: PIE DebugStart 62 -> ScalarParameterValues del MID de Ring del contenedor = las 5 en 1 (lector de pie_tk17b_res62c).
import json
FASE = 'sondear'
GET_FORZADO = ''
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
FBP = '/Game/SoulCharger/ObraV7/Blueprints/BP_ChargeFxV7_SC.BP_ChargeFxV7_SC'
ETAPAS = ['Entering', 'Recognizing', 'Loving', 'Attracting', 'Surrounding']
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def sondear():
    G = {'refPath': FBP + ':V7FxApply'}
    r = {}
    for f in ('GetScalarParameterValue', 'CastToMaterialInstanceDynamic', 'GetMaterial'):
        ok, c = T(BT + 'find_node_types', {'graph': G, 'type_id_filter': f, 'context_pins': []})
        r[f] = [tid(x) for x in (c or [])][:8]
    return r
def elegir(r):
    g = [x for x in r['GetScalarParameterValue'] if 'MaterialInstanceDynamic' in x or 'K2_' in x or 'Dynamic' in x]
    if not g:
        g = [x for x in r['GetScalarParameterValue'] if 'Collection' not in x and x != 'Rendering|Material|GetScalarParameterValue']
    c = [x for x in r['CastToMaterialInstanceDynamic'] if x.startswith('Utilities|Casting|')] or r['CastToMaterialInstanceDynamic']
    m = [x for x in r['GetMaterial'] if x.endswith('|GetMaterial')] or r['GetMaterial']
    return (g[0] if g else None), (c[0] if c else None), (m[0] if m else None)
def cuerpos(GET, CAST, GMAT):
    mid = '(' + CAST + ' (' + GMAT + ' (Variables|Default|GetRing) 0))'
    g = '(fn V7Guardar ()\n  (bind _mid ' + mid + ')\n  (Utilities|IsValid _mid\n    (:"Is Valid"'
    for e in ETAPAS:
        g += '\n      (Variables|Default|SetV7C' + e + ' (' + GET + ' _mid "Charge_' + e + '"))'
    g += ')))'
    rr = '(fn V7Reponer ()'
    for e in ETAPAS:
        rr += '\n  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetRing) "Charge_' + e + '" (Variables|Default|GetV7C' + e + '))'
    rr += ')'
    return g, rr
def infos(g):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': FBP + ':' + g}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); return inf or []
def pin(lst, tipo='Exec'): return [q for q in lst if q['type_id'] == tipo]
def insertar(ev, fn):
    # Event -> V7Guardar -> fn -> V7Reponer. Idempotente: si ya hay V7Guardar en el grafo, no hace nada.
    inf = infos('EventGraph')
    e =[i for i in inf if i['type_id'] == 'AddEvent|' + ev]
    f = [i for i in inf if i['type_id'] in ('|' + fn, 'CallFunction|' + fn)]
    if not e or not f: return 'falta ' + ev + '/' + fn
    e, f = e[0], f[0]
    eo = pin(e['output_pins'])[0]
    ya = [c for c in (eo.get('connected_pins') or []) if 'V7Guardar' in json.dumps(c)]
    if ya: return 'ya'
    x, y = f['position']['x'], f['position']['y']
    ok, gn = T(BT + 'create_node', {'graph': {'refPath': FBP + ':EventGraph'}, 'type_id': 'CallFunction|V7Guardar', 'pos': {'x': x - 250, 'y': y + 120}})
    ok, rn = T(BT + 'create_node', {'graph': {'refPath': FBP + ':EventGraph'}, 'type_id': 'CallFunction|V7Reponer', 'pos': {'x': x + 300, 'y': y}})
    ok, gi = T(BT + 'get_node_infos', {'nodes': [gn]}); gi = gi[0]
    ok, ri = T(BT + 'get_node_infos', {'nodes': [rn]}); ri = ri[0]
    w = []
    # la SALIDA exec es de enlace unico: conectar Event.then -> Guardar reemplaza Event.then -> fn
    w.append(T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': pin(gi['input_pins'])[0]['pin_id']})[0])
    w.append(T(BT + 'connect_pins', {'output_pin': pin(gi['output_pins'])[0]['pin_id'], 'input_pin': pin(f['input_pins'])[0]['pin_id']})[0])
    w.append(T(BT + 'connect_pins', {'output_pin': pin(f['output_pins'])[0]['pin_id'], 'input_pin': pin(ri['input_pins'])[0]['pin_id']})[0])
    return w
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
    ok, cur = T(SC + 'get_current_level', {})
    ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
    r = sondear()
    GET, CAST, GMAT = elegir(r)
    if GET_FORZADO: GET = GET_FORZADO
    out = {'fase': FASE, 'candidatos': r, 'elegidos': [GET, CAST, GMAT]}
    if FASE == 'sondear' or not (GET and CAST and GMAT):
        out['log'] = LOG[:6]; return out
    B = {'refPath': FBP}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    for e in ETAPAS:
        if ('V7C' + e) not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': 'V7C' + e, 'type_name': 'float'})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for fn in ('V7Guardar', 'V7Reponer'):
        if (':' + fn + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': fn})
    T(BT + 'compile_blueprint', {'blueprint': B})
    g, rr = cuerpos(GET, CAST, GMAT)
    for fn, code in (('V7Guardar', g), ('V7Reponer', rr)):
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': FBP + ':' + fn}})
        if str(d).count('(') > 2: out[fn] = 'ya'; continue
        ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': FBP + ':' + fn}, 'code': code}); out[fn] = ok
        if not ok: out['code'] = code[:500]; out['log'] = LOG[:6]; return out
    T(BT + 'compile_blueprint', {'blueprint': B})
    out['final'] = insertar('EventFinalLook', 'V7Final')
    out['normal'] = insertar('EventNormalLook', 'V7Normal')
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': FBP + ':EventGraph'}}); out['eventgraph'] = str(eg)[:700]
    if out['compile_0'] and 'V7Guardar' in str(eg) and 'V7Reponer' in str(eg):
        out['saved'] = T(AS + 'save_assets', {'asset_paths': ['/Game/SoulCharger/ObraV7/Blueprints/BP_ChargeFxV7_SC']})[0]
    out['log'] = LOG[:8]
    return out
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
