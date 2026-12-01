import json
# tk53_ameba_quest.py (MAT, TK-53c) · la ameba para el Quest (MindClaro LEEME §10) + las correcciones del claro (§11).
# Se pega ENTERO como script de execute_tool_script, una vez por MODE (cada llamada < 60 s). Idempotente. Sin PIE, sin nivel.
#   MODE = 'rts'      -> RT_AmebaSurfaceA/B/C_SC: 256 x 128 RTF_RGBA32f, Nearest, Clamp, sin mips, clear 0 (duplicados de
#                        RT_AmebaSkeleton_SC, que ya existe) + M_AmebaSkeleton_SC en MFPM_Full. Se releen.
#   MODE = 'amebaq'   -> M_AmebaBake_SC, M_AmebaQ_SC, M_AmebaQMotes_SC (plan_amebaq.json). Requiere los RT y T_AmebaAttrLite_SC.
#   MODE = 'claro'    -> M_MindClaro_SC (parametro nuevo AdvancePulseCm -> entrada AdvanceCm del Custom ClaroPS; el WPO sigue con
#                        AdvanceCm) y M_MindClaroSky_SC (ClaroSkyPS corregido: normalize((WP - Cam) * 0.001)) (plan_mindclaro.json).
# Despues (llamadas directas): recompile de M_AmebaBake_SC, M_AmebaQ_SC, M_AmebaQMotes_SC, M_AmebaSkeleton_SC, M_MindClaro_SC,
# M_MindClaroSky_SC (leer el log: los errores van TAL CUAL a Mind) y save_assets SOLO de esos 6 + los 3 RT.
#
# LO QUE ESCRIBE EL BP (INT) — §10.3:
#   BeginPlay: esqueleto (MID_Skeleton: Activity, ShapeClock, RowFlip 0) -> Draw Material to RT_AmebaSkeleton_SC; MID_Bake (Clock =
#     ShapeClock, Attr = la textura de LA MALLA usada: T_AmebaAttrLite_SC con SM_AmebaQLite_SC, T_AmebaAttr_SC con SM_AmebaQ_SC)
#     -> Draw Material to Render Target ENTERO en A, B y C.
#   Tick: ShapeClock y act como §9.5. Si Phase == 0: rotar A <- B, B <- C, C <- A viejo; MID_Skeleton (Activity, ShapeClock) -> Draw
#     al RT del esqueleto; MID_Bake.Clock = ShapeClock. Siempre: filas = 128/N, y0 = Phase*filas; Begin Draw Canvas to Render Target (C)
#     -> Draw Material (MID_Bake, Screen Position (0, y0), Screen Size (256, filas), Coordinate Position (0,0), Size (1,1)) -> End Draw.
#     MID_AmebaQ y MID_AmebaQMotes: SurfA = A, SurfB = B (Texture Object -> SetTextureParameterValue), Blend = Phase / N.
#     MID_AmebaQMotes: Clock = ShapeClock (el VIVO). Phase = (Phase + 1) mod N. N empieza en 8 (1, 2, 4, 8 o 16).
#   Claro (§11.2): cada cuadro, en M_MindClaro_SC: PulseGapCm (800 por defecto; lo escribe SOLO el BP) y AdvancePulseCm =
#     fmod(AdvanceCm, max(PulseGapCm, 50)), ademas de AdvanceCm (WPO) y los efectivos de §4 (SwellAmt, PulseAmt, GlowAmt, HazeGlow,
#     FogDistCm, Ph).
MODE = 'rts'
D = '/Game/SoulCharger/ObraV7/Materials/MindClaro/'
PLANDIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/mat/plan_'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []
RTP = {'SizeX': 256, 'SizeY': 128, 'RenderTargetFormat': 'RTF_RGBA32f', 'bAutoGenerateMips': False, 'AddressX': 'TA_Clamp',
       'AddressY': 'TA_Clamp', 'Filter': 'TF_Nearest', 'ClearColor': {'r': 0.0, 'g': 0.0, 'b': 0.0, 'a': 0.0}}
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
def rts():
    out = {}
    for k in 'ABC':
        dst = D + 'RT_AmebaSurface%s_SC' % k
        if not EX(dst):
            out['dup' + k] = T(AS + 'duplicate', {'path': D + 'RT_AmebaSkeleton_SC', 'new_path': dst})[0]
        r = R(dst)
        for p, v in RTP.items():
            S(r, {p: v})
        out[k] = G(r, list(RTP.keys()) + ['SRGB'])
    sk = R(D + 'M_AmebaSkeleton_SC')
    S(sk, {'floatPrecisionMode': 'MFPM_Full'})
    out['skeleton'] = G(sk, ['floatPrecisionMode'])
    return out
