# build_material.py - script para ProgrammaticToolset.execute_tool_script: convierte la COPIA M_BreathBlobMesh_SC
# (duplicada de /SC_Breath/Materials/M_BreathBlob_SC) en el material de la malla. Nunca levanta excepcion.
import json
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
M = '/Game/SoulCharger/MetaballMesh/Materials/M_BreathBlobMesh_SC.M_BreathBlobMesh_SC'
MAT = {'refPath': M}
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/metaball_opt/'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220])
        return False, None
def X(e):
    return M + ':MaterialExpression' + e
def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]
def C(frm, to, tin, oname=''):
    ok = T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': oname, 'to_expression': {'refPath': to}, 'to_input_name': tin})[0]
    if not ok and tin == '':
        ok = T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': oname, 'to_expression': {'refPath': to}, 'to_input_name': 'None'})[0]
    return ok
def ADD(cls, x, y):
    ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': x, 'y': y})
    return r['refPath'] if ok else None
def run():
    out = {}
    try:
        vs = execute_tool(AS + 'read_file', json.dumps({'file_path': D + 'BlobMeshVS.txt'}))['returnValue']
        ps = execute_tool(AS + 'read_file', json.dumps({'file_path': D + 'BlobMeshPS.txt'}))['returnValue']
        out['flags'] = [S(M, {'BlendMode': 'BLEND_Opaque'}), S(M, {'TwoSided': True})]
        # --- PS: Custom_0 reescrito
        cu = X('Custom_0')
        S(cu, {'Description': 'BreathBlobMeshPS', 'OutputType': 'CMOT_Float4', 'Code': ps})
        S(cu, {'Inputs': []})
        S(cu, {'Inputs': [{'inputName': n} for n in ['RayOrigin', 'PixPos', 'ParA', 'ParB', 'ParC', 'Edge', 'Flow']]})
        wp = ADD('MaterialExpressionWorldPosition', -2600, 900)
        tp = ADD('MaterialExpressionTransformPosition', -2350, 900)
        S(tp, {'TransformSourceType': 'TRANSFORMPOSSOURCE_World', 'TransformType': 'TRANSFORMPOSSOURCE_Local'})
        mu = ADD('MaterialExpressionMultiply', -2100, 900)
        c1 = [C(wp, tp, ''), C(tp, mu, 'A'), C(X('VectorParameter_2'), mu, 'B', 'RGB')]
        c2 = [C(X('Multiply_4'), cu, 'RayOrigin'), C(mu, cu, 'PixPos'), C(X('AppendVector_2'), cu, 'ParA'), C(X('AppendVector_5'), cu, 'ParB'),
              C(X('AppendVector_8'), cu, 'ParC'), C(X('ScalarParameter_23'), cu, 'Edge'), C(X('AppendVector_9'), cu, 'Flow')]
        T(MT + 'disconnect_from_output', {'material': MAT, 'material_property': 'MP_Opacity'})
        # --- VS
        lp = ADD('MaterialExpressionPreSkinnedPosition', -2600, 1300)
        uv = ADD('MaterialExpressionTextureCoordinate', -2600, 1400)
        S(uv, {'CoordinateIndex': 1})
        eg = ADD('MaterialExpressionScalarParameter', -2600, 1500)
        S(eg, {'ParameterName': 'EdgeGrow', 'DefaultValue': 0.0, 'Group': 'E - Calidad'})
        ep = ADD('MaterialExpressionScalarParameter', -2600, 1600)
        S(ep, {'ParameterName': 'EdgePixAngle', 'DefaultValue': 0.0011, 'Group': 'E - Calidad'})
        ap = ADD('MaterialExpressionAppendVector', -2350, 1550)
        cv = ADD('MaterialExpressionCustom', -1900, 1300)
        S(cv, {'Description': 'BreathBlobMeshVS', 'OutputType': 'CMOT_Float3', 'Code': vs})
        S(cv, {'Inputs': [{'inputName': n} for n in ['LP', 'UV', 'Stretch', 'ParA', 'ParB', 'ParC', 'CamL', 'EdgeG']]})
        tr = ADD('MaterialExpressionTransform', -1500, 1300)
        S(tr, {'TransformSourceType': 'TRANSFORMSOURCE_Local', 'TransformType': 'TRANSFORM_World'})
        c3 = [C(eg, ap, 'A'), C(ep, ap, 'B'), C(lp, cv, 'LP'), C(uv, cv, 'UV'), C(X('VectorParameter_2'), cv, 'Stretch', 'R'),
              C(X('AppendVector_2'), cv, 'ParA'), C(X('AppendVector_5'), cv, 'ParB'), C(X('AppendVector_8'), cv, 'ParC'),
              C(X('Multiply_4'), cv, 'CamL'), C(ap, cv, 'EdgeG'), C(cv, tr, '')]
        ok, _ = T(MT + 'connect_to_output', {'expression': {'refPath': tr}, 'output_name': '', 'material_property': 'MP_WorldPositionOffset'})
        out['conn'] = [c1, c2, c3, ok]
        out['new'] = [wp, tp, mu, lp, uv, eg, ep, ap, cv, tr]
        T(MT + 'recompile', {'material_or_function': MAT})
        out['log'] = LOG[:20]
        return out
    except BaseException as e:
        out['err'] = str(e)[:300]; out['log'] = LOG[:20]
        return out
