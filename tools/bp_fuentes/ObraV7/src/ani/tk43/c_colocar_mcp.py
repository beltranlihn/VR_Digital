import json
# tk43 c_colocar (ANI): en Test_V7Morph (limpio), coloca las instancias de prueba lejos (z 11000+) y las suma a tk41_mapa.json
# para poner_mcp.py. Plato de lado (pitch 0) para que la subida de 30 cm se vea vertical en pantalla.
# Rol -> (BP, Morph, Peso, escala, pitch). Si _tmp43 trae una toma con la curva prueba_30cm, agregar ademas
# SkeletalMeshActor SingleNode (como t43, sin BP) en sus dos instantes.
BP4 = '/Game/SoulCharger/ObraV7/Blueprints/Lab/BP_PruebaMorph4V7_SC.BP_PruebaMorph4V7_SC'
BP4C = '/Game/SoulCharger/ObraV7/Blueprints/Lab/BP_PruebaMorph4CV7_SC.BP_PruebaMorph4CV7_SC'
ROLES = [('P30_0', BP4, 'prueba_30cm', 0.0, 1.0, 0.0), ('P30_1', BP4, 'prueba_30cm', 1.0, 1.0, 0.0),
         ('C4_0', BP4C, 'cuerpo_0', 0.0, 4.0, 90.0), ('C4_1', BP4C, 'cuerpo_0', 1.0, 4.0, 90.0)]
AS = 'editor_toolset.toolsets.asset.AssetTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
MAPA = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk41_mapa.json'
LOG = []
def T(name, payload):
    try:
        return execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return None
def run():
    out = {}
    try:
        lv = T(ST + 'get_current_level', {})
        if lv != '/Game/SoulCharger/ObraV7/Maps/Test_V7Morph' or T(AS + 'is_dirty', {'asset_path': lv}):
            return {'corte': 'nivel ' + str(lv)}
        txt = T(AS + 'read_file', {'file_path': MAPA})
        mapa = json.loads(txt if isinstance(txt, str) else txt['content'])
        out['n0'] = str(len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []))
        for i, (rol, bp, mo, w, s, pitch) in enumerate(ROLES):
            a = T(ST + 'add_to_scene_from_asset', {'asset_path': bp, 'name': 'M45_' + rol, 'xform': {'location': {'x': 55.0, 'y': 0.0, 'z': 11000.0 + 200 * i}, 'rotation': {'pitch': pitch, 'yaw': 0.0, 'roll': 0.0}, 'scale': {'x': s, 'y': s, 'z': s}}})
            ar = a['refPath'] if isinstance(a, dict) else str(a)
            T(OT + 'set_properties', {'instance': {'refPath': ar}, 'values': json.dumps({'Morph': mo, 'Peso': w})})
            rd = T(OT + 'get_properties', {'instance': {'refPath': ar}, 'properties': ['Morph', 'Peso']})
            mapa[rol] = ar.split('.')[-1]
            out[rol] = ar.split('.')[-1] + ' ' + json.dumps(rd)[-70:]
        out['n1'] = str(len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []))
        T(AS + 'write_file', {'file_path': MAPA, 'content': json.dumps(mapa)})
        out['save'] = str(T(AS + 'save_assets', {'asset_paths': [lv]}))
    except BaseException as e:
        out['fatal'] = str(e)[:200]
    out['log'] = ' | '.join(LOG[:4])
    return out
