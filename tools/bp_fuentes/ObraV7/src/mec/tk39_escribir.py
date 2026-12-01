# tk39_escribir.py (MEC 19:00) · escribe UNA funcion del lab por corrida (Paleta + Paso4 juntas tardaron 52,8 s). NO termina con result=run().
# Neutro, sin PIE. VACIAR = True borra antes los nodos del grafo (para reescribir uno existente: nunca write_graph_dsl sobre nodos).
# FUENTE: out/tk39_dsl.json (fase 1) o out/tk39_dsl_f2.json (fase 2). Despues: compilar mirando el log (el compile no avisa por aqui).
import json, time
FUNC = 'Paleta'
FUENTE = 'tk39_dsl_f2.json'
VACIAR = False
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LBP = '/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:300]); return False, None
def run():
    t0 = time.time(); out = {'func': FUNC}
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if str(cur) != '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl' or pie is not False: return {'err': 'no neutro o PIE'}
    ok, s = T(AS + 'read_file', {'file_path': O + FUENTE}); D = {n: c for n, c, _ in json.loads(s)['funcs']}
    if FUNC not in D: return {'err': 'no esta en ' + FUENTE}
    G = {'refPath': LBP + ':' + FUNC}
    if VACIAR:
        ok, ns = T(BT + 'find_nodes', {'graph': G, 'title': ''}); k = 0
        for nd in (ns or []):
            if T(BT + 'delete_node', {'node': nd})[0]: k += 1
        out['vaciados'] = k
    ok, d = T(BT + 'read_graph_dsl', {'graph': G})
    if str(d).count('(') > 3: out['estado'] = 'ya tiene nodos: no se escribe (VACIAR = True para reescribir)'
    else:
        ok, _ = T(BT + 'write_graph_dsl', {'graph': G, 'code': D[FUNC]}); out['escrita'] = ok
    out['seg'] = round(time.time() - t0, 1); out['log'] = json.dumps(LOG[:3])
    return out
