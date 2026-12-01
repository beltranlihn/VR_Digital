# V7-101 · importar los paquetes de ParaImportar a /Game/SoulCharger/ObraV7/Modelos/<Paquete>/
# Script para ProgrammaticToolset.execute_tool_script (plantilla safe_script.py). NO termina con `result = run()`.
# Solo CREA assets dentro de ObraV7/Modelos. No coloca actores, no guarda (el guardado va aparte, con rutas explícitas).
# Si un asset ya existe, NO lo pisa (import_file no sobrescribe): lo informa y sigue.
import json

AT = 'editor_toolset.toolsets.asset.AssetTools.'
SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
SK = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
TX = 'editor_toolset.toolsets.texture.TextureTools.'
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ParaImportar/'
# 2026-11-23 04:10: los FBX de objetos, portal y panel salen de la copia EN CM de ART (los de ParaImportar estan en metros).
SRC_CM = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/'
DST = '/Game/SoulCharger/ObraV7/Modelos/'
ERRS = []

def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        ERRS.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None

# (paquete, archivo, tipo, combine)  tipo: sk | sm | tx
PLAN = [
    ('SensorBio', 'SK_Sensor4_SC', 'sk', None),
    ('SensorBio', 'SM_Sensor4_SC', 'sm', True),
    ('SensorBio', 'SM_Sensor4Waves_SC', 'sm', True),
    ('SensorBio', 'T_Sensor4_BC', 'tx', None),
    ('SensorBio', 'T_Sensor4_N', 'tx', None),
    ('SensorBio', 'T_Sensor4_M', 'tx', None),
    ('MandoV2', 'SK_Mando2_R_SC', 'sk', None),
    ('MandoV2', 'SK_Mando2_L_SC', 'sk', None),
    ('MandoV2', 'SM_Mando2_Cuerpo_R_SC', 'sm', True),
    ('MandoV2', 'SM_Mando2_Cuerpo_L_SC', 'sm', True),
    ('MandoV2', 'SM_Mando2_Gatillo_R_SC', 'sm', True),
    ('MandoV2', 'SM_Mando2_Gatillo_L_SC', 'sm', True),
    ('MandoV2', 'SM_Mando2Perla_SC', 'sm', True),
    ('MandoV2', 'T_Mando2_BC', 'tx', None),
    ('MandoV2', 'T_Mando2_N', 'tx', None),
    ('MandoV2', 'T_Mando2_M', 'tx', None),
    ('PaletaDibujo', 'SK_PaletteTerr4_SC', 'sk', None),
    ('PaletaDibujo', 'SM_PaletteTerr4_Piezas_SC', 'sm', False),   # 11 mallas
    ('PaletaDibujo', 'T_PaletteTerr4_BC', 'tx', None),
    ('PaletaDibujo', 'T_PaletteTerr4_N', 'tx', None),
    ('PaletaDibujo', 'T_PaletteTerr4_M', 'tx', None),
    ('ContenedorHUD', 'SK_Contenedor_SC', 'sk', None),
    ('ContenedorHUD', 'SK_HUD2_SC', 'sk', None),
    ('ContenedorHUD', 'SM_Contenedor_Piezas_SC', 'sm', False),     # 5 mallas
    ('ContenedorHUD', 'SM_HUD2_Piezas_SC', 'sm', False),           # 6 mallas
    # Hall2: 11 SM + 4 texturas. Lo importo en el mismo turno porque MAT (V7-103) e INT (V7-105) dependen de él.
] + [('Hall2', 'SM_Hall2_' + n + '_SC', 'sm', True) for n in
     ['Base', 'Boveda', 'Capsula', 'Cielo', 'CirculoPiso', 'Exterior', 'Haz', 'LineasLuz', 'Piso', 'Puerta', 'Puntos']] + [
    ('Hall2', 'T_Hall2_' + n + '_Luz', 'tx', None) for n in ['Base', 'Boveda', 'Capsula', 'Piso']] + [
    ('Portal', 'SK_Portal_SC', 'sk', None),
    ('Portal', 'SM_Portal_SC', 'sm', True),
    ('Portal', 'SM_PortalMembrana_SC', 'sm', True),
    ('PanelInstr', 'SK_PanelInstr_SC', 'sk', None),
    ('PanelInstr', 'SM_PanelInstr_SC', 'sm', True)]

import_SOLO = ['SensorBio', 'MandoV2', 'PaletaDibujo', 'ContenedorHUD', 'Portal', 'PanelInstr']   # Hall2 ya entro (TK-02)

def run():
    try:
        out = []
        for pkg, name, kind, comb in PLAN:
            if import_SOLO and pkg not in import_SOLO: continue
            folder = DST + pkg
            ext = '.png' if kind == 'tx' else '.fbx'
            src = (SRC if pkg == 'Hall2' else SRC_CM) + pkg + '/' + name + ext
            ok, ex = T(AT + 'exists', {'path': folder + '/' + name})
            if ok and ex:
                out.append({'asset': name, 'estado': 'ya existia: no se toca'})
                continue
            if kind == 'sk':
                ok, refs = T(SK + 'import_file', {'folder_path': folder, 'asset_name': name, 'source_file': src,
                                                  'import_materials': False, 'import_textures': False,
                                                  'import_animations': True, 'create_physics_asset': False})
            elif kind == 'sm':
                ok, refs = T(SM + 'import_file', {'folder_path': folder, 'asset_name': name, 'source_file': src,
                                                  'import_materials': False, 'import_textures': False,
                                                  'combine_meshes': comb})
            else:
                ok, refs = T(TX + 'import_file', {'folder_path': folder, 'asset_name': name, 'source_file': src})
            out.append({'asset': name, 'ok': ok, 'refs': refs})
        return {'errores': ERRS, 'importados': out}
    except BaseException as e:
        return {'errores': ERRS + ['run() :: ' + str(e)[:300]]}
