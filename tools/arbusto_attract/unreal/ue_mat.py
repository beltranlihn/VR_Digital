import json
# ue_mat.py - (execute_tool_script) builds ONE material from spec_<WHICH>.json. Idempotent (finds params by name, helpers by
# Desc, Customs by Description); never raises; returns only text keys and simple values. Based on AttractWorlds/mat_builder2.py.
WHICH = '__WHICH__'
DIRP = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Arbustos/'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None


def G(ref, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': props})
    if not ok or v is None:
        return None
    try:
        return json.loads(v) if isinstance(v, str) else v
    except BaseException:
        return None


def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]


def C(frm, to, tin, oname=''):
    return T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': oname,
                                          'to_expression': {'refPath': to}, 'to_input_name': tin})[0]


def run():
    try:
        sp = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': DIRP + 'spec_' + WHICH + '.json'}))['returnValue'])
        name = sp['name']; folder = sp['folder']
        matr = folder + '/' + name + '.' + name
        MAT = {'refPath': matr}
        out = {}
        ok, ex = T(AS + 'exists', {'path': folder + '/' + name})
        if not ex:
            ok, r = T(MT + 'create_material', {'folder_path': folder, 'asset_name': name})
            out['creado'] = str(ok)
        for k, val in sp['flags'].items():
            if not S(matr, {k: val}):
                out['flag_no_' + k] = str(val)
        ok, exprs = T(MT + 'get_expressions', {'material_or_function': MAT})
        node = {}
        for e in (exprs or []):
            r = e['refPath']; cls = r.split(':')[-1]
            if 'Parameter' in cls:
                v = G(r, ['ParameterName'])
                if v:
                    node[v['ParameterName']] = r
            elif 'Custom' in cls:
                v = G(r, ['Description'])
                if v:
                    node[v['Description']] = r
            else:
                v = G(r, ['Desc'])
                if v and v.get('Desc'):
                    node[v['Desc']] = r
        for i, (pn, kind, d) in enumerate(sp['params']):
            if kind == 'vector':
                cls, vals = 'MaterialExpressionVectorParameter', {'DefaultValue': {'r': d[0], 'g': d[1], 'b': d[2], 'a': d[3]}}
            elif kind == 'texture':
                cls, vals = 'MaterialExpressionTextureObjectParameter', {'Texture': {'refPath': d[0]}, 'SamplerType': d[1]}
            else:
                cls, vals = 'MaterialExpressionScalarParameter', {'DefaultValue': d}
            vals['Group'] = 'Arbusto'
            if pn not in node:
                ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls},
                                                  'x': -1600, 'y': -1200 + 110 * i})
                if not ok:
                    continue
                vals['ParameterName'] = pn
                node[pn] = r['refPath']
            if not S(node[pn], vals):
                out['param_no_' + pn] = 'set'
        for j, (desc, cls, props) in enumerate(sp['helpers']):
            if desc not in node:
                ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls},
                                                  'x': -1100, 'y': -1200 + 120 * j})
                if not ok:
                    continue
                node[desc] = r['refPath']
                S(node[desc], {'Desc': desc})
            for pr in (props if isinstance(props, list) else [props] if props else []):   # a list = set one by one, in order
                if not S(node[desc], pr):
                    out['helper_no_' + desc] = 'props'
        for j, cu in enumerate(sp['customs']):
            desc = cu['desc']
            if desc not in node:
                ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionCustom'},
                                                  'x': -500, 'y': -700 + 900 * j})
                if not ok:
                    out['custom_no_' + desc] = 'add'
                    continue
                node[desc] = r['refPath']
            ref = node[desc]
            S(ref, {'Description': desc, 'OutputType': cu['otype'], 'Code': cu['code']})
            S(ref, {'AdditionalOutputs': [{'OutputName': e[0], 'OutputType': e[1]} for e in cu.get('extra', [])]})
            S(ref, {'Inputs': []})
            S(ref, {'Inputs': [{'inputName': n} for n in cu['inputs']]})
            n = 0
            for inp in cu['inputs']:
                src = node.get(sp['map'].get(inp, inp))
                if src and C(src, ref, inp, 'RGBA' if sp['map'].get(inp, inp) in sp.get('vec4', []) else ''):
                    n += 1
            out['in_' + desc] = '%d/%d' % (n, len(cu['inputs']))
        nw = 0
        for frm, oname, to, tin in sp['wires']:
            if frm in node and to in node and C(node[frm], node[to], tin, oname):
                nw += 1
        out['wires'] = '%d/%d' % (nw, len(sp['wires']))
        no = 0
        for frm, oname, prop in sp['outputs']:
            if frm in node:
                ok, _ = T(MT + 'connect_to_output', {'expression': {'refPath': node[frm]}, 'output_name': oname, 'material_property': prop})
                no += 1 if ok else 0
        out['outputs'] = '%d/%d' % (no, len(sp['outputs']))
        T(MT + 'recompile', {'material_or_function': MAT})
        T(AS + 'save_assets', {'asset_paths': [folder + '/' + name]})
        out['log'] = ' | '.join(LOG[:12])
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': ' | '.join(LOG[:12])}
