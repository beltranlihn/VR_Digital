import json
# bp_builder_v7_mcp.py (ANI) - script de ProgrammaticToolset.execute_tool_script. COPIA de tools/alma_lab/unreal/bp_builder.py
# con tres agregados: el tipo de asset sale del spec (ActorComponent para BPC_ArmadoV7_SC), los dispatchers y los defaults del
# CDO (despues de compilar: add_variable -> compile -> set_properties). Idempotente; nunca levanta.
# Uso: poner SPECF en el spec que toque (out/ani/armadov7_spec.json o out/ani/almav7_spec.json) y pegar entero.
SPECF = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/armadov7_spec.json'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:180])
        return False, None
def run():
    try:
        ok, txt = T(AS + 'read_file', {'file_path': SPECF})
        sp = json.loads(txt if isinstance(txt, str) else txt['content'])
        path = sp['bp']; nm = path.split('/')[-1]; folder = path[:-(len(nm) + 1)]
        BPR = path + '.' + nm
        BPo = {'refPath': BPR}
        out = {}
        ok, ex = T(AS + 'exists', {'path': path})
        if not ex:
            ok, r = T(BT + 'create', {'folder_path': folder, 'asset_name': nm, 'asset_type': {'refPath': sp.get('asset_type', '/Script/Engine.Actor')}})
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
            if cat != 'Default':
                T(BT + 'set_variable_category', {'blueprint': BPo, 'variable_name': n, 'category': cat})
            if ed:
                T(BT + 'set_variable_instance_editable', {'blueprint': BPo, 'variable_name': n, 'instance_editable': True})
        out['vars_nuevas'] = added
        ok, dl = T(BT + 'list_event_dispatchers', {'blueprint': BPo})
        dls = str(dl)
        for dn in sp.get('dispatchers', []):
            if dn not in dls:
                T(BT + 'add_event_dispatcher', {'blueprint': BPo, 'name': dn})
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
                else:
                    T(BT + 'add_function_param', {'graph': g, 'param_name': pn, 'param_type': pt, 'input_param': inp})
        out['funcs_nuevas'] = fadded
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        dfl = sp.get('defaults') or {}
        if dfl:
            CDO = {'refPath': path + '.Default__' + nm + '_C'}
            bad = []
            for k, v in dfl.items():
                ok, _ = T(OT + 'set_properties', {'instance': CDO, 'values': json.dumps({k: v})})
                if not ok:
                    bad.append(k)
            out['defaults_fallaron'] = bad
            T(BT + 'compile_blueprint', {'blueprint': BPo})
            ok, chk = T(OT + 'get_properties', {'instance': CDO, 'properties': list(dfl.keys())})
            out['defaults_leidos'] = str(chk)[:600]
        out['log'] = LOG[:20]
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': LOG[:20]}
