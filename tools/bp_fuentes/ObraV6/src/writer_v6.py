import json
# writer_v6.py - escribe grafos de un BP de la V6 desde un json {bp, order, codes, evg} (copia de Demo2/writer_mcp.py).
# NAMES = lista de grafos a escribir (o 'EventGraph'); cada uno se VACIA primero (solo grafos de BP nuevos de la V6, plan §0.1.10).
# Se detiene en el primer fallo. Resultado a OUTF.
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
PATH = '__PATH__'
OUTF = '__OUTF__'
NAMES = __NAMES__
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:600])
        return False, None


def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)


def clear(g):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
    n = 0
    for x in (ns or []):
        r = rp(x)
        if 'FunctionEntry' not in r and 'FunctionResult' not in r:
            T(BT + 'delete_node', {'node': {'refPath': r}}); n += 1
    return n


def run():
    out = {'writes': {}}
    try:
        ok, txt = T(AS + 'read_file', {'file_path': PATH})
        d = json.loads(txt if isinstance(txt, str) else txt['content'])
        BP = d['bp']
        for n in NAMES:
            code = d['evg'] if n == 'EventGraph' else d['codes'][n]
            cl = clear(BP + ':' + n)
            n0 = len(LOG)
            ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': BP + ':' + n}, 'code': code})
            out['writes'][n] = ('ok' if ok else LOG[n0:n0 + 1]) if True else None
            out['cleared_' + n] = cl
            if not ok:
                break
        n0 = len(LOG)
        ok, c = T(BT + 'compile_blueprint', {'blueprint': {'refPath': BP}})
        out['compile'] = str(c)[:1500] if ok else LOG[n0:]
    except BaseException as e:
        out['err'] = str(e)[:600]
    out['log'] = LOG[:10]
    try:
        execute_tool(AS + 'write_file', json.dumps({'file_path': OUTF, 'content': json.dumps(out, indent=1)}))
    except BaseException:
        pass
    return {'w': out['writes'], 'compile': out.get('compile', '')[:300] if isinstance(out.get('compile'), str) else out.get('compile'), 'err': out.get('err')}
