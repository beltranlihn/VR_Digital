# tk39_tmp42.py (MEC 23:40) · TK-39: plato con surcos a 0,1/0,3 s = NORMALES (ART): el morph mueve los vertices pero las normales son las del
# plato con terrazas. Arreglo: importar con NormalImportMethod = FBXNIM_ComputeNormals (UE calcula las normales, tambien de cada morph).
# NO termina con result=run(). Una fase por corrida. Sin PIE. NO toca SK_PaletteTerr4_SC salvo la fase 'preparar_reimport' (opcion B).
#  'importar'          : defaults del FBX (morphs on, umbral 0,0001, ComputeNormals) -> copia PaletaDibujo/_tmp42/SK_PaletteTerr4_SC_CN desde
#                        import_cm, con el esqueleto existente (las tomas A_PaletteTerr4_* le sirven) -> restaura defaults -> 14 morphs?, guarda.
#                        ⚠ Un error de la herramienta corta el script aunque este en try (visto 23:20 con el GLB): si 'importar' corta, correr
#                        'restaurar' enseguida.
#  'restaurar'         : defaults del FBX a los valores del proyecto (false · 0,015 · FBXNIM_ComputeNormals), releidos.
#  --- si QA pasa la hoja (0,1 / 0,3 s liso y 1,6 s comparable al aprobado) ---
#  OPCION A (sin tocar el original):
#  'mover'             : _tmp42/SK_PaletteTerr4_SC_CN -> PaletaDibujo/SK_PaletteTerr4_SC_CN (nombre definitivo). Guarda.
#  'apuntar'           : BP = 'arte' | 'ani' | 'lab': SK del componente 'SK' (BP_DrawPaletteV7_SC / BP_ObjPaletaV7_SC) o MF4_0 y MP4_0 (vista previa
#                        del lab) -> SK_PaletteTerr4_SC_CN. Neutro abierto (cambio de BP). Compila y guarda ESE BP. Una BP por corrida.
#  OPCION B (el original, en su lugar, con un clic):
#  'preparar_reimport' : en el AssetImportData de SK_PaletteTerr4_SC: NormalImportMethod = ComputeNormals (morphs y umbral ya estan). Despues
#                        alguien hace clic derecho > Reimport y elige import_cm/PaletaDibujo/SK_PaletteTerr4_SC.fbx (sourceData esta vacio).
#                        ⚠ guardar el SK solo despues del Reimport (hoy esta sucio por otra apertura).
import json, time
FASE = 'importar'
BP = 'arte'
AT = 'editor_toolset.toolsets.asset.AssetTools.'
SK = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/PaletaDibujo/SK_PaletteTerr4_SC.fbx'
PD = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo'
TMP = PD + '/_tmp42'
NOMBRE = 'SK_PaletteTerr4_SC_CN'
SKEL = PD + '/SK_PaletteTerr4_SC_Skeleton.SK_PaletteTerr4_SC_Skeleton'
ORIG = PD + '/SK_PaletteTerr4_SC.SK_PaletteTerr4_SC'
DEFS = ['/Script/UnrealEd.Default__FbxImportUI:SkeletalMeshImportData', '/Script/UnrealEd.Default__FbxSkeletalMeshImportData']
PROYECTO = {'bImportMorphTargets': False, 'morphThresholdPosition': 0.015, 'normalImportMethod': 'FBXNIM_ComputeNormals'}
PRUEBA = {'bImportMorphTargets': True, 'morphThresholdPosition': 0.0001, 'normalImportMethod': 'FBXNIM_ComputeNormals'}
NOMBRES = ['plano_terrC', 'plano_terrB', 'plano_borr', 'plano_canal'] + ['plano_enc%d' % i for i in range(9)] + ['plano_rampa']
BPS = {'arte': ('/Game/SoulCharger/ObraV7/Blueprints/BP_DrawPaletteV7_SC.BP_DrawPaletteV7_SC', ['SK']),
       'ani': ('/Game/SoulCharger/ObraV7/Blueprints/Lab/BP_ObjPaletaV7_SC.BP_ObjPaletaV7_SC', ['SK']),
       'lab': ('/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC', ['MF4_0', 'MP4_0'])}
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def poner_defaults(vals):
    leido = {}
    for dd in DEFS:
        for k, v in vals.items(): T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: v})})
        ok, g = T(OT + 'get_properties', {'instance': {'refPath': dd}, 'properties': list(vals.keys())}); leido[dd[-24:]] = g
    return leido
