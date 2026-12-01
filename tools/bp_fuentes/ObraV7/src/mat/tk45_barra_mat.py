import json
# tk45_barra_mat.py (MAT 21:47, TK-45) · la barra del escaneo RECORRE el plano: en M_ScanPlat_SC, Barra deja de ser un escalar
# plano y pasa a  Barra * exp(-((Y - BarraY)/1,4)^2)  (LEEME de PlataformaEscaneo), con Y = PreSkinnedPosition.y (ya llega al
# pixel por el VertexInterpolator VI_P) y BarraY = el parametro escalar que escribe el BP de MEC (src/mec/tk45_escaneo_gen.py:
# 'Barra' = la compuerta, 'BarraY' = la posicion en cm; los nombres coinciden).
# Lo que hace: (1) asegura el parametro BarraY (si ya esta, solo le pone grupo y default 0); (2) reescribe el codigo y las
# entradas del Custom ScanPlatPS desde out/mat/plan_scanplat.json (26 entradas, BarraY incluida) y las reconecta. NO toca
# ScanPlatVS, ni el WPO, ni los otros parametros, ni las mallas.
# IDEMPOTENTE: los parametros se buscan por nombre y el Custom por Description; correrlo 2 veces da lo mismo (MEC: cada
# execute_tool_script corre dos veces). Se pega ENTERO como `script` de execute_tool_script; la tool llama a run().
# Despues, aparte (llamadas directas, gotcha 383 + regla < 60 s):
#   MaterialTools.recompile(M_ScanPlat_SC)  -> grep del log nuevo: 'Failed to compile|missing input|error'
#   AssetTools.save_assets(['/Game/SoulCharger/ObraV7/Materials/PlataformaEscaneo/M_ScanPlat_SC'])
# Generar el plan antes: python plan_v7_mat.py  ·  prueba en seco: python dryrun_v7_mat.py (TODO OK, 26/26).
PLAN = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/mat/plan_scanplat.json'
MATR = '/Game/SoulCharger/ObraV7/Materials/PlataformaEscaneo/M_ScanPlat_SC.M_ScanPlat_SC'
SOLO = 'ScanPlatPS'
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
    try:
        return json.loads(v) if isinstance(v, str) else (v or {})
    except BaseException:
        return {}
def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]
def C(frm, fout, to, tin):
    if not frm or not to:
        return False
    return T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': fout, 'to_expression': {'refPath': to}, 'to_input_name': tin})[0]
def run():
    out = {}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie is not False:
            return {'err': 'PIE corriendo o sin respuesta: no se toca nada'}
        ok, txt = T(AS + 'read_file', {'file_path': PLAN})
        M = json.loads(txt)['materials'][0]
        if not M['material'].endswith('M_ScanPlat_SC'):
            return {'err': 'plan inesperado: ' + M['material']}
        MAT = {'refPath': MATR}
        ok, exprs = T(MT + 'get_expressions', {'material_or_function': MAT})
        byParam, byDesc, cust = {}, {}, {}
        for e in (exprs or []):
            r = e['refPath']
            cls = r.split(':')[-1]
            if 'Parameter' in cls and 'Collection' not in cls:
                v = G(r, ['ParameterName'])
                if 'ParameterName' in v:
                    byParam[v['ParameterName']] = r
            elif cls.split('_')[0] == 'MaterialExpressionCustom':
                v = G(r, ['Description'])
                if 'Description' in v:
                    cust[v['Description']] = r
            else:
                v = G(r, ['Desc'])
                if 'Desc' in v and v['Desc']:
                    byDesc[v['Desc']] = r
        out['antes'] = len(exprs or [])
        # (1) el parametro BarraY
        pb = [p for p in M['params'] if p['name'] == 'BarraY'][0]
        vals = {'Group': pb['group'], 'DefaultValue': pb['default']}
        if 'BarraY' in byParam:
            S(byParam['BarraY'], vals)
            out['BarraY'] = 'ya estaba'
        else:
            ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.MaterialExpressionScalarParameter'}, 'x': -1900, 'y': 900})
            if ok:
                vals['ParameterName'] = 'BarraY'
                S(r['refPath'], vals)
                byParam['BarraY'] = r['refPath']
                out['BarraY'] = 'creado'
        # (2) el Custom ScanPlatPS
        c = [x for x in M['customs'] if x['desc'] == SOLO][0]
        ref = cust.get(SOLO)
        if not ref:
            return {'err': 'no existe el Custom ' + SOLO + ' (correr antes el apply de MAT del paquete scanplat)', 'log': LOG[:5]}
        def src(s):
            k = s['kind']
            if k in ('param', 'tex'):
                return byParam.get(s['param']), s.get('pin', '')
            if k == 'node':
                return byDesc.get(s['desc']), s.get('pin', '')
            if k == 'custom':
                return cust.get(s['desc']), s.get('pin', '')
            return None, ''
        S(ref, {'Description': SOLO, 'OutputType': c['outputType'], 'Code': c['code']})
        S(ref, {'Inputs': []})
        S(ref, {'Inputs': [{'inputName': e['name']} for e in c['inputs']]})
        okc, fallos = 0, []
        for e in c['inputs']:
            frm, fo = src(e['src'])
            if frm and C(frm, fo, ref, e['name']):
                okc += 1
            else:
                fallos.append(e['name'])
        out[SOLO] = '%d/%d %s' % (okc, len(c['inputs']), fallos)
        out['codigo_con_gauss'] = 'barraG' in str(G(ref, ['Code']))
        ok, ex2 = T(MT + 'get_expressions', {'material_or_function': MAT})
        out['despues'] = len(ex2 or [])
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:6]
    return {k: (v if isinstance(v, (str, int, float, bool)) or v is None else json.dumps(v)[:600]) for k, v in out.items()}
