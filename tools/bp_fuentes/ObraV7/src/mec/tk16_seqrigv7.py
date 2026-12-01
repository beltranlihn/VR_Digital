# TK-16 · BP_SeqRigV7_SC (variante B, a confirmar por REV): hija de BP_SeqRig_SC que sobreescribe MountQCtrl como evento:
#   MountQCtrl(bL) -> Parent: MountQCtrl(bL)  [spawnea BP_QuestCtrl_SC como hoy]  -> V7SkinMando(bL)  [malla y material Mando2]
# Patron de INT (src/tk09/jobs/p2.py y p3.py, probado en TK-10). Con Test_QuestCtrl abierto y sin PIE. NO termina con `result = run()`.
# FASE 'leer'   : lee en vivo MountQCtrl y QCtrlHand del padre y las variables QCtrlR/QCtrlL (R16-c) -> out/tk16_*.txt. No escribe.
# FASE 'crear'  : crea la hija, la funcion con su parametro, sonda, cuerpo, evento + Parent + llamada, compila (0 errores), guarda.
import json
FASE = 'leer'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
PARENT = '/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
HBP = HF + '/BP_SeqRigV7_SC.BP_SeqRigV7_SC'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
M2 = '/Game/SoulCharger/ObraV7/Modelos/MandoV2/'
MI = '/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_Mando2_SC.MI_Mando2_SC'
def mesh(n): return M2 + n + '.' + n
def rama(q, lado):
    return ('(Components|StaticMesh|SetStaticMesh (Class|BPQuestCtrlSC|GetBody %s) "%s")\n'
            '      (Components|StaticMesh|SetStaticMesh (Class|BPQuestCtrlSC|GetTrigger %s) "%s")\n'
            '      (Rendering|Material|SetMaterial (Class|BPQuestCtrlSC|GetBody %s) 0 "%s")\n'
            '      (Rendering|Material|SetMaterial (Class|BPQuestCtrlSC|GetTrigger %s) 0 "%s")'
            % (q, mesh('SM_Mando2_Cuerpo_%s_SC' % lado), q, mesh('SM_Mando2_Gatillo_%s_SC' % lado), q, MI, q, MI))
GQL = '(Variables|Z-Estado|GetQCtrlL)'
GQR = '(Variables|Z-Estado|GetQCtrlR)'
BODY = ('(fn V7SkinMando (bL)\n  (if bL\n    (Utilities|IsValid ' + GQL + '\n      (:"Is Valid"\n      ' + rama(GQL, 'L') + '))\n'
        '    (else\n      (Utilities|IsValid ' + GQR + '\n        (:"Is Valid"\n      ' + rama(GQR, 'R') + ')))))')
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:260]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def pins(node):
    ok, inf = T(BT + 'get_node_infos', {'nodes': [node]})
    return inf[0] if ok and inf else None
def neutro():
    ok, cur = T(SC + 'get_current_level', {})
    ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    return str(cur) == NEUTRO and pie is False
