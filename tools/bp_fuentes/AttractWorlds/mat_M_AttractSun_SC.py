import json
SPEC = {'name': 'M_AttractSun_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True}, 'params': [('Ch0', 'vector', (0, 0, 0, 0)), ('Ch1', 'vector', (0, 0, 0, 0)), ('Ch2', 'vector', (0, 0, 0, 0)), ('Fl0', 'vector', (0, 0, 0, 0)), ('Fl1', 'vector', (0, 0, 0, 0)), ('Fl2', 'vector', (0, 0, 0, 0)), ('HorizonCol', 'vector', (0.94, 0.7, 0.45, 1)), ('ZenithCol', 'vector', (0.55, 0.4, 0.46, 1)), ('BelowCol', 'vector', (0.92, 0.65, 0.42, 1)), ('CoreCol', 'vector', (1.0, 0.86, 0.55, 1)), ('MidCol', 'vector', (1.0, 0.55, 0.22, 1)), ('RimCol', 'vector', (0.85, 0.36, 0.4, 1)), ('FullCol', 'vector', (1.0, 0.68, 0.36, 1)), ('SkyH', 'scalar', 40.0), ('SunElev', 'scalar', 7.0), ('SunR', 'scalar', 3.0), ('BandSoft', 'scalar', 0.55), ('RippleAmt', 'scalar', 0.25), ('Lobes', 'scalar', 6.0), ('Prog', 'scalar', 0.0), ('FieldAll', 'scalar', 0.0)], 'helpers': [('H_WP', 'MaterialExpressionWorldPosition'), ('H_CP', 'MaterialExpressionCameraPositionWS'), ('H_T', 'MaterialExpressionTime')], 'customs': [{'desc': 'SunE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': 'float3 dir = normalize(WP - CP);\nfloat el = degrees(asin(clamp(dir.z, -1.0, 1.0)));\nfloat3 sky = lerp(HorizonCol, ZenithCol, smoothstep(0.0, SkyH, el));\nsky = lerp(BelowCol, sky, smoothstep(-1.5, 0.3, el));\nfloat e = radians(SunElev);\nfloat3 sd = float3(cos(e), 0.0, sin(e));\nfloat a = degrees(acos(saturate(dot(dir, sd))));\nfloat3 R = float3(0.0, 1.0, 0.0);\nfloat3 U = normalize(cross(sd, R));\nfloat ang = atan2(dot(dir, U), dot(dir, R));\nfloat x = a / max(SunR, 0.05);\nfloat Wsum = 0.0001; float F = 0.0; float Q = 0.0; float3 C = 0;\nfloat4 Cc[3] = {Ch0, Ch1, Ch2}; float4 Ff[3] = {Fl0, Fl1, Fl2};\n{ float w = exp(-pow((x * 9.0 - 0.5) / BandSoft, 2.0)); float ck = Cc[0].x; float fk = Ff[0].x; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(0.0 / 4.0)), RimCol, saturate((0.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 1.5) / BandSoft, 2.0)); float ck = Cc[0].y; float fk = Ff[0].y; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(1.0 / 4.0)), RimCol, saturate((1.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 2.5) / BandSoft, 2.0)); float ck = Cc[0].z; float fk = Ff[0].z; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(2.0 / 4.0)), RimCol, saturate((2.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 3.5) / BandSoft, 2.0)); float ck = Cc[0].w; float fk = Ff[0].w; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(3.0 / 4.0)), RimCol, saturate((3.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 4.5) / BandSoft, 2.0)); float ck = Cc[1].x; float fk = Ff[1].x; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(4.0 / 4.0)), RimCol, saturate((4.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 5.5) / BandSoft, 2.0)); float ck = Cc[1].y; float fk = Ff[1].y; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(5.0 / 4.0)), RimCol, saturate((5.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 6.5) / BandSoft, 2.0)); float ck = Cc[1].z; float fk = Ff[1].z; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(6.0 / 4.0)), RimCol, saturate((6.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 7.5) / BandSoft, 2.0)); float ck = Cc[1].w; float fk = Ff[1].w; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(7.0 / 4.0)), RimCol, saturate((7.0 - 4.0) / 4.0)); }\n{ float w = exp(-pow((x * 9.0 - 8.5) / BandSoft, 2.0)); float ck = Cc[2].x; float fk = Ff[2].x; Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(8.0 / 4.0)), RimCol, saturate((8.0 - 4.0) / 4.0)); }\nF /= Wsum; Q /= Wsum; C /= Wsum;\nfloat xv = x + RippleAmt * Q * sin(ang * Lobes + T * 7.0) / 9.0;\nfloat disk = 1.0 - smoothstep(0.97, 1.03, xv);\nfloat core = (1.0 - smoothstep(0.0, 0.14, x)) * 0.35;\nfloat lvl = saturate(0.1 + 0.9 * F + core + 0.5 * Q);\nfloat3 sun = C * (0.55 + 0.75 * lvl + 0.6 * Q);\nfloat halo = exp(-max(x - 1.0, 0.0) * 2.5) * step(1.0, x) * 0.3 * Prog;\nfloat3 col = lerp(sky, sun, disk * lvl) + RimCol * halo;\ncol = lerp(col, FullCol, FieldAll);\nfloat m = max(col.r, max(col.g, col.b));\nreturn col / max(1.0, m);', 'inputs': ['WP', 'CP', 'T', 'Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2', 'HorizonCol', 'ZenithCol', 'BelowCol', 'CoreCol', 'MidCol', 'RimCol', 'FullCol', 'SkyH', 'SunElev', 'SunR', 'BandSoft', 'RippleAmt', 'Lobes', 'Prog', 'FieldAll']}], 'map': {'WP': 'H_WP', 'CP': 'H_CP', 'T': 'H_T'}}
# mat_builder_body.py - cuerpo generico: arma el material SPEC (parametros, helpers, Customs, salidas). Idempotente; nunca levanta.
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
FOLDER = '/Game/SoulCharger/Mechanics/Harp/Materials'
NAME = SPEC['name']
MATR = FOLDER + '/' + NAME + '.' + NAME
MAT = {'refPath': MATR}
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


def C(frm, to, tin):
    return T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': '',
                                          'to_expression': {'refPath': to}, 'to_input_name': tin})[0]


def run():
    try:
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
            S(ref, {'AdditionalOutputs': []})
            S(ref, {'Inputs': []})
            S(ref, {'Inputs': [{'inputName': n} for n in cu['inputs']]})
            n = 0
            for inp in cu['inputs']:
                src = byDesc.get(SPEC['map'][inp]) if inp in SPEC['map'] else byParam.get(inp)
                if src and C(src, ref, inp):
                    n += 1
            ok2, _ = T(MT + 'connect_to_output', {'expression': {'refPath': ref}, 'output_name': '', 'material_property': cu['out']})
            res[desc] = '%d/%d %s' % (n, len(cu['inputs']), ok2)
        out['customs'] = res
        T(MT + 'recompile', {'material_or_function': MAT})
        T(AS + 'save_assets', {'asset_paths': [FOLDER + '/' + NAME]})
        out['nparams'] = len(byParam)
        out['log'] = LOG[:20]
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': LOG[:20]}
