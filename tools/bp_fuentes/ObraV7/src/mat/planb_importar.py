# planb_importar.py (MAT 19:55) · plan B de la paleta: importa SM_PaletteTerr4_Cupula_SC (ART, import_cm/PaletaDibujo/planB/)
# en ObraV7/Modelos/PaletaDibujo/. Sin lightmap UV, normales importadas; restaura los defaults del FBX pase lo que pase.
# Despues: bounds +5 cm en Z (PositiveBoundsExtension) y Full Precision UVs (si la propiedad se deja escribir).
import json, time
AT = 'editor_toolset.toolsets.asset.AssetTools.'
SMT = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/PaletaDibujo/planB/SM_PaletteTerr4_Cupula_SC.fbx'
DIRM = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo'
NOM = 'SM_PaletteTerr4_Cupula_SC'
DEFS = ['/Script/UnrealEd.Default__FbxImportUI:StaticMeshImportData', '/Script/UnrealEd.Default__FbxStaticMeshImportData']
PROPS = ['bGenerateLightmapUVs', 'normalImportMethod', 'bAutoGenerateCollision', 'bCombineMeshes']
NUEVO = {'bGenerateLightmapUVs': False, 'normalImportMethod': 'FBXNIM_ImportNormals', 'bAutoGenerateCollision': False, 'bCombineMeshes': True}
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def js(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except BaseException:
            return {}
    return v if v is not None else {}
def run():
    r = _run()
    return {k: (v if v is None or isinstance(v, (str, int, float, bool)) else json.dumps(v, default=str)[:1200]) for k, v in r.items()}
def _run():
    t0 = time.time(); out = {}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie is not False: return {'err': 'PIE corriendo'}
        antes = {}
        for dd in DEFS:
            antes[dd] = js(T(OT + 'get_properties', {'instance': {'refPath': dd}, 'properties': PROPS})[1])
            for k in NUEVO:
                if k in antes[dd]: T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: NUEVO[k]})})
        out['antes'] = antes
        ok, ex = T(AT + 'exists', {'path': DIRM + '/' + NOM})
        if ex: out['import'] = 'ya existia'
        else:
            ok, r = T(SMT + 'import_file', {'folder_path': DIRM, 'asset_name': NOM, 'source_file': SRC, 'import_materials': False,
                                             'import_textures': False, 'combine_meshes': True})
            out['import'] = ok
        for dd in DEFS:
            for k in PROPS:
                if k in antes[dd]: T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: antes[dd][k]})})
        out['restaurado'] = js(T(OT + 'get_properties', {'instance': {'refPath': DEFS[1]}, 'properties': PROPS})[1])
        ok, ex = T(AT + 'exists', {'path': DIRM + '/' + NOM})
        if not ex: out['err'] = 'no se importo'; out['log'] = LOG[:6]; return out
        M = DIRM + '/' + NOM + '.' + NOM
        T(OT + 'set_properties', {'instance': {'refPath': M}, 'values': json.dumps({'PositiveBoundsExtension': {'x': 0, 'y': 0, 'z': 5}})})
        out['bounds_ext'] = js(T(OT + 'get_properties', {'instance': {'refPath': M}, 'properties': ['PositiveBoundsExtension']})[1])
        out['verts'] = T(SMT + 'get_vertex_count', {'mesh': {'refPath': M}})[1]
        out['tris'] = T(SMT + 'get_triangle_count', {'mesh': {'refPath': M}})[1]
        out['slots'] = T(SMT + 'get_material_slots', {'mesh': {'refPath': M}})[1]
        out['caja'] = T(SMT + 'get_bounds', {'mesh': {'refPath': M}})[1]
        out['seg'] = round(time.time() - t0, 1); out['log'] = LOG[:6]
        return out
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
