# tk44_importar.py (MEC 21:40) · TK-44: importar la plataforma de escaneo de ART (import_cm/PlataformaEscaneo/, EN CM: escala 1,0,
# coordenada maxima 29 cm = 58/2) a /Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/. UN asset por corrida (PASO). Sin PIE.
# NO termina con result=run(). Pasos: 'sk' (SK + morphs + tomas; defaults del FBX puestos y RESTAURADOS) · 'sm' · 'aros' · 'tex'
# (sRGB off + Grayscale) · 'tomas' (lista las AnimSequence y renombra a A_ScanPlat_Armado_SC / A_ScanPlat_Desarmado_SC).
import json, time
PASO = 'sk'
AT = 'editor_toolset.toolsets.asset.AssetTools.'
SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
SK = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
TX = 'editor_toolset.toolsets.texture.TextureTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/PlataformaEscaneo/'
DST = '/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo'
DEFS = ['/Script/UnrealEd.Default__FbxImportUI:SkeletalMeshImportData', '/Script/UnrealEd.Default__FbxSkeletalMeshImportData']
PROPS = ['bImportMorphTargets', 'morphThresholdPosition', 'normalImportMethod']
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
def existe(nombre):
    ok, ex = T(AT + 'exists', {'path': DST + '/' + nombre}); return bool(ok and ex)
def _run():
    t0 = time.time(); out = {'paso': PASO}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie is not False and str(pie).lower() != 'false': return {'err': 'PIE corriendo: no se importa'}
        if PASO == 'sk':
            n = 'SK_ScanPlat_SC'
            if existe(n): return {'estado': 'ya existia: no se toca'}
            antes = {}
            for dd in DEFS:
                ok, g = T(OT + 'get_properties', {'instance': {'refPath': dd}, 'properties': PROPS})
                antes[dd] = json.loads(g) if isinstance(g, str) else (g if isinstance(g, dict) else {})
            out['antes'] = antes
            for dd in DEFS:
                for k, v in (('bImportMorphTargets', True), ('morphThresholdPosition', 0.0001), ('normalImportMethod', 'FBXNIM_ImportNormalsAndTangents')):
                    T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: v})})
            ok, refs = T(SK + 'import_file', {'folder_path': DST, 'asset_name': n, 'source_file': SRC + n + '.fbx', 'import_materials': False,
                                              'import_textures': False, 'import_animations': True, 'create_physics_asset': False})
            out['import'] = ok; out['refs'] = refs
            for dd in DEFS:   # restaurar SIEMPRE
                for k in PROPS:
                    if k in antes[dd]: T(OT + 'set_properties', {'instance': {'refPath': dd}, 'values': json.dumps({k: antes[dd][k]})})
                out['restaurado_' + dd[-26:]] = T(OT + 'get_properties', {'instance': {'refPath': dd}, 'properties': PROPS})[1]
            if not existe(n): out['err'] = 'no se importo'; out['log'] = LOG[:6]; return out
            M = {'refPath': DST + '/' + n + '.' + n}
            mt = T(SK + 'get_morph_target_names', {'mesh': M})[1]
            out['morphs'] = len(mt) if isinstance(mt, list) else mt
            out['huesos'] = T(SK + 'get_bone_names', {'mesh': M})[1]
            out['caja'] = T(SK + 'get_bounds', {'mesh': M})[1]
            out['anims'] = T(AT + 'find_assets', {'folder_path': DST, 'name': '*', 'asset_type': 'AnimSequence'})[1]
        elif PASO in ('sm', 'aros'):
            n = 'SM_ScanPlat_SC' if PASO == 'sm' else 'SM_ScanPlatAros_SC'
            if existe(n): return {'estado': 'ya existia: no se toca'}
            ok, refs = T(SM + 'import_file', {'folder_path': DST, 'asset_name': n, 'source_file': SRC + n + '.fbx', 'import_materials': False,
                                              'import_textures': False, 'combine_meshes': True})
            out['import'] = ok; out['refs'] = refs
            out['caja'] = T('editor_toolset.toolsets.static_mesh.StaticMeshTools.get_bounds', {'mesh': {'refPath': DST + '/' + n + '.' + n}})[1]
        elif PASO == 'tex':
            n = 'T_ScanPlat_Manos'
            if not existe(n):
                ok, refs = T(TX + 'import_file', {'folder_path': DST, 'asset_name': n, 'source_file': SRC + n + '.png'}); out['import'] = ok
            R = {'refPath': DST + '/' + n + '.' + n}
            T(OT + 'set_properties', {'instance': R, 'values': json.dumps({'sRGB': False})})
            T(OT + 'set_properties', {'instance': R, 'values': json.dumps({'compressionSettings': 'TC_Grayscale'})})
            out['efectivo'] = T(OT + 'get_properties', {'instance': R, 'properties': ['sRGB', 'compressionSettings']})[1]
            out['tam'] = T(TX + 'get_size', {'texture': R})[1]
        elif PASO == 'tomas':
            ok, an = T(AT + 'find_assets', {'folder_path': DST, 'name': '*', 'asset_type': 'AnimSequence'})
            out['antes'] = an
            for a in (an if isinstance(an, list) else []):
                p = a if isinstance(a, str) else (a.get('refPath') if isinstance(a, dict) else str(a))
                base = p.split('/')[-1].split('.')[0]
                low = base.lower()
                dst = 'A_ScanPlat_Armado_SC' if 'desarm' not in low and 'armad' in low else ('A_ScanPlat_Desarmado_SC' if 'desarm' in low else None)
                if dst and base != dst and not existe(dst):
                    out['mover_' + base] = T(AT + 'move', {'path': DST + '/' + base, 'new_path': DST + '/' + dst})[0]
            out['despues'] = T(AT + 'find_assets', {'folder_path': DST, 'name': '*', 'asset_type': 'AnimSequence'})[1]
        # guardar SOLO los assets de la carpeta de este paso (nunca save_assets([]))
        ok, todos = T(AT + 'find_assets', {'folder_path': DST, 'name': '*'})
        rutas = []
        for a in (todos if isinstance(todos, list) else []):
            p = a if isinstance(a, str) else (a.get('refPath') if isinstance(a, dict) else str(a))
            rutas.append(p.split('.')[0])
        if rutas: out['saved'] = T(AT + 'save_assets', {'asset_paths': rutas})[0]
        out['seg'] = round(time.time() - t0, 1); out['log'] = LOG[:6]
        return out
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
