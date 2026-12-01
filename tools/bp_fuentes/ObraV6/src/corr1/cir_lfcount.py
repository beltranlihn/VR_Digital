import json
# cir_lfcount.py (cierre CORR1): LfCount cuenta como fundida la amebita VACIA (MEnergy[i] <= 0) en vez de MState == 2.
# MState pasa 2 -> 0 a los 0,8 s (LfMote), asi que Merged volvia a 0 y ResMerged quedaba en 0.
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
P = '/Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC.BP_LovingFocus_V6_SC:LfCount'
G = {'refPath': P}
LOG = []
def T(n, p):
    try: return execute_tool(BT + n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n + ' :: ' + str(e)[:250]); return None
def info(ref):
    r = T('get_node_infos', {'nodes': [{'refPath': ref}]})
    return r[0] if r else None
def pin(inf, d, name=None, idx=None):
    L = inf['input_pins'] if d == 'i' else inf['output_pins']
    for p in L:
        if (name is not None and p['name'] == name) or (idx is not None and p['pin_id']['index_id'] == idx): return p
    return None
def ref(x):
    if isinstance(x, dict) and 'refPath' in x: return x['refPath']
    if isinstance(x, dict) and 'node' in x: return x['node']['refPath']
    return str(x)
def run():
    out = {}
    try:
        br = info(P + '.K2Node_IfThenElse_0'); loop = info(P + '.K2Node_MacroInstance_0')
        eq = info(P + '.K2Node_PromotableOperator_1')
        out['eq_title'] = eq and eq['output_pins'][0]['connected_pins']
        n1 = T('create_node', {'graph': G, 'type_id': 'Variables|Z-Estado|GetMEnergy', 'pos': {'x': 600, 'y': 420}})
        n2 = T('create_node', {'graph': G, 'type_id': 'Utilities|Array|Get(acopy)', 'pos': {'x': 820, 'y': 420}})
        n3 = T('create_node', {'graph': G, 'type_id': 'Utilities|Operators|LessEqual(<=)', 'pos': {'x': 1040, 'y': 420}})
        out['new'] = [str(n1)[:160], str(n2)[:160], str(n3)[:160]]
        r1, r2, r3 = ref(n1), ref(n2), ref(n3)
        i1, i2 = info(r1), info(r2)
        T('connect_pins', {'output_pin': i1['output_pins'][0]['pin_id'], 'input_pin': i2['input_pins'][0]['pin_id']})
        T('connect_pins', {'output_pin': pin(loop, 'o', 'Index')['pin_id'], 'input_pin': i2['input_pins'][1]['pin_id']})
        i2 = info(r2); i3 = info(r3)
        T('connect_pins', {'output_pin': i2['output_pins'][0]['pin_id'], 'input_pin': i3['input_pins'][0]['pin_id']})
        i3 = info(r3)
        T('set_pin_value', {'pin': i3['input_pins'][1]['pin_id'], 'value': '0.0'})
        T('connect_pins', {'output_pin': i3['output_pins'][0]['pin_id'], 'input_pin': pin(br, 'i', 'Condition')['pin_id']})
        for k in ('K2Node_PromotableOperator_1', 'K2Node_CallFunction_1', 'K2Node_GetArrayItem_0', 'K2Node_VariableGet_1'):
            T('delete_node', {'node': {'refPath': P + '.' + k}})
        out['dsl'] = T('read_graph_dsl', {'graph': G})
        i3 = info(r3)
        out['le'] = [(p['name'], p['type_id'], p['value'], len(p['connected_pins'])) for p in i3['input_pins'] + i3['output_pins']]
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG
    return out
