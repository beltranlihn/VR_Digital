CFG = {'PKG': 'MindClaroRep', 'KIND': 'sm', 'ASSET': 'SM_MindClaroRep_Floor_SC', 'FILE': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/MindClaroRep/SM_MindClaroRep_Floor_SC.fbx', 'COMBINE': True, 'TANGENTES': False, 'SRGB': True, 'NORMALMAP': False, 'BOUNDS_EXT': 2500.0}
# imp_plantilla.py (ART) — cuerpo de los scripts de importación que genera preparar_paquete.py. Arriba de esto va
# `CFG = {...}` (PKG, KIND sk|sm|tx|final, ASSET, FILE, COMBINE, TANGENTES, SRGB, NORMALMAP).
# Para ProgrammaticToolset.execute_tool_script. NO termina con result = run(). Un asset por script. IDEMPOTENTE: si el asset
# existe, no lo toca (el sandbox corre cada script dos veces). Pone los valores por defecto del FBX que necesita y los
# RESTAURA siempre. Sin colisión. Guarda solo con rutas explícitas de la carpeta del paquete. Devuelve solo claves de texto y
# valores simples. Full Precision UVs: NO (lo hace QA).
import json, time
AT = 'editor_toolset.toolsets.asset.AssetTools.'
SMT = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
SKT = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
TXT = 'editor_toolset.toolsets.texture.TextureTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
DST = '/Game/SoulCharger/ObraV7/Modelos/' + CFG['PKG']
OUTJ = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/imp_' + CFG['PKG'] + '_ue.json'
SK_DEFS = ['/Script/UnrealEd.Default__FbxImportUI:SkeletalMeshImportData', '/Script/UnrealEd.Default__FbxSkeletalMeshImportData']
SK_NEW = {'bImportMorphTargets': True, 'morphThresholdPosition': 0.0001, 'normalImportMethod': 'FBXNIM_ImportNormalsAndTangents'}
SM_DEFS = ['/Script/UnrealEd.Default__FbxImportUI:StaticMeshImportData', '/Script/UnrealEd.Default__FbxStaticMeshImportData']
SM_NEW = {'bGenerateLightmapUVs': False, 'bAutoGenerateCollision': False, 'bCombineMeshes': bool(CFG['COMBINE']),
          'normalImportMethod': 'FBXNIM_ImportNormalsAndTangents' if CFG['TANGENTES'] else 'FBXNIM_ImportNormals'}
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
    return v if isinstance(v, dict) else {}


def ref(p):
    return {'refPath': p + '.' + p.split('/')[-1]}


def existe(p):
    ok, ex = T(AT + 'exists', {'path': p}); return bool(ok and ex)


def carpeta():
    ok, lst = T(AT + 'find_assets', {'folder_path': DST, 'name': '', 'recursive': True})
    return [a for a in (lst or []) if isinstance(a, str)]


def con_defaults(defs, nuevo, fn):
    antes = {}
    for dd in defs:
        antes[dd] = js(T(OT + 'get_properties', {'instance': {'refPath': dd}, 'properties': list(nuevo)})[1])
    try:
        for dd in defs:
            for k, v in nuevo.items():
                if k in antes[dd]:
                    T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: v})})
        return fn()
    finally:
        for dd in defs:                                   # restaurar SIEMPRE
            for k in nuevo:
                if k in antes[dd]:
                    T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: antes[dd][k]})})


def guardar():
    rutas = [a.split('.')[0] for a in carpeta()]
    return T(AT + 'save_assets', {'asset_paths': rutas})[0] if rutas else 'nada'


def run():
    r = _run()
    return {str(k): (v if v is None or isinstance(v, (str, int, float, bool)) else json.dumps(v, default=str)[:1500]) for k, v in r.items()}


