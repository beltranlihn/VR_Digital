# tk44_crear_bp.py (MEC 21:45) · TK-44: BP_ScanPlatVisor_SC (visor del ciclo armado -> quieta -> desarmado -> pausa; sin interaccion).
# NO termina con result=run(). Una FASE por corrida (< 60 s; vaciar y escribir en llamadas separadas). Sin PIE. El BP es NUEVO y no esta
# colocado: no hace falta cambiar de nivel (gotcha 402 es para BPs colocados).
# FASE 'esqueleto' : crea el BP (Actor), vars Fase/TF + AnimArmar/AnimDesarmar (editables), componente Plat (SkeletalMeshComponent),
#                    funciones VisorInit / VisorTick(Dt) vacias; compila; resuelve el id de PlayAnimation -> out/tk44_ids.json; guarda.
# FASE 'escribir'  : escribe FUNC (out/tk44_dsl.json, <PLAY> reemplazado). Solo si el grafo esta vacio (no re-write: duplica).
# FASE 'cablear'   : BeginPlay -> VisorInit, Tick -> VisorTick(DeltaSeconds); compila; guarda solo si compila limpio.
# FASE 'llenar'    : (despues del import) Plat = SK_ScanPlat_SC, material neutro, sin colision ni sombra; AnimArmar/AnimDesarmar = las tomas.
import json, time
FASE = 'esqueleto'
FUNC = 'VisorInit'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
N = 'BP_ScanPlatVisor_SC'
HBP = HF + '/' + N + '.' + N
MD = '/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/'
SKM = MD + 'SK_ScanPlat_SC.SK_ScanPlat_SC'
ARM = MD + 'A_ScanPlat_Armado_SC.A_ScanPlat_Armado_SC'
DES = MD + 'A_ScanPlat_Desarmado_SC.A_ScanPlat_Desarmado_SC'
NEUTRO_MAT = '/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial'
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
def run():
    return plano(_run())
def leer_json(f):
    ok, s = T(AS + 'read_file', {'file_path': O + f})
    try: return json.loads(s) if ok and s else {}
    except BaseException: return {}
