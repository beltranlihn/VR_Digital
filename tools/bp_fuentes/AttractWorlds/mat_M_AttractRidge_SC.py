import json
SPEC = {'name': 'M_AttractRidge_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True}, 'params': [('Ch0', 'vector', (0, 0, 0, 0)), ('Ch1', 'vector', (0, 0, 0, 0)), ('Ch2', 'vector', (0, 0, 0, 0)), ('Ch3', 'vector', (0, 0, 0, 0)), ('Ch4', 'vector', (0, 0, 0, 0)), ('Fl0', 'vector', (0, 0, 0, 0)), ('Fl1', 'vector', (0, 0, 0, 0)), ('Fl2', 'vector', (0, 0, 0, 0)), ('Fl3', 'vector', (0, 0, 0, 0)), ('Fl4', 'vector', (0, 0, 0, 0)), ('ShadowCol', 'vector', (0.55, 0.33, 0.34, 1)), ('CrestCol', 'vector', (0.98, 0.82, 0.6, 1)), ('FogCol', 'vector', (0.93, 0.69, 0.45, 1)), ('LineCol', 'vector', (1.0, 0.62, 0.28, 1)), ('R0', 'scalar', 1800.0), ('Rpk', 'scalar', 2600.0), ('R1', 'scalar', 3400.0), ('Hmax', 'scalar', 560.0), ('AzSpan', 'scalar', 80.0), ('Az0', 'scalar', -60.0), ('Az1', 'scalar', 60.0), ('Nv', 'scalar', 17.0), ('PeakW', 'scalar', 5.0), ('AzShift', 'scalar', 0.0), ('Base', 'scalar', 0.04), ('LineW', 'scalar', 120.0), ('CrestGlow', 'scalar', 1.0), ('Prog', 'scalar', 0.0), ('FogNear', 'scalar', 1500.0), ('FogFar', 'scalar', 9000.0), ('FogMax', 'scalar', 0.6)], 'helpers': [('H_LP', 'MaterialExpressionLocalPosition'), ('H_WP', 'MaterialExpressionWorldPosition'), ('H_OP', 'MaterialExpressionObjectPositionWS'), ('H_CP', 'MaterialExpressionCameraPositionWS')], 'customs': [{'desc': 'RidgeW', 'otype': 'CMOT_Float3', 'out': 'MP_WorldPositionOffset', 'code': 'float r = length(LP.xy);\nfloat th = degrees(atan2(LP.y, LP.x)) * (AzSpan / 180.0);\nfloat S = 0.0;\n{ float d = (th - (lerp(Az0, Az1, 0.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch0.x * exp(-d * d) * step(0.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 1.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch0.y * exp(-d * d) * step(1.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 2.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch0.z * exp(-d * d) * step(2.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 3.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch0.w * exp(-d * d) * step(3.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 4.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch1.x * exp(-d * d) * step(4.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 5.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch1.y * exp(-d * d) * step(5.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 6.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch1.z * exp(-d * d) * step(6.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 7.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch1.w * exp(-d * d) * step(7.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 8.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch2.x * exp(-d * d) * step(8.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 9.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch2.y * exp(-d * d) * step(9.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 10.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch2.z * exp(-d * d) * step(10.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 11.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch2.w * exp(-d * d) * step(11.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 12.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch3.x * exp(-d * d) * step(12.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 13.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch3.y * exp(-d * d) * step(13.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 14.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch3.z * exp(-d * d) * step(14.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 15.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch3.w * exp(-d * d) * step(15.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 16.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch4.x * exp(-d * d) * step(16.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 17.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch4.y * exp(-d * d) * step(17.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 18.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch4.z * exp(-d * d) * step(18.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 19.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Ch4.w * exp(-d * d) * step(19.0, Nv - 0.5); }\nfloat H = (Base + S) * (1.0 - smoothstep(0.8 * AzSpan, AzSpan, abs(th)));\nfloat up = smoothstep(R0, Rpk, r);\nfloat dn = 1.0 - smoothstep(Rpk, R1, r);\nfloat inside = step(R0 - 60.0, r) * step(r, R1 + 60.0);\nfloat z = lerp(-800.0, Hmax * H * up * dn - 40.0, inside);\nfloat a = radians(th);\nfloat3 P = float3(r * cos(a), r * sin(a), z);\nreturn P - LP;', 'inputs': ['LP', 'Ch0', 'Ch1', 'Ch2', 'Ch3', 'Ch4', 'R0', 'Rpk', 'R1', 'Hmax', 'AzSpan', 'Az0', 'Az1', 'Nv', 'PeakW', 'AzShift', 'Base']}, {'desc': 'RidgeE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': 'float3 d = WP - OP;\nfloat r = length(d.xy);\nfloat th = degrees(atan2(d.y, d.x));\nfloat hz = saturate(d.z / max(Hmax, 1.0));\nfloat3 N = normalize(cross(ddx(WP), ddy(WP)));\nif (dot(N, CP - WP) < 0.0) N = -N;\nfloat dif = saturate(dot(N, normalize(float3(-0.35, 0.45, 0.82))));\nfloat3 c = lerp(ShadowCol, CrestCol, saturate(hz * 1.15)) * lerp(0.62, 1.1, dif);\nfloat S = 0.0;\n{ float d = (th - (lerp(Az0, Az1, 0.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl0.x * exp(-d * d) * step(0.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 1.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl0.y * exp(-d * d) * step(1.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 2.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl0.z * exp(-d * d) * step(2.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 3.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl0.w * exp(-d * d) * step(3.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 4.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl1.x * exp(-d * d) * step(4.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 5.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl1.y * exp(-d * d) * step(5.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 6.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl1.z * exp(-d * d) * step(6.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 7.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl1.w * exp(-d * d) * step(7.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 8.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl2.x * exp(-d * d) * step(8.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 9.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl2.y * exp(-d * d) * step(9.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 10.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl2.z * exp(-d * d) * step(10.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 11.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl2.w * exp(-d * d) * step(11.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 12.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl3.x * exp(-d * d) * step(12.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 13.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl3.y * exp(-d * d) * step(13.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 14.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl3.z * exp(-d * d) * step(14.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 15.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl3.w * exp(-d * d) * step(15.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 16.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl4.x * exp(-d * d) * step(16.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 17.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl4.y * exp(-d * d) * step(17.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 18.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl4.z * exp(-d * d) * step(18.0, Nv - 0.5); }\n{ float d = (th - (lerp(Az0, Az1, 19.0 / max(Nv - 1.0, 1.0)) + AzShift)) / PeakW; S += Fl4.w * exp(-d * d) * step(19.0, Nv - 0.5); }\nfloat fs = S;\nfloat ln = exp(-pow((r - Rpk) / max(LineW, 1.0), 2.0)) * smoothstep(0.02, 0.25, hz);\nc += LineCol * ln * CrestGlow * (0.3 + 1.6 * fs + Prog);\nc += LineCol * 0.3 * fs * hz;\nfloat dist = length(WP - CP);\nfloat f = saturate((dist - FogNear) / max(FogFar - FogNear, 1.0)) * FogMax;\nreturn lerp(c, FogCol, f);', 'inputs': ['WP', 'OP', 'CP', 'Fl0', 'Fl1', 'Fl2', 'Fl3', 'Fl4', 'ShadowCol', 'CrestCol', 'FogCol', 'LineCol', 'Hmax', 'Rpk', 'LineW', 'CrestGlow', 'Prog', 'Az0', 'Az1', 'Nv', 'PeakW', 'AzShift', 'FogNear', 'FogFar', 'FogMax']}], 'map': {'LP': 'H_LP', 'WP': 'H_WP', 'OP': 'H_OP', 'CP': 'H_CP'}}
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
