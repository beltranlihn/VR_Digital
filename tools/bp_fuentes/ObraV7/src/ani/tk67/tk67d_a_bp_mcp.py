import json
# TK-67d (ANI) · paso A · CON Test_QuestCtrl ABIERTO (estructura). Antes: guardar Test_V7Objetos (tiene los mandos que movio
# Beltran: se guardan, no se descartan) y recien ahi load_level del neutro.
# BP_AlmaGaleria_SC: + bAparecerAlInicio (bool, editable, false) · bAparecida · bPendiente · funcion publica AlmaAparece().
# La entrada es la de la Obra V7: el Driver (BP_Alma_SC) hace su Appear (AppearTime 1,8) y la piel la dibuja como Exhale
# reverso porque sigue el AppearT del Driver. La voz arranca cuando el Driver termina de entrar (AppearT >= 0,999) + EsperaInicial.
# Si el id de Appear no existe, NO escribe nada y lo devuelve (plan B: AppearAt con un TargetPoint).
P = '/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaGaleria_SC'
BP = P + '.BP_AlmaGaleria_SC'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
G = {
 'AlmaAparece': '(fn AlmaAparece ()\n  (if (not (Variables|Default|GetAparecida))\n    (Utilities|IsValid (Variables|Default|GetDriver)\n      (:"Is Valid"\n        (Variables|Default|SetAparecida true)\n        (Variables|Default|SetEsp (Variables|Default|GetEsperaInicial))\n        (Class|BPAlmaSC|Appear (Variables|Default|GetDriver)))\n      (:"Is Not Valid"))))',
 'VozTick': '(fn VozTick (Dt)\n  (if (Variables|Default|GetPendiente)\n    (Variables|Default|SetPendiente false)\n    (CallFunction|AlmaAparece)\n    (else\n      (if (and (Variables|Default|GetVozLoop) (Variables|Default|GetAparecida))\n        (Utilities|IsValid (Variables|Default|GetDriver)\n          (:"Is Valid"\n            (if (>= (Class|BPAlmaSC|GetAppearT (Variables|Default|GetDriver)) 0.999)\n              (Variables|Default|SetEsp (- (Variables|Default|GetEsp) Dt))\n              (CallFunction|VozMirar)))\n          (:"Is Not Valid"))))))',
}
EVG = '(event EventBeginPlay\n  (Variables|Default|SetEsp (Variables|Default|GetEsperaInicial))\n  (Variables|Default|SetPendiente (Variables|Default|GetAparecerAlInicio)))\n(event EventTick (DeltaSeconds)\n  (CallFunction|VozTick :Dt DeltaSeconds))'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:300])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tids(r):
    return [(e.get('type_id') or e.get('typeId') or str(e)) if isinstance(e, dict) else str(e) for e in (r if isinstance(r, list) else [])]
def clear(g):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
    for n in (ns or []):
        if 'FunctionEntry' not in rp(n):
            T(BT + 'delete_node', {'node': {'refPath': rp(n)}})
def run():
    o = {}
    try:
        ok, lv = T(ST + 'get_current_level', {})
        if lv != '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl':
            return {'corte': 'abrir Test_QuestCtrl primero (nivel: ' + str(lv) + ')'}
        BPo = {'refPath': BP}
        ok, r = T(BT + 'find_node_types', {'graph': {'refPath': BP + ':VozQuizas'}, 'type_id_filter': 'BPAlmaSC|Appear', 'context_pins': []})
        ids = tids(r)
        o['ids_appear'] = json.dumps(ids[:6])
        if 'Class|BPAlmaSC|Appear' not in ids:
            return {'corte': 'no existe Class|BPAlmaSC|Appear', 'ids': o['ids_appear']}
        ok, have = T(BT + 'list_variables', {'blueprint': BPo})
        have = [(h['name'] if isinstance(h, dict) else str(h)) for h in (have or [])]
        for n in ('bAparecerAlInicio', 'bAparecida', 'bPendiente'):
            if n not in have:
                T(BT + 'add_variable', {'blueprint': BPo, 'name': n, 'type_name': 'bool'})
        T(BT + 'set_variable_instance_editable', {'blueprint': BPo, 'variable_name': 'bAparecerAlInicio', 'instance_editable': True})
        ok, gr = T(BT + 'list_graphs', {'blueprint': BPo})
        if 'AlmaAparece' not in str(gr):
            T(BT + 'add_function_graph', {'blueprint': BPo, 'graph_name': 'AlmaAparece'})
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        for n in ('AlmaAparece', 'VozTick'):
            clear(BP + ':' + n)
            n0 = len(LOG)
            ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': BP + ':' + n}, 'code': G[n]})
            o['w_' + n] = 'ok' if ok else ' '.join(LOG[n0:n0 + 1])[:300]
        clear(BP + ':EventGraph')
        n0 = len(LOG)
        ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': BP + ':EventGraph'}, 'code': EVG})
        o['w_EVG'] = 'ok' if ok else ' '.join(LOG[n0:n0 + 1])[:300]
        for n in ('AlmaAparece', 'VozTick', 'EventGraph'):
            ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': BP + ':' + n}, 'title': ''})
            o['n_' + n] = str(len(ns or []))
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        CDO = {'refPath': P + '.Default__BP_AlmaGaleria_SC_C'}
        T(OT + 'set_properties', {'instance': CDO, 'values': json.dumps({'bAparecerAlInicio': False})})
        T(OT + 'set_properties', {'instance': CDO, 'values': json.dumps({'EsperaInicial': 0.5})})
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        ok, r = T(OT + 'get_properties', {'instance': CDO, 'properties': ['bAparecerAlInicio', 'EsperaInicial', 'Pausa', 'bVozLoop', 'Clip']})
        o['cdo'] = str(r)[:300]
        ok, s = T(AS + 'save_assets', {'asset_paths': [P]})
        o['save'] = str(s)
    except BaseException as e:
        o['fatal'] = str(e)[:300]
    o['log'] = ' | '.join(LOG[:5])[:800]
    return o
