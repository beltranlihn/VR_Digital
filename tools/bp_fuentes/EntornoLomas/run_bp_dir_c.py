import json
# bp_builder.py - copia TAL CUAL de tools/alma_lab/unreal/bp_builder.py (crea el BP Actor + variables + funciones desde un spec JSON). SPECF se reemplaza al llamarlo.
# un spec JSON en disco (SPECF). Idempotente; nunca levanta. Copia de MindVersions/build_mind.py.
SPECF = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/spec_director.json'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:180])
        return False, None
def _run():
    try:
        sp = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': SPECF}))['returnValue'])
        path = sp['bp']; nm = path.split('/')[-1]; folder = path[:-(len(nm) + 1)]
        BPR = path + '.' + nm
        BPo = {'refPath': BPR}
        out = {}
        ok, ex = T(AS + 'exists', {'path': path})
        if not ex:
            ok, r = T(BT + 'create', {'folder_path': folder, 'asset_name': nm, 'asset_type': {'refPath': '/Script/Engine.Actor'}})
            out['creado'] = ok
        ok, have = T(BT + 'list_variables', {'blueprint': BPo})
        have = set([(h['name'] if isinstance(h, dict) else str(h)) for h in (have or [])])
        added = 0
        for n, t, cat, ed, arr in sp['vars']:
            if n not in have:
                args = {'blueprint': BPo, 'name': n}
                if arr:
                    args['container_type'] = 'Array'
                if t.startswith('obj:'):
                    args['object_class'] = {'refPath': t[4:]}
                    ok, _ = T(BT + 'add_object_variable', args)
                else:
                    args['type_name'] = t
                    ok, _ = T(BT + 'add_variable', args)
                added += 1 if ok else 0
            T(BT + 'set_variable_category', {'blueprint': BPo, 'variable_name': n, 'category': cat})
            if ed:
                T(BT + 'set_variable_instance_editable', {'blueprint': BPo, 'variable_name': n, 'instance_editable': True})
        out['vars_nuevas'] = added
        ok, gr = T(BT + 'list_graphs', {'blueprint': BPo})
        gnames = set([(g['refPath'] if isinstance(g, dict) else str(g)).split(':')[-1] for g in (gr or [])])
        fadded = 0
        for fn, params in sp['funcs']:
            if fn in gnames:
                continue
            ok, _ = T(BT + 'add_function_graph', {'blueprint': BPo, 'graph_name': fn})
            if not ok:
                continue
            fadded += 1
            g = {'refPath': BPR + ':' + fn}
            for pn, pt, inp in params:
                if pt.startswith('obj:'):
                    T(BT + 'add_object_function_param', {'graph': g, 'param_name': pn, 'object_class': {'refPath': pt[4:]}, 'input_param': inp})
                elif pt == 'LinearColor':
                    T(BT + 'add_struct_function_param', {'graph': g, 'param_name': pn, 'struct_type': {'refPath': '/Script/CoreUObject.LinearColor'}, 'input_param': inp})
                else:
                    T(BT + 'add_function_param', {'graph': g, 'param_name': pn, 'param_type': pt, 'input_param': inp})
        out['funcs_nuevas'] = fadded
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        out['log'] = LOG[:20]
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': LOG[:20]}

def _canary():
    try:
        a = execute_tool('editor_toolset.toolsets.scene.SceneTools.find_actors', json.dumps({'name': '', 'tag': '', 'collision_channels': []}))['returnValue']
        return len(a or [])
    except BaseException:
        return -1
def run():
    out = {}
    try:
        out['canary0'] = _canary()
        out['res'] = _run()
        out['canary1'] = _canary()
    except BaseException as e:
        out['err'] = str(e)[:300]
    try:
        execute_tool('editor_toolset.toolsets.asset.AssetTools.write_file', json.dumps({'file_path': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/out/bp_director.json', 'content': json.dumps(out)}))
    except BaseException:
        pass
    return out

