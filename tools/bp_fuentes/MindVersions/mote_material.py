import json
# mote_material.py (2026-11-16) - arma M_MindMote_SC: las amebitas de las tres versiones de Mind (Test_Mind_Drift/Still/Lantern).
# Pedido (revision de Mind, 11-16): hermanas menores de la celula, en la familia violeta, OPACAS y unlit (no protoamebas de
# colores). Sombreado perla: cuerpo (Body) al centro, borde (Rim) en la silueta, una luz fija (la de Loving) y un brillo
# interno (Glow x Lit) que es lo que se enciende al mirarlas. WPO: la superficie ondula (Wob cm, fase por Seed).
# Malla: la esfera del motor. Idempotente; nunca levanta. Sin `result = run()`.
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
FOLDER = '/Game/SoulCharger/Mechanics/Mind/Materials'
NAME = 'M_MindMote_SC'
MATR = FOLDER + '/' + NAME + '.' + NAME
MAT = {'refPath': MATR}
FLAGS = {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque'}
PARAMS = [('Body', 'vector', (0.52, 0.42, 0.66, 1.0)), ('Rim', 'vector', (0.16, 0.12, 0.27, 1.0)),
          ('Glow', 'vector', (1.0, 0.86, 0.93, 1.0)), ('Lit', 'scalar', 0.0), ('Wob', 'scalar', 0.8), ('Seed', 'scalar', 0.0)]
NL = chr(10)
CODE_E = NL.join(['float3 n = normalize(N);',
                  'float ndv = saturate(dot(n, normalize(V)));',
                  'float sh = 0.5 + 0.5 * dot(n, normalize(float3(-0.55, -0.40, 0.73)));',
                  'float3 c = lerp(Rim, Body, pow(ndv, 0.7)) * lerp(0.72, 1.08, sh);',
                  'c += Glow * Lit * (0.35 + 1.4 * pow(ndv, 3.0));',
                  'return c;'])
INPUTS_E = ['N', 'V', 'Body', 'Rim', 'Glow', 'Lit']
CODE_W = NL.join(['float s = Seed * 6.2831853;',
                  'float w = sin(T * 1.7 + LP.x * 0.11 + s) * sin(T * 1.13 + LP.z * 0.09 + 1.7 * s) + 0.5 * sin(T * 2.3 + LP.y * 0.15 + 2.3 * s);',
                  'return normalize(N) * Wob * w;'])
INPUTS_W = ['N', 'LP', 'T', 'Wob', 'Seed']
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


def C(frm, fout, to, tin):
    return T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': fout,
                                          'to_expression': {'refPath': to}, 'to_input_name': tin})[0]


def run():
    try:
        return run2()
    except BaseException as e:
        return {'err': 'run :: ' + str(e)[:300], 'log': LOG}


def custom(cust, desc, code, inputs, otype, x, y):
    if desc not in cust:
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionCustom'}, 'x': x, 'y': y})
        if ok:
            cust[desc] = r['refPath']
    ref = cust.get(desc)
    if not ref:
        return None
    S(ref, {'Description': desc, 'OutputType': otype, 'Code': code})
    S(ref, {'AdditionalOutputs': []})
    S(ref, {'Inputs': []})
    S(ref, {'Inputs': [{'inputName': n} for n in inputs]})
    return ref


def run2():
    out = {}
    ok, ex = T(AS + 'exists', {'path': FOLDER + '/' + NAME})
    if not ex:
        ok, r = T(MT + 'create_material', {'folder_path': FOLDER, 'asset_name': NAME})
        out['creado'] = ok
    for k, val in FLAGS.items():
        if not S(MATR, {k: val}):
            out['flag_no_' + k] = val
    out['flags'] = G(MATR, list(FLAGS.keys()))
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
    for i, (name, kind, d) in enumerate(PARAMS):
        dv = {'r': d[0], 'g': d[1], 'b': d[2], 'a': d[3]} if kind == 'vector' else d
        vals = {'Group': 'Mote', 'DefaultValue': dv}
        if name not in byParam:
            cls = 'MaterialExpressionVectorParameter' if kind == 'vector' else 'MaterialExpressionScalarParameter'
            ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': -900, 'y': -300 + 120 * i})
            if not ok:
                continue
            vals['ParameterName'] = name
            byParam[name] = r['refPath']
        S(byParam[name], vals)

    def helper(desc, cls, xx, yy, extra=None):
        if desc in byDesc:
            return byDesc[desc]
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': xx, 'y': yy})
        if not ok:
            return None
        S(r['refPath'], {'Desc': desc})
        if extra:
            S(r['refPath'], extra)
        byDesc[desc] = r['refPath']
        return r['refPath']
    hn = helper('MM_N', 'MaterialExpressionVertexNormalWS', -900, -900)
    hv = helper('MM_V', 'MaterialExpressionCameraVectorWS', -900, -800)
    ht = helper('MM_T', 'MaterialExpressionTime', -900, -700, {'bOverride_Period': True, 'Period': 600.0})
    hlp = helper('MM_LP', 'MaterialExpressionLocalPosition', -900, -600)
    out['helpers'] = [bool(hn), bool(hv), bool(ht), bool(hlp)]
    pe = custom(cust, 'MoteE', CODE_E, INPUTS_E, 'CMOT_Float3', -400, -400)
    pw = custom(cust, 'MoteW', CODE_W, INPUTS_W, 'CMOT_Float3', -400, 0)
    if not pe or not pw:
        return {'err': 'no pude crear los Custom', 'out': out, 'log': LOG}
    ce = C(hn, '', pe, 'N') + C(hv, '', pe, 'V') + C(byParam['Body'], '', pe, 'Body') + C(byParam['Rim'], '', pe, 'Rim')
    ce += C(byParam['Glow'], '', pe, 'Glow') + C(byParam['Lit'], '', pe, 'Lit')
    cw = C(hn, '', pw, 'N') + C(hlp, '', pw, 'LP') + C(ht, '', pw, 'T') + C(byParam['Wob'], '', pw, 'Wob') + C(byParam['Seed'], '', pw, 'Seed')
    out['entradas'] = '%d/%d + %d/%d' % (ce, len(INPUTS_E), cw, len(INPUTS_W))
    out['emisivo'] = T(MT + 'connect_to_output', {'expression': {'refPath': pe}, 'output_name': '', 'material_property': 'MP_EmissiveColor'})[0]
    out['wpo'] = T(MT + 'connect_to_output', {'expression': {'refPath': pw}, 'output_name': '', 'material_property': 'MP_WorldPositionOffset'})[0]
    T(MT + 'recompile', {'material_or_function': MAT})
    out['params'] = sorted(byParam.keys())
    out['log'] = LOG[:20]
    return out
