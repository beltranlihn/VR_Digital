import json
# wipe.py - vacia grafos de funcion de BP_MindDirector_SC (deja FunctionEntry/Result) para reescribirlos. Copia de focus/prep_v3.
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
BPR = '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_MindDirector_SC.BP_MindDirector_SC'
WIPE = __WIPE__
LOG = []
def P(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:180]); return False, None
def run():
    try:
        ok, pie = P('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie: return {'err': 'PIE corriendo'}
        out = {}
        for g in WIPE:
            ok, nodes = P(BT + 'find_nodes', {'graph': {'refPath': BPR + ':' + g}, 'title': ''})
            n = 0
            for nd in (nodes or []):
                ref = nd['refPath'] if isinstance(nd, dict) else str(nd)
                if 'FunctionEntry' in ref or 'FunctionResult' in ref: continue
                ok2, _ = P(BT + 'delete_node', {'node': {'refPath': ref}}); n += 1 if ok2 else 0
            out[g] = n
        out['log'] = LOG[:10]
        return out
    except BaseException as e:
        return {'err': str(e)[:300]}
