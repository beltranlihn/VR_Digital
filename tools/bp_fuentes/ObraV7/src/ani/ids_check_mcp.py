import json
# ids_check_mcp.py (ANI) - execute_tool_script, SOLO LECTURA. Para cada type_id de out/ani/<x>_ids_check.json pregunta a
# find_node_types si existe tal cual en el grafo del BP. Si no, guarda hasta 6 candidatos con el mismo final (para corregir el
# .dsl antes de escribir). Ademas vuelca todos los Variables|... del BP (los ids reales, para build_almav7.py dsl).
# find_node_types NO crea nodos (get_node_type_pins si: no se usa aca).
X = 'armadov7'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def tids(r):
    out = []
    for e in (r or []):
        if isinstance(e, dict):
            out.append(e.get('type_id') or e.get('typeId') or e.get('id') or str(e))
        else:
            out.append(str(e))
    return out
def run():
    res = {'falta': {}, 'ok': 0}
    try:
        ok, txt = T(AS + 'read_file', {'file_path': OUT + X + '_ids_check.json'})
        d = json.loads(txt if isinstance(txt, str) else txt['content'])
        g = {'refPath': d['graph']}
        for i in d['ids']:
            ok, r = T(BT + 'find_node_types', {'graph': g, 'type_id_filter': i, 'context_pins': []})
            got = tids(r)
            if i in got:
                res['ok'] += 1
            else:
                tail = i.split('|')[-1]
                ok2, r2 = T(BT + 'find_node_types', {'graph': g, 'type_id_filter': tail, 'context_pins': []})
                res['falta'][i] = tids(r2)[:6]
        ok, rv = T(BT + 'find_node_types', {'graph': g, 'type_id_filter': 'Variables|', 'context_pins': []})
        raw = [t for t in tids(rv) if t.startswith('Variables|')]
        T(AS + 'write_file', {'file_path': OUT + X + '_ids_raw.json', 'content': json.dumps(raw)})
        res['vars'] = len(raw)
    except BaseException as e:
        res['fatal'] = str(e)[:300]
    res['log'] = LOG[:12]
    T(AS + 'write_file', {'file_path': OUT + X + '_ids_check_result.json', 'content': json.dumps(res, indent=1)})
    return {'ok': res.get('ok'), 'faltan': len(res['falta']), 'vars': res.get('vars'), 'fatal': res.get('fatal')}
