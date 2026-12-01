# APLICADO 23-11 ~22:05 con Test_V7Objetos abierto (regla de Beltran: manda sobre gotcha 402; 22 actores antes y despues),
# con los hapticos por mano (ScanHapR/ScanHapL) agregados; las corridas reales fueron inline con el mismo contenido.
# tk45_escaneo_aplicar.py (MEC 22:05) · TK-45: aplica el ciclo de escaneo (out/tk45_dsl.json, de tk45_escaneo_gen.py) a
# BP_ScanPlatVisor_SC. NO SE CORRE hasta que Beltran lo pida (orden del director 21:50). NO termina con result=run().
# Reglas: una FASE por corrida (< 60 s), sin PIE; cada execute_tool_script puede correr DOS veces (TK-44): todas las fases son
# idempotentes (crear solo si falta; escribir solo si el grafo esta vacio; vaciar y escribir en llamadas separadas).
# 🔴 El BP ya esta COLOCADO en Test_V7Objetos: los cambios de ESTRUCTURA (vars, componente, funciones) van con Test_QuestCtrl
#    abierto (gotcha 402); la fase 'estructura' se niega si el nivel abierto no es ese. El cambio de nivel lo decide el director
#    (is_dirty antes de cada load_level; el nivel de Beltran no se cambia sin su permiso).
# Orden: sondear -> estructura -> escribir ScanManos, ScanEstado, ScanAros, ScanMat, ScanTick (una por corrida, en ese orden: las
#        hojas antes que quien las llama) -> vaciar VisorTick -> escribir VisorTick -> cablear.
# FASE 'sondear'   : resuelve <BOUNDS> (GetComponentBounds) y <WXF> (GetWorldTransform) con find_node_types -> out/tk45_ids.json.
# FASE 'estructura': vars (out/tk45_dsl.json), perillas editables + defaults en el CDO, componente Aros (StaticMesh
#                    SM_ScanPlatAros_SC, sin sombra, oculto al inicio), grafos ScanManos, ScanEstado(Dt), ScanAros(Dt), ScanMat,
#                    ScanTick(Dt) vacios; compila; guarda. (El material de Aros, M_ScanPlatAros_SC, lo asigna MAT.)
# FASE 'vaciar'    : borra los nodos de FUNC (solo para VisorTick, que ya existe de TK-44).
# FASE 'escribir'  : escribe FUNC con los marcadores resueltos (<PLAY>, <BOUNDS>, <WXF>) solo si el grafo esta vacio; compila.
# FASE 'cablear'   : EventTick -> VisorTick -> ScanTick(DeltaSeconds); compila; guarda solo si compila limpio.
import json, time
FASE = 'sondear'
FUNC = 'ScanManos'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
N = 'BP_ScanPlatVisor_SC'
HBP = HF + '/' + N + '.' + N
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
AROS = '/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/SM_ScanPlatAros_SC.SM_ScanPlatAros_SC'
PLAY = 'Components|Animation|PlayAnimation'          # verificado en TK-44
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def leer_json(f):
    ok, s = T(AS + 'read_file', {'file_path': O + f})
    try: return json.loads(s) if ok and s else {}
    except BaseException: return {}
def tipos(graph, filtro):
    ok, c = T(BT + 'find_node_types', {'graph': graph, 'type_id_filter': filtro, 'context_pins': []})
    return [x['type_id'] if isinstance(x, dict) and 'type_id' in x else str(x) for x in (c if isinstance(c, list) else [])]
def compilar():
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': {'refPath': HBP}}); return len(LOG) == n0
def run():
    return plano(_run())
