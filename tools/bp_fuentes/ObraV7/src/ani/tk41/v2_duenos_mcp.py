import json
# TK-41 v2 (ANI) · paso 2 de 2 · UN dueno por corrida (BPP). Domo -> SM v2 de MAT; Armado: DomoHasta 1,1, bSKConDomo true,
# DomoSocket root (releido). Compila y guarda SOLO ese BP. Regla 4: devuelve solo texto.
BPP = '/Game/SoulCharger/ObraV7/Blueprints/BP_DrawPaletteV7_SC'      # 2a corrida: /Game/SoulCharger/ObraV7/Blueprints/Lab/BP_ObjPaletaV7_SC
SM2 = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/SM_PaletteTerr4_Cupula2_SC.SM_PaletteTerr4_Cupula2_SC'
MI = None   # si MAT da un material nuevo para la v2, poner su ruta aca (si no, se deja el M_PaletteDomoV7_SC actual)
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:300])
        return False, None
def run():
    out = {}
    try:
        ok, ex = T(AS + 'exists', {'path': SM2.split('.')[0]})
        if not ex:
            return {'corte': 'no existe la SM v2 ' + SM2.split('.')[0]}
        nm = BPP.split('/')[-1]
        dom = BPP + '.' + nm + '_C:Domo_GEN_VARIABLE'
        arm = BPP + '.' + nm + '_C:Armado_GEN_VARIABLE'
        T(OT + 'set_properties', {'instance': {'refPath': dom}, 'values': json.dumps({'staticMesh': {'refPath': SM2}})})
        if MI:
            T(OT + 'set_properties', {'instance': {'refPath': dom}, 'values': json.dumps({'overrideMaterials': [{'refPath': MI}]})})
        for k, v in (('DomoHasta', 1.1), ('bSKConDomo', True), ('DomoSocket', 'root')):
            T(OT + 'set_properties', {'instance': {'refPath': arm}, 'values': json.dumps({k: v})})
        T(BT + 'compile_blueprint', {'blueprint': {'refPath': BPP + '.' + nm}})
        ok, r1 = T(OT + 'get_properties', {'instance': {'refPath': dom}, 'properties': ['staticMesh', 'overrideMaterials', 'componentTags', 'bHiddenInGame']})
        ok, r2 = T(OT + 'get_properties', {'instance': {'refPath': arm}, 'properties': ['DomoHasta', 'bSKConDomo', 'DomoSocket', 'bDomoEnDesarme']})
        out['domo'] = str(r1)[-300:]
        out['armado'] = str(r2)
        ok, s = T(AS + 'save_assets', {'asset_paths': [BPP]})
        out['save'] = str(s)
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:5])[:800]
    return out