def run():
  try:
    out = {'fase': FASE}
    if not neutro(): return {'err': 'no neutro o PIE'}
    if FASE == 'leer':
        for gname in ('MountQCtrl', 'QCtrlHand'):
            ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': PARENT + ':' + gname}})
            T(AS + 'write_file', {'file_path': O + 'tk16_' + gname + '.dsl.txt', 'content': str(d)})
            out[gname] = ok
        QC = '/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC'
        for gname in ('EventGraph', 'UserConstructionScript', 'ApplyHand', 'ApplyTrigger', 'SetTrigger'):
            ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': QC + ':' + gname}})
            T(AS + 'write_file', {'file_path': O + 'tk16_qc_' + gname + '.dsl.txt', 'content': str(d)})
        # B-1 de REV: quien llama ApplyHand (en el mando y en el rig)
        llamadas = {}
        for bp in (QC, PARENT):
            ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': bp}})
            for gr in (gl or []):
                gref = rp(gr)
                ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': gref}, 'title': 'ApplyHand'})
                if ns: llamadas[gref.split('.')[-1]] = len(ns)
        out['llamadas_ApplyHand'] = llamadas
        ok, vs = T(BT + 'list_variables', {'blueprint': {'refPath': PARENT}})
        out['vars_qctrl'] = [v for v in (vs or []) if 'QCtrl' in json.dumps(v)][:8]
        out['body_propuesto'] = BODY
        out['log'] = LOG[:8]
        return out
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_SeqRigV7_SC'})
    if not ex:
        out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_SeqRigV7_SC', 'asset_type': {'refPath': PARENT + '_C'}})[0]
    B = {'refPath': HBP}; EG = {'refPath': HBP + ':EventGraph'}
    ok, gl = T(BT + 'list_graphs', {'blueprint': B})
    if ':V7SkinMando"' not in json.dumps(gl):
        T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': 'V7SkinMando'})
        T(BT + 'add_function_param', {'graph': {'refPath': HBP + ':V7SkinMando'}, 'param_name': 'bL', 'param_type': 'bool', 'input_param': True})
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile1'] = len(LOG) == n0
    # sonda: que resuelvan el getter heredado y el getter de componente de la otra clase
    T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': 'V7Sonda'})
    ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': HBP + ':V7Sonda'}, 'code': '(fn V7Sonda ()\n  (Rendering|SetVisibility (Class|BPQuestCtrlSC|GetBody (Variables|Z-Estado|GetQCtrlR)) true))'})
    out['sonda'] = ok
    T(BT + 'remove_function_graph', {'blueprint': B, 'graph_name': 'V7Sonda'})
    T(BT + 'compile_blueprint', {'blueprint': B})
    if not ok:
        out['log'] = LOG[:8]; return out
    ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': HBP + ':V7SkinMando'}, 'code': BODY})
    out['body'] = ok
    if not ok:
        out['log'] = LOG[:8]; return out
    ok, e = T(BT + 'add_event', {'blueprint': B, 'event_name': 'MountQCtrl'})
    out['event'] = ok
    ok, cands = T(BT + 'find_node_types', {'graph': EG, 'type_id_filter': 'MountQCtrl', 'context_pins': []})
    par = [c for c in (cands or []) if 'Parent' in json.dumps(c)]
    out['parent_cands'] = [json.dumps(c)[:120] for c in (cands or [])][:6]
    if not par:
        out['err'] = 'no aparece el nodo Parent: MountQCtrl: parar y ver con el director (variante A)'; out['log'] = LOG[:8]; return out
    tid = par[0]['type_id'] if isinstance(par[0], dict) and 'type_id' in par[0] else str(par[0])
    ok, pn = T(BT + 'create_node', {'graph': EG, 'type_id': tid, 'pos': {'x': 600, 'y': 2400}})
    ok, cn = T(BT + 'create_node', {'graph': EG, 'type_id': 'CallFunction|V7SkinMando', 'pos': {'x': 1000, 'y': 2400}})
    ei, pi, ci = pins(e), pins(pn), pins(cn)
    def ex_out(i): return [p for p in i['output_pins'] if p['type_id'] == 'Exec']
    def ex_in(i): return [p for p in i['input_pins'] if p['type_id'] == 'Exec']
    def named(lst, n): return [p for p in lst if p['name'] == n]
    w = []
    w.append(T(BT + 'connect_pins', {'output_pin': ex_out(ei)[0]['pin_id'], 'input_pin': ex_in(pi)[0]['pin_id']})[0])
    w.append(T(BT + 'connect_pins', {'output_pin': ex_out(pi)[0]['pin_id'], 'input_pin': ex_in(ci)[0]['pin_id']})[0])
    so = named(ei['output_pins'], 'bL')
    for tgt in (pi, ci):
        ti = named(tgt['input_pins'], 'bL')
        w.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'pin bL no encontrado')
    out['wires'] = w
    n2 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0_errores'] = len(LOG) == n2
    if out['compile_0_errores'] and all(x is True for x in w):
        out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_SeqRigV7_SC']})[0]
    ok, eg = T(BT + 'read_graph_dsl', {'graph': EG})
    T(AS + 'write_file', {'file_path': O + 'tk16_hija_eventgraph.dsl.txt', 'content': str(eg)})
    out['log'] = LOG[:10]
    return out
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
