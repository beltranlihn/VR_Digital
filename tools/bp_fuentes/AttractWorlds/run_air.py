import json
WHICH = 'M_AttractAir_SC'
# mat_builder_body.py - cuerpo generico: arma el material SPEC (parametros, helpers, Customs, salidas). Idempotente; nunca levanta.
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
FOLDER = '/Game/SoulCharger/Mechanics/Harp/Materials'
DIRP = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/AttractWorlds/'
SPEC = None
NAME = None
MATR = None
MAT = None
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
    global SPEC, NAME, MATR, MAT
    try:
        SPEC = json.loads(execute_tool('editor_toolset.toolsets.asset.AssetTools.read_file', json.dumps({'file_path': DIRP + 'spec_' + WHICH + '.json'}))['returnValue'])
        NAME = SPEC['name']
        MATR = FOLDER + '/' + NAME + '.' + NAME
        MAT = {'refPath': MATR}
        out = {}
        ok, ex = T(AS + 'exists', {'path': FOLDER + '/' + NAME})
        if not ex:
            ok, r = T(MT + 'create_material', {'folder_path': FOLDER, 'asset_name': NAME})
            out['creado'] = ok
        for k, val in SPEC['flags'].items():
            if not S(MATR, {k: val}):
                out['flag_no_' + k] = val
        ok, exprs = T(MT + 'get_expressions', {'material_or_function': MAT})
        byParam, byDesc, cust = {}, {}, {}
        for e in (exprs or []):
            r = e['refPath']
            cls = r.split(':')[-1]
            if 'Parameter' in cls:
                v = G(r, ['ParameterName'])
                if v:
                    byParam[v['ParameterName']] = r
            elif 'Custom' in cls:
                v = G(r, ['Description'])
                if v:
                    cust[v['Description']] = r
            else:
                v = G(r, ['Desc'])
                if v and v.get('Desc'):
                    byDesc[v['Desc']] = r
        for i, (name, kind, d) in enumerate(SPEC['params']):
            dv = {'r': d[0], 'g': d[1], 'b': d[2], 'a': d[3]} if kind == 'vector' else d
            vals = {'Group': 'P', 'DefaultValue': dv}
            if name not in byParam:
                cls = 'MaterialExpressionVectorParameter' if kind == 'vector' else 'MaterialExpressionScalarParameter'
                ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls},
                                                  'x': -1400, 'y': -1600 + 90 * i})
                if not ok:
                    continue
                vals['ParameterName'] = name
                byParam[name] = r['refPath']
            S(byParam[name], vals)
        for j, (desc, cls) in enumerate(SPEC['helpers']):
            if desc not in byDesc:
                ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls},
                                                  'x': -1400, 'y': -2200 + 100 * j})
                if ok:
                    S(r['refPath'], {'Desc': desc})
                    byDesc[desc] = r['refPath']
        VEC4 = set(SPEC.get('vec4', []))
        res = {}
        for j, cu in enumerate(SPEC['customs']):
            desc = cu['desc']
            if desc not in cust:
                ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionCustom'},
                                                  'x': -500, 'y': -600 + 700 * j})
                if ok:
                    cust[desc] = r['refPath']
            ref = cust.get(desc)
            if not ref:
                res[desc] = 'sin Custom'
                continue
            S(ref, {'Description': desc, 'OutputType': cu['otype'], 'Code': cu['code']})
            S(ref, {'AdditionalOutputs': [{'OutputName': e[0], 'OutputType': e[1]} for e in cu.get('extra', [])]})
            S(ref, {'Inputs': []})
            S(ref, {'Inputs': [{'inputName': n} for n in cu['inputs']]})
            n = 0
            for inp in cu['inputs']:
                src = byDesc.get(SPEC['map'][inp]) if inp in SPEC['map'] else byParam.get(inp)
                vec4 = inp in VEC4
                if src and C(src, ref, inp, 'RGBA' if vec4 else ''):
                    n += 1
            ok2, _ = T(MT + 'connect_to_output', {'expression': {'refPath': ref}, 'output_name': '', 'material_property': cu['out']})
            for e in cu.get('extra', []):
                T(MT + 'connect_to_output', {'expression': {'refPath': ref}, 'output_name': e[0], 'material_property': e[2]})
            res[desc] = '%d/%d %s' % (n, len(cu['inputs']), ok2)
        out['customs'] = res
        T(MT + 'recompile', {'material_or_function': MAT})
        T(AS + 'save_assets', {'asset_paths': [FOLDER + '/' + NAME]})
        out['nparams'] = len(byParam)
        out['log'] = LOG[:20]
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': LOG[:20]}
