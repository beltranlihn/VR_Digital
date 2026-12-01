import json
# TK-67d (ANI) · paso B · CON Test_V7Objetos ABIERTO. Driver oculto al empezar (bStartHidden true, como en la Obra V7) y la
# instancia de la voz sin aparecer al inicio. Relee y guarda SOLO el nivel (con lo que tenga sin guardar: mandos de Beltran).
L = '/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos'
PL = L + '.Test_V7Objetos:PersistentLevel.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
def T(name, payload):
    try:
        return execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        return 'ERR ' + str(e)[:200]
def run():
    o = {}
    lv = T(ST + 'get_current_level', {})
    if lv != L:
        return {'corte': 'nivel ' + str(lv)}
    o['n0'] = str(len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []))
    d = PL + 'BP_Alma_SC_C_0'
    g = PL + 'BP_AlmaGaleria_SC_C_0'
    T(OT + 'set_properties', {'instance': {'refPath': d}, 'values': json.dumps({'bStartHidden': True})})
    T(OT + 'set_properties', {'instance': {'refPath': g}, 'values': json.dumps({'bAparecerAlInicio': False})})
    T(OT + 'set_properties', {'instance': {'refPath': g}, 'values': json.dumps({'EsperaInicial': 0.5})})
    o['driver'] = str(T(OT + 'get_properties', {'instance': {'refPath': d}, 'properties': ['bStartHidden', 'Size', 'AppearTime']}))
    o['voz'] = str(T(OT + 'get_properties', {'instance': {'refPath': g}, 'properties': ['bAparecerAlInicio', 'EsperaInicial', 'Pausa', 'bVozLoop']}))
    o['n1'] = str(len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []))
    o['save'] = str(T(AS + 'save_assets', {'asset_paths': [L]}))
    return o