def importar():
    out = {'defaults_prueba': poner_defaults(PRUEBA)}
    ok, ex = T(AT + 'exists', {'path': TMP + '/' + NOMBRE})
    if not ex:
        ok, r = T(SK + 'import_file', {'folder_path': TMP, 'asset_name': NOMBRE, 'source_file': SRC, 'skeleton': {'refPath': SKEL},
                                       'import_materials': False, 'import_textures': False, 'import_animations': False, 'create_physics_asset': False})
        out['import'] = ok
    else: out['import'] = 'ya existia'
    out['defaults_restaurados'] = poner_defaults(PROYECTO)
    M = {'refPath': TMP + '/' + NOMBRE + '.' + NOMBRE}
    mt = T(SK + 'get_morph_target_names', {'mesh': M})[1]; mt = mt if isinstance(mt, list) else []
    out['morphs'] = len(mt); out['faltan'] = [x for x in NOMBRES if x not in mt]
    out['verts0'] = T(SK + 'get_vertex_count', {'mesh': M})[1]; out['caja'] = T(SK + 'get_bounds', {'mesh': M})[1]
    ok, g = T(OT + 'get_properties', {'instance': M, 'properties': ['assetImportData']})
    try:
        aid = rp(json.loads(g)['assetImportData'])
        out['aid'] = T(OT + 'get_properties', {'instance': {'refPath': aid}, 'properties': ['normalImportMethod', 'bImportMorphTargets', 'morphThresholdPosition']})[1]
    except BaseException: pass
    if mt: out['saved'] = T(AT + 'save_assets', {'asset_paths': [TMP + '/' + NOMBRE]})[0]
    return out
def mover():
    dst = PD + '/' + NOMBRE
    ok, ex = T(AT + 'exists', {'path': dst})
    if ex: return {'ya': dst}
    ok = T(AT + 'move', {'path': TMP + '/' + NOMBRE, 'new_path': dst})[0]
    return {'movida': ok, 'saved': T(AT + 'save_assets', {'asset_paths': [dst]})[0] if ok else False}
def apuntar():
    ok, cur = T(SC + 'get_current_level', {})
    if str(cur) != NEUTRO: return {'err': 'abrir el neutro (cambio de BP)', 'cur': str(cur)}
    bp, comps = BPS[BP]
    nuevo = PD + '/' + NOMBRE + '.' + NOMBRE
    ok, ex = T(AT + 'exists', {'path': PD + '/' + NOMBRE})
    if not ex: return {'err': 'primero mover'}
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': bp}})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    ya = {rp(c).split(':')[-1].replace('_GEN_VARIABLE', ''): rp(c) for c in (cs or [])}
    out = {}
    for n in comps:
        if n not in ya: out[n] = 'no esta'; continue
        T(OT + 'set_properties', {'instance': {'refPath': ya[n]}, 'values': json.dumps({'skeletalMeshAsset': {'refPath': nuevo}})})
        out[n] = T(OT + 'get_properties', {'instance': {'refPath': ya[n]}, 'properties': ['skeletalMeshAsset']})[1]
    T(BT + 'compile_blueprint', {'blueprint': {'refPath': bp}})
    out['saved'] = T(AT + 'save_assets', {'asset_paths': [bp.split('.')[0]]})[0]
    out['nota'] = 'mirar el log del compile (no avisa por aqui)'
    return out
def preparar_reimport():
    ok, g = T(OT + 'get_properties', {'instance': {'refPath': ORIG}, 'properties': ['assetImportData']})
    aid = rp(json.loads(g)['assetImportData'])
    antes = T(OT + 'get_properties', {'instance': {'refPath': aid}, 'properties': ['normalImportMethod', 'bImportMorphTargets', 'morphThresholdPosition']})[1]
    T(OT + 'set_properties', {'instance': {'refPath': aid}, 'values': json.dumps({'normalImportMethod': 'FBXNIM_ComputeNormals'})})
    despues = T(OT + 'get_properties', {'instance': {'refPath': aid}, 'properties': ['normalImportMethod', 'bImportMorphTargets', 'morphThresholdPosition']})[1]
    return {'antes': antes, 'despues': despues, 'siguiente': 'Reimport a mano con import_cm/PaletaDibujo/SK_PaletteTerr4_SC.fbx; guardar el SK despues'}
def run():
    return plano(_run())
def _run():
    t0 = time.time()
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie is not False: return {'err': 'PIE corriendo'}
        r = {'importar': importar, 'restaurar': lambda: {'defaults': poner_defaults(PROYECTO)}, 'mover': mover, 'apuntar': apuntar,
             'preparar_reimport': preparar_reimport}.get(FASE, lambda: {'err': 'FASE'})()
        r['fase'] = FASE; r['seg'] = round(time.time() - t0, 1); r['log'] = LOG[:6]
        return r
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