def _run():
    t0 = time.time(); out = {'fase': FASE}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie is not False and str(pie).lower() != 'false': return {'err': 'PIE corriendo'}
        B = {'refPath': HBP}
        if FASE == 'esqueleto':
            ok, ex = T(AS + 'exists', {'path': HF + '/' + N})
            if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': N, 'asset_type': {'refPath': '/Script/Engine.Actor'}})[0]
            ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
            for n, t in (('Fase', 'int'), ('TF', 'float')):
                if ('"' + n + '"') not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': t})
            for n in ('AnimArmar', 'AnimDesarmar'):
                if ('"' + n + '"') not in sv: T(BT + 'add_object_variable', {'blueprint': B, 'name': n, 'object_class': '/Script/Engine.AnimSequence'})
            ok, cdo = T(BT + 'get_default_object', {'blueprint': B})
            ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
            if not any('Plat' in rp(c).split('.')[-1] for c in (cs or [])):
                out['comp'] = T(AC + 'add_component', {'owner': {'refPath': rp(cdo)}, 'component_type': {'refPath': '/Script/Engine.SkeletalMeshComponent'}, 'name': 'Plat'})[0]
            ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
            for f in ('VisorInit', 'VisorTick'):
                if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
            T(BT + 'compile_blueprint', {'blueprint': B})
            ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': HBP + ':VisorTick'}})
            if '(Dt' not in str(d) and ' Dt)' not in str(d):
                T(BT + 'add_function_param', {'graph': {'refPath': HBP + ':VisorTick'}, 'param_name': 'Dt', 'param_type': 'float', 'input_param': True})
            for v in ('AnimArmar', 'AnimDesarmar'):
                T(BT + 'set_variable_instance_editable', {'blueprint': B, 'variable_name': v, 'instance_editable': True})
            T(BT + 'compile_blueprint', {'blueprint': B})
            ok, c = T(BT + 'find_node_types', {'graph': {'refPath': HBP + ':VisorInit'}, 'type_id_filter': 'PlayAnimation', 'context_pins': []})
            ids = [x['type_id'] if isinstance(x, dict) and 'type_id' in x else str(x) for x in (c if isinstance(c, list) else [])]
            out['play_cands'] = ids[:8]
            play = [i for i in ids if i.split('|')[-1] == 'PlayAnimation']
            if play:
                T(AS + 'write_file', {'file_path': O + 'tk44_ids.json', 'content': json.dumps({'play': play[0]})}); out['play'] = play[0]
            ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}}); out['comps'] = [rp(x).split('.')[-1] for x in (cs or [])]
            out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/' + N]})[0]
        elif FASE == 'escribir':
            ids = leer_json('tk44_ids.json'); D = leer_json('tk44_dsl.json')
            if not ids.get('play'): return {'err': 'falta el id de PlayAnimation (fase esqueleto)'}
            code = [f[1] for f in D.get('funcs', []) if f[0] == FUNC]
            if not code: return {'err': 'sin DSL para ' + FUNC}
            code = code[0].replace('<PLAY>', ids['play'])
            G = {'refPath': HBP + ':' + FUNC}
            ok, d = T(BT + 'read_graph_dsl', {'graph': G})
            if str(d).count('(') > 3: return {'estado': FUNC + ' ya escrita: no se re-escribe', 'dsl': str(d)[:300]}
            ok, _ = T(BT + 'write_graph_dsl', {'graph': G, 'code': code}); out[FUNC] = ok
            if not ok: out['code'] = code[:600]
            T(BT + 'compile_blueprint', {'blueprint': B})
            ok, d = T(BT + 'read_graph_dsl', {'graph': G}); out['leido'] = str(d)[:900]
        elif FASE == 'cablear':
            G = {'refPath': HBP + ':EventGraph'}
            ok, ns = T(BT + 'find_nodes', {'graph': G, 'title': ''})
            ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf if isinstance(inf, list) else []
            w = {}
            for ev, fn in (('AddEvent|EventBeginPlay', 'VisorInit'), ('AddEvent|EventTick', 'VisorTick')):
                if any(x['type_id'] in ('|' + fn, 'CallFunction|' + fn) for x in inf): w[fn] = 'ya'; continue
                e = [x for x in inf if x['type_id'] == ev]
                if e: ei = e[0]
                else:
                    ok, en = T(BT + 'add_event', {'blueprint': B, 'event_name': ev.split('|')[-1].replace('Event', '', 1)})
                    ok, ei = T(BT + 'get_node_infos', {'nodes': [en]}); ei = ei[0] if isinstance(ei, list) and ei else None
                    if not ei: w[fn] = 'sin ' + ev; continue
                eo = [q for q in ei['output_pins'] if q['type_id'] == 'Exec'][0]
                if eo.get('connected_pins'): w[fn] = 'evento ocupado'; continue
                ok, cn = T(BT + 'create_node', {'graph': G, 'type_id': 'CallFunction|' + fn, 'pos': {'x': ei['position']['x'] + 300, 'y': ei['position']['y']}})
                ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
                r = [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
                if fn == 'VisorTick':
                    so = [q for q in ei['output_pins'] if q['name'] == 'DeltaSeconds']; ti = [q for q in ci['input_pins'] if q['name'] == 'Dt']
                    r.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin Dt')
                w[fn] = r
            out['wire'] = w
            n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_limpio'] = len(LOG) == n0
            ok_w = all(x == 'ya' or (isinstance(x, list) and all(y is True for y in x)) for x in w.values())
            if out['compile_limpio'] and ok_w: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/' + N]})[0]
            else: out['no_guardado'] = 'compilado o conexiones'
        elif FASE == 'llenar':
            for p in (SKM, ARM, DES):
                ok, ex = T(AS + 'exists', {'path': p.split('.')[0]})
                if not ex: return {'err': 'falta ' + p.split('/')[-1]}
            ok, cdo = T(BT + 'get_default_object', {'blueprint': B}); C = rp(cdo)
            T(OT + 'set_properties', {'instance': {'refPath': C}, 'values': json.dumps({'AnimArmar': {'refPath': ARM}})})
            T(OT + 'set_properties', {'instance': {'refPath': C}, 'values': json.dumps({'AnimDesarmar': {'refPath': DES}})})
            pc = C + '.Plat'
            for vals in ({'skinnedAsset': {'refPath': SKM}}, {'overrideMaterials': [{'refPath': NEUTRO_MAT}]}, {'CastShadow': False},
                         {'CollisionProfileName': 'NoCollision'}, {'bEnableUpdateRateOptimizations': False}):
                T(OT + 'set_properties', {'instance': {'refPath': pc}, 'values': json.dumps(vals)})
            ok, g = T(OT + 'get_properties', {'instance': {'refPath': pc}, 'properties': ['skinnedAsset', 'skeletalMeshAsset', 'overrideMaterials', 'CastShadow']})
            out['plat'] = g
            if 'SK_ScanPlat_SC' not in str(g):
                T(OT + 'set_properties', {'instance': {'refPath': pc}, 'values': json.dumps({'skeletalMeshAsset': {'refPath': SKM}})})
                out['plat2'] = T(OT + 'get_properties', {'instance': {'refPath': pc}, 'properties': ['skinnedAsset', 'skeletalMeshAsset']})[1]
            out['cdo'] = T(OT + 'get_properties', {'instance': {'refPath': C}, 'properties': ['AnimArmar', 'AnimDesarmar']})[1]
            n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_limpio'] = len(LOG) == n0
            if out['compile_limpio']: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/' + N]})[0]
        out['seg'] = round(time.time() - t0, 1); out['log'] = LOG[:6]
        return out
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