def _run():
    t0 = time.time(); out = {'kind': CFG['KIND'], 'asset': CFG['ASSET']}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie is not False and str(pie).lower() != 'false':
            return {'err': 'PIE corriendo: no se importa'}
        K, A = CFG['KIND'], CFG['ASSET']
        if K == 'sk':
            if existe(DST + '/' + A):
                out['estado'] = 'ya existia: no se toca'
            else:
                out['import'] = con_defaults(SK_DEFS, SK_NEW, lambda: T(SKT + 'import_file', {
                    'folder_path': DST, 'asset_name': A, 'source_file': CFG['FILE'], 'import_materials': False,
                    'import_textures': False, 'import_animations': True, 'create_physics_asset': False})[0])
        elif K == 'sm':
            antes = set(carpeta())
            if existe(DST + '/' + A):
                out['estado'] = 'ya existia: no se toca'
            else:
                out['import'] = con_defaults(SM_DEFS, SM_NEW, lambda: T(SMT + 'import_file', {
                    'folder_path': DST, 'asset_name': A, 'source_file': CFG['FILE'], 'import_materials': False,
                    'import_textures': False, 'combine_meshes': bool(CFG['COMBINE'])})[0])
            ext = float(CFG.get('BOUNDS_EXT', 0) or 0)       # margen de bounds del asset (el LEEME pide Bounds Scale ~1,2: WPO)
            if ext > 0 and existe(DST + '/' + A):
                for pr in ('PositiveBoundsExtension', 'NegativeBoundsExtension'):
                    T(OT + 'set_properties', {'instance': ref(DST + '/' + A), 'values': json.dumps({pr: {'x': ext, 'y': ext, 'z': ext}})})
                out['bounds_ext'] = T(OT + 'get_properties', {'instance': ref(DST + '/' + A), 'properties': ['PositiveBoundsExtension', 'NegativeBoundsExtension']})[1]
            nuevos = [a for a in carpeta() if a not in antes or a.split('/')[-1].startswith(A)]
            col = []
            for a in nuevos:
                if 'StaticMesh' in str(T(AT + 'get_asset_class', {'asset_path': a})[1]):
                    col.append(a.split('/')[-1] + ':' + str(T(SMT + 'remove_collisions', {'mesh': ref(a)})[0]))
            out['sin_colision'] = col
        elif K == 'tx':
            if existe(DST + '/' + A):
                out['estado'] = 'ya existia'
            else:
                out['import'] = T(TXT + 'import_file', {'folder_path': DST, 'asset_name': A, 'source_file': CFG['FILE']})[0]
            R = ref(DST + '/' + A)
            T(OT + 'set_properties', {'instance': R, 'values': json.dumps({'sRGB': bool(CFG['SRGB'])})})
            if CFG['NORMALMAP']:
                T(OT + 'set_properties', {'instance': R, 'values': json.dumps({'compressionSettings': 'TC_Normalmap'})})
            out['efectivo'] = T(OT + 'get_properties', {'instance': R, 'properties': ['sRGB', 'compressionSettings']})[1]
        elif K == 'final':
            ren = []
            for a in carpeta():
                n = a.split('/')[-1]
                if '_Anim_' in n:                         # 'SK_X_SC_Anim_SK_X_SC_Rig_A_X_Armado_SC' -> 'A_X_Armado_SC'
                    nuevo = n.split('_Rig_')[-1] if '_Rig_' in n else n.split('_Anim_')[-1]
                elif '_Piezas_SC_' in n:                  # 'SM_X_Piezas_SC_SM_X_Aro' -> 'SM_X_Aro'
                    nuevo = n.split('_Piezas_SC_')[-1]
                else:
                    continue
                if existe(DST + '/' + nuevo):
                    ren.append(n + ' -> destino ya existe'); continue
                ren.append(nuevo + ':' + str(T(AT + 'move', {'path': a, 'new_path': DST + '/' + nuevo})[0]))
            out['renombres'] = ren
            rep = {}
            for a in carpeta():
                n = a.split('/')[-1]; cls = str(T(AT + 'get_asset_class', {'asset_path': a})[1])
                if 'SkeletalMesh' in cls:
                    mt = T(SKT + 'get_morph_target_names', {'mesh': ref(a)})[1]
                    hb = T(SKT + 'get_bone_names', {'mesh': ref(a)})[1]
                    rep[n] = {'tipo': 'SK', 'bounds': T(SKT + 'get_bounds', {'mesh': ref(a)})[1],
                              'morphs': len(mt) if isinstance(mt, list) else mt, 'huesos': len(hb) if isinstance(hb, list) else hb,
                              'slots': T(SKT + 'get_material_slots', {'mesh': ref(a)})[1]}
                elif 'StaticMesh' in cls:
                    rep[n] = {'tipo': 'SM', 'bounds': T(SMT + 'get_bounds', {'mesh': ref(a)})[1],
                              'tris': T(SMT + 'get_triangle_count', {'mesh': ref(a)})[1],
                              'slots': T(SMT + 'get_material_slots', {'mesh': ref(a)})[1]}
                elif 'AnimSequence' in cls:
                    rep[n] = {'tipo': 'Anim', 'props': T(OT + 'get_properties', {'instance': ref(a), 'properties': ['sequenceLength', 'numberOfSampledFrames']})[1]}
                elif 'Texture' in cls:
                    rep[n] = {'tipo': 'Tex', 'props': T(OT + 'get_properties', {'instance': ref(a), 'properties': ['sRGB', 'compressionSettings']})[1]}
                else:
                    rep[n] = {'tipo': cls[-40:]}
            T(AT + 'write_file', {'file_path': OUTJ, 'content': json.dumps(rep, indent=1, default=str)})
            out['informe'] = OUTJ
            out['assets'] = len(rep)
            out['resumen'] = {k: (v.get('bounds') if v['tipo'] in ('SK', 'SM') else v.get('props')) for k, v in rep.items()}
        out['saved'] = guardar()
        out['seg'] = round(time.time() - t0, 1)
        out['log'] = LOG[:6]
        return out
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': json.dumps(LOG[:5])[:600]}
