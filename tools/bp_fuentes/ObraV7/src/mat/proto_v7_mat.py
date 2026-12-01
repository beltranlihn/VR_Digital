import json
# proto_v7_mat.py - MAT V7-206 (diseño V7-010): la protoameba con el sombreado mate de Alma Lab, por DUPLICADO + cirugia.
# Plan: out/mat/plan_proto.json (plan_v7_mat.py). Se pega ENTERO en execute_tool_script; la tool llama a run() (gotcha 493).
# Nunca levanta. Idempotente. NO toca M_ProtoSoul, M_ProtoSoul_HUD ni ninguna MI de hoy: solo los LEE.
# MODE = 'leer'       -> solo lectura: entradas de Emissive/Opacity/WPO y flags de los dos originales; valores de las MI a copiar
#        'duplicar'   -> AssetTools.duplicate de los dos materiales a ObraV7/Materials/ProtoSoul/
#        'cirugia'    -> en cada duplicado: parametros + nodos + Custom ProtoMattePS entre el color de hoy y el Emissive;
#                        V7 opaco (Opacity desconectada), Top translucido sin depth test con Opacity = parametro (1)
#        'instancias' -> MI nuevas (padre V7) con TODOS los valores de la MI de hoy copiados
MODE = 'leer'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
MIT = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
PLAN = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/mat/plan_proto.json'
LOG = []
def T(name, payload):
    try:
        v = execute_tool(name, json.dumps(payload))['returnValue']
        try:
            v = json.loads(json.dumps(v))
        except BaseException:
            pass
        return True, v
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
    if not frm or not to:
        return False
    return T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': fout, 'to_expression': {'refPath': to}, 'to_input_name': tin})[0]
def R(path):
    return path + '.' + path.rsplit('/', 1)[1]
def EX(path):
    ok, v = T(AS + 'exists', {'path': path})
    return bool(ok and v)
def K(d, *keys):
    """primer valor presente entre varias claves; sin .get(k, default) (el sandbox no lo admite en lo que devuelve el MCP)"""
    for k in keys:
        if k in d:
            return d[k]
    return None
def pin(v):
    """get_property_input / get_expression_inputs -> (refPath, nombre de salida). Forma real (TK-15):
    {'output_name': '', 'expression': {'refPath': ...}, 'input_name': ''}"""
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except BaseException:
            return None, ''
    if isinstance(v, list):
        v = v[0] if v else None
    if v is None or not hasattr(v, 'keys'):
        return None, ''
    e = K(v, 'expression', 'Expression', 'from_expression')
    if e is not None and hasattr(e, 'keys'):
        ref = K(e, 'refPath')
    elif isinstance(e, str):
        ref = e
    else:
        ref = K(v, 'refPath')
    out = K(v, 'output_name', 'outputName', 'OutputName')
    return ref, (out or '')
def FL():
    return ['blendMode', 'bDisableDepthTest', 'floatPrecisionMode', 'twoSided', 'shadingModel']
def run():
  try:
    ok, txt = T(AS + 'read_file', {'file_path': PLAN})
    if not ok:
        return {'err': 'no pude leer el plan', 'log': LOG}
    P = json.loads(txt)['proto']
    out = {'mode': MODE}
    if MODE == 'leer':
        for d in P['duplicados']:
            m = R(d['src'])
            out[d['src'].rsplit('/', 1)[1]] = {
                'flags': G(m, FL()),
                'emissive': T(MT + 'get_property_input', {'material': {'refPath': m}, 'material_property': 'MP_EmissiveColor'})[1],
                'opacity': T(MT + 'get_property_input', {'material': {'refPath': m}, 'material_property': 'MP_Opacity'})[1],
                'wpo': T(MT + 'get_property_input', {'material': {'refPath': m}, 'material_property': 'MP_WorldPositionOffset'})[1],
                'dst_existe': EX(d['dst'])}
        out['mis'] = {c['src'].rsplit('/', 1)[1]: G(R(c['src']), ['parent', 'scalarParameterValues', 'vectorParameterValues', 'textureParameterValues'])
                      for c in P['copias']}
    elif MODE == 'duplicar':
        for d in P['duplicados']:
            if EX(d['dst']):
                out[d['dst'].rsplit('/', 1)[1]] = 'ya existe'
            else:
                out[d['dst'].rsplit('/', 1)[1]] = T(AS + 'duplicate', {'path': d['src'], 'new_path': d['dst']})[0]
    elif MODE == 'cirugia':
        for d in P['duplicados']:
            out[d['dst'].rsplit('/', 1)[1]] = cirugia(P, d)
    elif MODE == 'instancias':
        for c in P['copias']:
            out[c['dst'].rsplit('/', 1)[1]] = copia(c)
    out['log'] = LOG[:40]
    return out
  except BaseException as e:
    return {'err': 'run :: ' + str(e)[:300], 'log': LOG}
