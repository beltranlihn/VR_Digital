# tk39_variantes.py (MEC 23:05) · TK-39: importar UNA variante del SK de la paleta (ART, import_cm/PaletaDibujo/variantes/) como COPIA en
# PaletaDibujo/_tmp41/, para el control causal de ANI (SetMorphTarget 0 contra 1). NO toca SK_PaletteTerr4_SC ni nada referenciado.
# NO termina con result=run(). Una variante por corrida (regla: un asset por script). Sin PIE.
# ARCHIVO = nombre del archivo en variantes/ (.fbx o .glb). El asset se llama SK_PaletaVar_<base del archivo, sanitizada>.
# FBX: defaults como TK-09/_tmp40 (bImportMorphTargets true, MorphThresholdPosition 0,0001, FBXNIM_ImportNormalsAndTangents) y se
#      RESTAURAN al final (se leen antes). GLB: entra por Interchange (su pipeline ya tiene bImportMorphTargets=True en el ini, TK-09);
#      los defaults del FBX no aplican, pero se leen/restauran igual (no cuesta).
# Antes de importar un FBX: medir los deltas fuera del editor con  python fbx_shapes.py <archivo>  (tienen que dar 0,35-0,65 cm y 3,4 la rampa).
import json, re, time
ARCHIVO = 'SK_PaletteTerr4_SC.fbx'   # variantes de ART (19:07): 'SK_PaletteTerr4_SC.fbx' (a: triangulada, sin modificadores, cm) · 'SK_PaletteTerr4_SC.glb' (b: glTF, metros)
CON_ESQUELETO = None    # None = automatico: FBX con el esqueleto de SK_PaletteTerr4_SC (como _tmp40); GLB con esqueleto propio (viene en metros)
AT = 'editor_toolset.toolsets.asset.AssetTools.'
SK = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/PaletaDibujo/variantes/'
TMP = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/_tmp41'
SKEL = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/SK_PaletteTerr4_SC_Skeleton.SK_PaletteTerr4_SC_Skeleton'
DEFS = ['/Script/UnrealEd.Default__FbxImportUI:SkeletalMeshImportData', '/Script/UnrealEd.Default__FbxSkeletalMeshImportData']
PROPS = ['bImportMorphTargets', 'morphThresholdPosition', 'normalImportMethod']
NOMBRES = ['plano_terrC', 'plano_terrB', 'plano_borr', 'plano_canal'] + ['plano_enc%d' % i for i in range(9)] + ['plano_rampa']
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def run():
    return plano(_run())
def _run():
    t0 = time.time(); out = {'archivo': ARCHIVO}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie is not False: return {'err': 'PIE corriendo'}
        base, ext = ARCHIVO.rsplit('.', 1)
        nombre = 'SK_PaletaVar_' + re.sub(r'[^A-Za-z0-9_]', '_', base) + '_' + ext.lower()   # las dos variantes se llaman igual salvo la extension
        con_esq = (ext.lower() == 'fbx') if CON_ESQUELETO is None else CON_ESQUELETO
        out['esqueleto_existente'] = con_esq
        antes = {}
        for dd in DEFS:
            ok, g = T(OT + 'get_properties', {'instance': {'refPath': dd}, 'properties': PROPS})
            antes[dd] = json.loads(g) if isinstance(g, str) else {}
        for dd in DEFS:
            for k, v in (('bImportMorphTargets', True), ('morphThresholdPosition', 0.0001), ('normalImportMethod', 'FBXNIM_ImportNormalsAndTangents')):
                T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: v})})
        ok, ex = T(AT + 'exists', {'path': TMP + '/' + nombre})
        if ex: out['import'] = 'ya existia'
        else:
            args = {'folder_path': TMP, 'asset_name': nombre, 'source_file': DIR + ARCHIVO, 'import_materials': False, 'import_textures': False,
                    'import_animations': False, 'create_physics_asset': False}
            if con_esq: args['skeleton'] = {'refPath': SKEL}
            ok, r = T(SK + 'import_file', args); out['import'] = ok
        # restaurar SIEMPRE los defaults, pase lo que pase con el import
        for dd in DEFS:
            for k in PROPS:
                if k in antes[dd]: T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: antes[dd][k]})})
            ok, g = T(OT + 'get_properties', {'instance': {'refPath': dd}, 'properties': ['bImportMorphTargets']}); out['restaurado_' + dd[-24:]] = g
        ok, ex = T(AT + 'exists', {'path': TMP + '/' + nombre})
        if not ex: out['err'] = 'no se importo (mirar log: FBXImport/Interchange)'; out['log'] = LOG[:6]; return out
        M = {'refPath': TMP + '/' + nombre + '.' + nombre}
        mt = T(SK + 'get_morph_target_names', {'mesh': M})[1]
        mt = mt if isinstance(mt, list) else []
        out['asset'] = TMP + '/' + nombre
        out['morphs'] = len(mt); out['faltan'] = [x for x in NOMBRES if x not in mt]; out['sobran'] = [x for x in mt if x not in NOMBRES]
        out['verts0'] = T(SK + 'get_vertex_count', {'mesh': M})[1]
        out['caja'] = T(SK + 'get_bounds', {'mesh': M})[1]
        out['esqueleto'] = T(SK + 'get_skeleton', {'mesh': M})[1]
        out['saved'] = T(AT + 'save_assets', {'asset_paths': [TMP + '/' + nombre]})[0]
        out['seg'] = round(time.time() - t0, 1); out['log'] = LOG[:6]
        return out
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