def run():
  try:
    ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if pie is not False:
        return {'err': 'PIE'}
    if MODE == 'rts':
        out = rts()
    else:
        pkg, only = {'amebaq': ('amebaq', ['M_AmebaBake_SC', 'M_AmebaQ_SC', 'M_AmebaQMotes_SC']),
                     'claro': ('mindclaro', ['M_MindClaro_SC', 'M_MindClaroSky_SC'])}[MODE]
        ok, txt = T(AS + 'read_file', {'file_path': PLANDIR + pkg + '.json'})
        plan = json.loads(txt)
        out = {}
        for M in plan['materials']:
            nm = M['material'].rsplit('/', 1)[1]
            if nm in only:
                out[nm] = master(M)
                out[nm + '_prec'] = G(R(M['material']), ['floatPrecisionMode'])
    out['log'] = list(LOG[:12])
    return {k: json.dumps(v)[:600] for k, v in out.items()}
  except BaseException as e:
    return {'err': 'run :: ' + str(e)[:300], 'log': json.dumps(LOG[:5])}
def master(M):
    out = {}
    MATP = M['material']
    folder, NAME = MATP.rsplit('/', 1)
    MATR = R(MATP)
    MAT = {'refPath': MATR}
    if not EX(MATP):
        ok, r = T(MT + 'create_material', {'folder_path': folder, 'asset_name': NAME})
        out['creado'] = ok
        if not ok:
            return out
    S(MATR, M['flags'])
    ok, exprs = T(MT + 'get_expressions', {'material_or_function': MAT})
    byParam, byDesc, cust = {}, {}, {}
    for e in (exprs or []):
        r = e['refPath']
        cls = r.split(':')[-1]
        if 'Parameter' in cls and 'Collection' not in cls:
            v = G(r, ['ParameterName'])
            if v:
                byParam[v['ParameterName']] = r
        elif cls.split('_')[0] == 'MaterialExpressionCustom':          # no CustomPrimitiveData
            v = G(r, ['Description'])
            if v:
                cust[v['Description']] = r
        else:
            v = G(r, ['Desc'])
            if v and v.get('Desc'):
                byDesc[v['Desc']] = r
    n = 0
    for i, p in enumerate(M['params']):
        if p['kind'] == 'vector':
            d = p['default']
            vals = {'Group': p['group'], 'DefaultValue': {'r': d[0], 'g': d[1], 'b': d[2], 'a': d[3]}}
            cls = 'MaterialExpressionVectorParameter'
        elif p['kind'] == 'texobj':     # Texture Object Parameter (entra a un Custom como Texture2D; p. ej. un RT leido con .Load)
            vals = {'Group': p['group'], 'Texture': {'refPath': R(p['default'])}, 'SamplerType': p.get('sampler', 'SAMPLERTYPE_LinearColor')}
            cls = 'MaterialExpressionTextureObjectParameter'
        else:
            vals = {'Group': p['group'], 'DefaultValue': p['default']}
            vals.update(p.get('props', {}))
            cls = 'MaterialExpressionScalarParameter'
        if p['name'] in byParam:
            S(byParam[p['name']], vals)
            continue
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': -1600 + (i // 14) * 300, 'y': -800 + (i % 14) * 120})
        if not ok:
            continue
        vals['ParameterName'] = p['name']
        S(r['refPath'], vals)
        byParam[p['name']] = r['refPath']
        n += 1
    out['params_nuevos'] = n
    def helper(desc, cls, props, xx, yy):
        if desc in byDesc:
            if props:
                S(byDesc[desc], props)
            return byDesc[desc]
        ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': xx, 'y': yy})
        if not ok:
            return None
        pr = dict(props)
        pr['Desc'] = desc
        S(r['refPath'], pr)
        byDesc[desc] = r['refPath']
        return r['refPath']
    for k, h in enumerate(M.get('nodes', [])):
        helper(h['desc'], h['cls'], h['props'], -1300, -1500 + 90 * k)
    tex = {}
    for k, t in enumerate(M.get('textures', [])):
        uvh = byDesc.get('UV%d' % t['uv']) or helper('UV%d' % t['uv'], 'MaterialExpressionTextureCoordinate', {'CoordinateIndex': t['uv']}, -1300, -1700)
        vals = {'Group': t['group'], 'Texture': {'refPath': R(t['default'])}, 'SamplerType': t['sampler']}
        if t['name'] in byParam:
            S(byParam[t['name']], vals)
            tex[t['name']] = byParam[t['name']]
        else:
            ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionTextureSampleParameter2D'}, 'x': -1000, 'y': -1900 - 260 * k})
            if not ok:
                continue
            vals['ParameterName'] = t['name']
            S(r['refPath'], vals)
            tex[t['name']] = r['refPath']
            byParam[t['name']] = r['refPath']
        C(uvh, '', tex[t['name']], 'UVs')
    def src(s):
        k = s['kind']
        if k == 'param':
            return byParam.get(s['param']), s.get('pin', '')
        if k == 'tex':
            return tex.get(s['param']), s['pin']
        if k == 'node':
            return byDesc.get(s['desc']), s.get('pin', '')
        if k == 'custom':
            return cust.get(s['desc']), s.get('pin', '')
        return None, ''
    res = {}
    for j, c in enumerate(M['customs']):
        d = c['desc']
        if d not in cust:
            ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionCustom'}, 'x': -300, 'y': -200 - 500 * j})
            if not ok:
                res[d] = 'no se pudo crear'
                continue
            cust[d] = r['refPath']
        ref = cust[d]
        S(ref, {'Description': d, 'OutputType': c['outputType'], 'Code': c['code']})
        S(ref, {'AdditionalOutputs': []})
        if c.get('additionalOutputs'):
            S(ref, {'AdditionalOutputs': c['additionalOutputs']})
        S(ref, {'Inputs': []})
        S(ref, {'Inputs': [{'inputName': e['name']} for e in c['inputs']]})
        okc, fallos = 0, []
        for e in c['inputs']:
            frm, fo = src(e['src'])
            if frm and C(frm, fo, ref, e['name']):
                okc += 1
            else:
                fallos.append(e['name'])
        res[d] = {'entradas': len(c['inputs']), 'conectadas': okc, 'fallos': fallos}
    out['customs'] = res
    lk = []
    for L in M.get('links', []):
        frm, fo = src(L['from'])
        lk.append(C(frm, fo, byDesc.get(L['to']), L['pin']))
    out['enlaces'] = '%d de %d' % (sum(1 for x in lk if x), len(lk))
    so = []
    for o in M['outputs']:
        frm, fo = src(o['from'])
        so.append(bool(frm) and T(MT + 'connect_to_output', {'expression': {'refPath': frm}, 'output_name': fo, 'material_property': o['prop']})[0])
    out['salidas'] = '%d de %d' % (sum(1 for x in so if x), len(so))
    want = set(p['name'] for p in M['params']) | set(t['name'] for t in M.get('textures', []))
    out['params_sobrantes'] = sorted(x for x in byParam if x not in want)
    out['flags'] = G(MATR, list(M['flags'].keys()))
    return out