def _run():
    t0 = time.time(); out = {'fase': FASE}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(pie).lower() != 'false': return {'err': 'PIE corriendo (o Beltran en VR Preview): no se toca'}
        B = {'refPath': HBP}
        if FASE == 'sondear':
            G = {'refPath': HBP + ':VisorInit'}
            b = [i for i in tipos(G, 'GetComponentBounds') if i.split('|')[-1] == 'GetComponentBounds']
            w = [i for i in tipos(G, 'GetWorldTransform') if i.split('|')[-1] == 'GetWorldTransform']
            out['bounds'] = b; out['wxf'] = w
            if b and w:
                T(AS + 'write_file', {'file_path': O + 'tk45_ids.json', 'content': json.dumps({'BOUNDS': b[0], 'WXF': w[0]})})
                out['guardado'] = 'out/tk45_ids.json'
            # pines de salida de GetComponentBounds (el DSL los toma en orden: Origin, BoxExtent, SphereRadius)
            if b:
                ok, pins = T(BT + 'get_node_type_pins', {'graph': G, 'type_id': b[0]}); out['pins_bounds'] = str(pins)[:500]
        elif FASE == 'estructura':
            ok, cur = T(SC + 'get_current_level', {})
            if str(cur) != NEUTRO: return {'err': 'abrir ' + NEUTRO + ' antes (gotcha 402: el BP esta colocado en ' + str(cur) + ')'}
            D = leer_json('tk45_dsl.json')
            if not D: return {'err': 'falta out/tk45_dsl.json (correr tk45_escaneo_gen.py)'}
            ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
            for n, t in D['vars']:
                if ('"' + n + '"') not in sv and ("'" + n + "'") not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': t})
            ok, cdo = T(BT + 'get_default_object', {'blueprint': B}); C = rp(cdo)
            ok, cs = T(AC + 'get_components', {'actor': {'refPath': C}})
            if not any(rp(c).split(':')[-1].startswith('Aros') for c in (cs or [])):
                out['aros'] = T(AC + 'add_component', {'owner': {'refPath': C}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': 'Aros'})[0]
            ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
            for f in ('ScanManos', 'ScanEstado', 'ScanAros', 'ScanMat', 'ScanTick'):
                if (':' + f + '"') not in sg and (':' + f + "'") not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
            compilar()
            for f in ('ScanEstado', 'ScanAros', 'ScanTick'):
                ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': HBP + ':' + f}})
                if '(Dt' not in str(d) and ' Dt)' not in str(d):
                    T(BT + 'add_function_param', {'graph': {'refPath': HBP + ':' + f}, 'param_name': 'Dt', 'param_type': 'float', 'input_param': True})
            for v in D['editables']:
                T(BT + 'set_variable_instance_editable', {'blueprint': B, 'variable_name': v, 'instance_editable': True})
            compilar()
            ok, cdo = T(BT + 'get_default_object', {'blueprint': B}); C = rp(cdo)
            for k, v in D['defaults'].items():
                T(OT + 'set_properties', {'instance': {'refPath': C}, 'values': json.dumps({k: v})})
            ok, cs = T(AC + 'get_components', {'actor': {'refPath': C}})
            ac = [rp(c) for c in (cs or []) if rp(c).split(':')[-1].startswith('Aros')]
            if ac:   # una propiedad por llamada: un error de set_properties corta el script entero (TK-44, CollisionProfileName)
                for vals in ({'staticMesh': {'refPath': AROS}}, {'castShadow': False}, {'bVisible': False}):
                    T(OT + 'set_properties', {'instance': {'refPath': ac[0]}, 'values': json.dumps(vals)})
                out['aros_props'] = T(OT + 'get_properties', {'instance': {'refPath': ac[0]}, 'properties': ['staticMesh', 'castShadow', 'bVisible']})[1]
            out['cdo'] = T(OT + 'get_properties', {'instance': {'refPath': C}, 'properties': list(D['defaults'].keys())})[1]
            out['compile_limpio'] = compilar()
            if out['compile_limpio']: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/' + N]})[0]
        elif FASE == 'vaciar':
            if FUNC != 'VisorTick': return {'err': 'vaciar solo VisorTick (las demas nacen vacias)'}
            G = {'refPath': HBP + ':' + FUNC}
            ok, ns = T(BT + 'find_nodes', {'graph': G, 'title': ''}); k = 0
            for nd in (ns or []):
                if T(BT + 'delete_node', {'node': nd})[0]: k += 1
            out['borrados'] = k
            out['queda'] = str(T(BT + 'read_graph_dsl', {'graph': G})[1])[:200]
        elif FASE == 'escribir':
            D = leer_json('tk45_dsl.json'); ids = leer_json('tk45_ids.json')
            if not ids.get('BOUNDS') or not ids.get('WXF'): return {'err': 'falta out/tk45_ids.json (fase sondear)'}
            code = [f[1] for f in D.get('funcs', []) if f[0] == FUNC]
            if not code: return {'err': 'sin DSL para ' + FUNC}
            code = code[0].replace('<PLAY>', PLAY).replace('<BOUNDS>', ids['BOUNDS']).replace('<WXF>', ids['WXF'])
            G = {'refPath': HBP + ':' + FUNC}
            ok, d = T(BT + 'read_graph_dsl', {'graph': G})
            if str(d).count('(') > 3: return {'estado': FUNC + ' ya tiene nodos: no se escribe (VisorTick: fase vaciar antes)', 'dsl': str(d)[:300]}
            ok, _ = T(BT + 'write_graph_dsl', {'graph': G, 'code': code}); out[FUNC] = ok
            if not ok: out['code'] = code[:600]
            out['compile_limpio'] = compilar()
            out['leido'] = str(T(BT + 'read_graph_dsl', {'graph': G})[1])[:600]
        elif FASE == 'cablear':
            G = {'refPath': HBP + ':EventGraph'}
            ok, ns = T(BT + 'find_nodes', {'graph': G, 'title': ''})
            ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf if isinstance(inf, list) else []
            if any(x['type_id'] in ('|ScanTick', 'CallFunction|ScanTick') for x in inf): out['wire'] = 'ya'
            else:
                ev = [x for x in inf if x['type_id'] == 'AddEvent|EventTick']
                vt = [x for x in inf if x['type_id'] in ('|VisorTick', 'CallFunction|VisorTick')]
                if not ev or not vt: return {'err': 'falta EventTick o VisorTick en el EventGraph'}
                ei, vi = ev[0], vt[0]
                vo = [q for q in vi['output_pins'] if q['type_id'] == 'Exec']
                if vo and vo[0].get('connected_pins'): return {'err': 'la salida de VisorTick ya esta conectada'}
                ok, cn = T(BT + 'create_node', {'graph': G, 'type_id': 'CallFunction|ScanTick', 'pos': {'x': vi['position']['x'] + 300, 'y': vi['position']['y']}})
                ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
                r = [T(BT + 'connect_pins', {'output_pin': vo[0]['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
                so = [q for q in ei['output_pins'] if q['name'] == 'DeltaSeconds']; ti = [q for q in ci['input_pins'] if q['name'] == 'Dt']
                r.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin Dt')
                out['wire'] = r
            out['eg'] = str(T(BT + 'read_graph_dsl', {'graph': G})[1])[:500]
            out['compile_limpio'] = compilar()
            if out['compile_limpio']: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/' + N]})[0]
        out['seg'] = round(time.time() - t0, 1); out['log'] = LOG[:6]
        return out
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
