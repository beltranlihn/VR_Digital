import json
# TK-41 v2 (ANI) · paso 1 de 2 · CON Test_QuestCtrl ABIERTO (estructura). Agrega bSKConDomo (bool, editable, false) a
# BPC_ArmadoV7_SC, reescribe SOLO ArmSKApply desde out/ani/armadov7_dsl.json (build_armadov7.py dsl, ya regenerado),
# compila y guarda el componente. Regla 4: devuelve solo texto.
DSL = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/armadov7_dsl.json'
BPP = '/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC'
BP = BPP + '.BPC_ArmadoV7_SC'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:300])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def run():
    out = {}
    try:
        BPo = {'refPath': BP}
        ok, have = T(BT + 'list_variables', {'blueprint': BPo})
        have = [(h['name'] if isinstance(h, dict) else str(h)) for h in (have or [])]
        if 'bSKConDomo' not in have:
            T(BT + 'add_variable', {'blueprint': BPo, 'name': 'bSKConDomo', 'type_name': 'bool'})
        T(BT + 'set_variable_instance_editable', {'blueprint': BPo, 'variable_name': 'bSKConDomo', 'instance_editable': True})
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        ok, txt = T(AS + 'read_file', {'file_path': DSL})
        d = json.loads(txt if isinstance(txt, str) else txt['content'])
        g = BP + ':ArmSKApply'
        ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
        for n in (ns or []):
            if 'FunctionEntry' not in rp(n):
                T(BT + 'delete_node', {'node': {'refPath': rp(n)}})
        n0 = len(LOG)
        ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': g}, 'code': d['codes']['ArmSKApply']})
        out['write'] = 'ok' if ok else ' '.join(LOG[n0:n0 + 1])[:300]
        ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
        out['nodos'] = str(len(ns or []))   # v1: 27 -> v2: 30 (and, not, GetSKConDomo)
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        ok, r = T(OT + 'get_properties', {'instance': {'refPath': BPP + '.Default__BPC_ArmadoV7_SC_C'}, 'properties': ['bSKConDomo', 'DomoHasta']})
        out['cdo'] = str(r)[:200]
        ok, s = T(AS + 'save_assets', {'asset_paths': [BPP]})
        out['save'] = str(s)
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:5])[:800]
    return out
