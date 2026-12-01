import json
# writer_v7_mcp.py (ANI) - COPIA de tools/alma_lab/unreal/writer_mcp.py (vacia cada grafo de la lista y lo escribe entero:
# "grafo vacio = se escribe completo"). Cambia PATH y deja el resultado tambien en un json al lado.
# Uso: PATH = out/ani/armadov7_dsl.json (componente nuevo) o out/ani/almav7_dsl.json (la piel). Pegar entero.
PATH = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/armadov7_dsl.json'
RES = PATH.replace('.json', '_write_result.json')
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:400])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def clear(g):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
    for n in (ns or []):
        r = rp(n)
        if 'FunctionEntry' not in r:
            T(BT + 'delete_node', {'node': {'refPath': r}})
def run():
    out = {}
    try:
        ok, txt = T(AS + 'read_file', {'file_path': PATH})
        d = json.loads(txt if isinstance(txt, str) else txt['content'])
        BP = d['bp']
        wr = {}
        for n in d['order']:
            clear(BP + ':' + n)
            n0 = len(LOG)
            ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': BP + ':' + n}, 'code': d['codes'][n]})
            wr[n] = 'ok' if ok else LOG[n0:n0 + 1]
        if d.get('evg'):
            clear(BP + ':EventGraph')
            n0 = len(LOG)
            ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': BP + ':EventGraph'}, 'code': d['evg']})
            wr['EventGraph'] = 'ok' if ok else LOG[n0:n0 + 1]
        n0 = len(LOG)
        ok, c = T(BT + 'compile_blueprint', {'blueprint': {'refPath': BP}})
        out['compile'] = str(c)[:1500] if ok else LOG[n0:]
        out['writes'] = wr
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': RES, 'content': json.dumps(out, indent=1)})
    return out