def cirugia(P, d):
    out = {}
    MATR = R(d['dst'])
    MAT = {'refPath': MATR}
    if not EX(d['dst']):
        return {'err': 'falta el duplicado: correr MODE duplicar'}
    ok, exprs = T(MT + 'get_expressions', {'material_or_function': MAT})
    byParam, byDesc, cust = {}, {}, {}
    for e in (exprs or []):
        r = e['refPath']
        cls = r.split(':')[-1]
        if 'Parameter' in cls and 'Collection' not in cls:
            v = G(r, ['ParameterName'])
            if v:
                byParam[v['ParameterName']] = r
        elif cls.split('_')[0] == 'MaterialExpressionCustom':
            v = G(r, ['Description'])
            if v:
                cust[v['Description']] = r
        else:
            v = G(r, ['Desc'])
            if v and v.get('Desc'):
                byDesc[v['Desc']] = r
    c = P['custom']
    # 1) el color de hoy: lo que entra al Emissive, o (segunda vuelta) lo que ya entra a Alb del Custom
    old, oldpin = None, ''
    if c['desc'] in cust:
        ok, ins = T(MT + 'get_expression_inputs', {'expression': {'refPath': cust[c['desc']]}})
        if isinstance(ins, list):
            for i in ins:
                if hasattr(i, 'keys') and K(i, 'input_name', 'inputName', 'name') == 'Alb':
                    old, oldpin = pin(i)
    if not old:
        old, oldpin = pin(T(MT + 'get_property_input', {'material': MAT, 'material_property': 'MP_EmissiveColor'})[1])
    out['color_de_hoy'] = [old.split(':')[-1] if old else None, oldpin]
    if not old:
        return dict(out, err='no encontre la entrada del Emissive: no se toca nada')
    # 2) parametros y nodos nuevos
    for i, p in enumerate(P['params']):
        if p['name'] in byParam:
            continue
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionScalarParameter'}, 'x': 600, 'y': 400 + 120 * i})
        if ok:
            S(r['refPath'], {'ParameterName': p['name'], 'Group': p['group'], 'DefaultValue': p['default']})
            byParam[p['name']] = r['refPath']
    for k, h in enumerate(P['nodes']):
        if h['desc'] in byDesc:
            continue
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + h['cls']}, 'x': 600, 'y': -900 + 90 * k})
        if ok:
            pr = dict(h['props'])
            pr['Desc'] = h['desc']
            S(r['refPath'], pr)
            byDesc[h['desc']] = r['refPath']
    if c['desc'] not in cust:
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionCustom'}, 'x': 900, 'y': -200})
        if not ok:
            return dict(out, err='no se pudo crear el Custom')
        cust[c['desc']] = r['refPath']
    ref = cust[c['desc']]
    S(ref, {'Description': c['desc'], 'OutputType': c['outputType'], 'Code': c['code']})
    S(ref, {'Inputs': []})
    S(ref, {'Inputs': [{'inputName': e['name']} for e in c['inputs']]})
    okc, fallos = 0, []
    for e in c['inputs']:
        s = e['src']
        if s['kind'] == 'viejo':
            frm, fo = old, oldpin
        elif s['kind'] == 'param':
            frm, fo = byParam.get(s['param']), s.get('pin', '')
        else:
            frm, fo = byDesc.get(s['desc']), s.get('pin', '')
        if frm and C(frm, fo, ref, e['name']):
            okc += 1
        else:
            fallos.append(e['name'])
    out['entradas'] = '%d de %d' % (okc, len(c['inputs']))
    out['fallos'] = fallos
    if fallos:
        return dict(out, err='entradas sin conectar: el Emissive NO se cambia')
    out['emissive'] = T(MT + 'connect_to_output', {'expression': {'refPath': ref}, 'output_name': '', 'material_property': 'MP_EmissiveColor'})[0]
    if d['opaco']:
        S(MATR, {'blendMode': 'BLEND_Opaque'})
        out['opacity'] = T(MT + 'disconnect_from_output', {'material': MAT, 'material_property': 'MP_Opacity'})[0]
    else:
        out['opacity'] = T(MT + 'connect_to_output', {'expression': {'refPath': byParam.get('Opacity')}, 'output_name': '', 'material_property': 'MP_Opacity'})[0]
    out['flags'] = G(MATR, FL())
    out['wpo_intacto'] = pin(T(MT + 'get_property_input', {'material': MAT, 'material_property': 'MP_WorldPositionOffset'})[1])[0] is not None
    return out
def valores(lst, key):
    """[{parameterInfo:{name}, parameterValue}] -> {name: valor}; tolera mayusculas y formas planas."""
    res = {}
    for it in (lst or []):
        if not isinstance(it, dict):
            continue
        info = it.get('parameterInfo') or it.get('ParameterInfo') or {}
        n = info.get('name') or info.get('Name') or it.get('name')
        v = it.get(key) if key in it else it.get(key[0].upper() + key[1:])
        if n is not None and v is not None:
            res[str(n)] = v
    return res
def copia(c):
    src = G(R(c['src']), ['scalarParameterValues', 'vectorParameterValues', 'textureParameterValues'])
    if src is None:
        return 'no pude leer ' + c['src']
    folder, name = c['dst'].rsplit('/', 1)
    if not EX(c['dst']):
        ok, r = T(MIT + 'create', {'folder_path': folder, 'asset_name': name, 'parent': {'refPath': R(c['parent'])}})
        if not ok:
            return 'fallo al crear'
    ref = {'refPath': R(c['dst'])}
    sc = valores(src.get('scalarParameterValues'), 'parameterValue')
    ve = valores(src.get('vectorParameterValues'), 'parameterValue')
    tx = valores(src.get('textureParameterValues'), 'parameterValue')
    n = 0
    for k, v in sc.items():
        n += T(MIT + 'set_scalar_parameter', {'instance': ref, 'name': k, 'value': v})[0]
    for k, v in ve.items():
        n += T(MIT + 'set_vector_parameter', {'instance': ref, 'name': k, 'value': v})[0]
    for k, v in tx.items():
        n += T(MIT + 'set_texture_parameter', {'instance': ref, 'name': k, 'value': v if isinstance(v, dict) else {'refPath': v}})[0]
    return {'copiados': '%d de %d' % (n, len(sc) + len(ve) + len(tx)), 'escalares': sc, 'vectores': sorted(ve)}
