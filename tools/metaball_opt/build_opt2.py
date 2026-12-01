# build_opt2.py - cuerpo para ProgrammaticToolset.execute_tool_script (NO correr con Python local).
# Paso previo (llamada directa): AssetTools.duplicate(M_BreathBlobMesh_Opt_SC -> M_BreathBlobMesh_Opt2_SC).
# Convierte la copia en Opt2 (arreglo de costuras):
#   VS (Custom_5): BlobMeshVS_Opt2 (la malla pasa el borde de su celda 'Ov' = SeamOverlap u y solapa con la vecina)
#   PS (Custom_0): BlobMeshPS_Opt2 (Newton por el rayo de vista sobre el campo global, 'Seam' = SeamSteps pasos)
# Parametros nuevos (E - Calidad): SeamOverlap 2.0 · SeamSteps 2.0 (0 = como Opt).
import json
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
M = '/Game/SoulCharger/MetaballMesh/Materials/M_BreathBlobMesh_Opt2_SC.M_BreathBlobMesh_Opt2_SC'
MAT = {'refPath': M}
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/metaball_opt/'
LOG = []


def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None


def X(e):
    return M + ':MaterialExpression' + e


def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]


def C(frm, to, tin, oname=''):
    return T(MT + 'connect_expressions', {'from_expression': {'refPath': frm}, 'from_output_name': oname,
                                          'to_expression': {'refPath': to}, 'to_input_name': tin})[0]


def ADD(cls, x, y):
    ok, r = T(MT + 'add_expression', {'material_or_function': MAT, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': x, 'y': y})
    return r['refPath'] if ok else None


def run():
    out = {}
    try:
        if execute_tool('EditorToolset.EditorAppToolset.IsPIERunning', '{}')['returnValue']:
            return {'err': 'PIE'}
        vs = execute_tool(AS + 'read_file', json.dumps({'file_path': D + 'BlobMeshVS_Opt2.txt'}))['returnValue']
        ps = execute_tool(AS + 'read_file', json.dumps({'file_path': D + 'BlobMeshPS_Opt2.txt'}))['returnValue']
        ov = ADD('MaterialExpressionScalarParameter', -2600, 1700)
        S(ov, {'ParameterName': 'SeamOverlap', 'DefaultValue': 2.0, 'Group': 'E - Calidad'})
        se = ADD('MaterialExpressionScalarParameter', -2600, 1800)
        S(se, {'ParameterName': 'SeamSteps', 'DefaultValue': 2.0, 'Group': 'E - Calidad'})
        cv = X('Custom_5')
        S(cv, {'Code': vs})
        S(cv, {'Inputs': []})
        S(cv, {'Inputs': [{'inputName': n} for n in ['LP', 'UV', 'Stretch', 'ParA', 'ParB', 'ParC', 'CamL', 'EdgeG', 'Ov']]})
        out['vs'] = [C(X('PreSkinnedPosition_0'), cv, 'LP'), C(X('TextureCoordinate_0'), cv, 'UV'), C(X('VectorParameter_2'), cv, 'Stretch', 'R'),
                     C(X('AppendVector_2'), cv, 'ParA'), C(X('AppendVector_5'), cv, 'ParB'), C(X('AppendVector_8'), cv, 'ParC'),
                     C(X('Multiply_4'), cv, 'CamL'), C(X('AppendVector_10'), cv, 'EdgeG'), C(ov, cv, 'Ov')]
        cu = X('Custom_0')
        S(cu, {'Code': ps})
        S(cu, {'Inputs': []})
        S(cu, {'Inputs': [{'inputName': n} for n in ['RayOrigin', 'PixPos', 'ParA', 'ParB', 'ParC', 'Edge', 'Flow', 'Seam']]})
        out['ps'] = [C(X('Multiply_4'), cu, 'RayOrigin'), C(X('Multiply_6'), cu, 'PixPos'), C(X('AppendVector_2'), cu, 'ParA'),
                     C(X('AppendVector_5'), cu, 'ParB'), C(X('AppendVector_8'), cu, 'ParC'), C(X('ScalarParameter_23'), cu, 'Edge'),
                     C(X('AppendVector_9'), cu, 'Flow'), C(se, cu, 'Seam')]
        out['wpo'] = T(MT + 'get_property_input', {'material': MAT, 'material_property': 'MP_WorldPositionOffset'})[1]
        T(MT + 'recompile', {'material_or_function': MAT})
        out['log'] = LOG[:10]
        return out
    except BaseException as e:
        out['err'] = str(e)[:300]
        out['log'] = LOG[:10]
        return out
