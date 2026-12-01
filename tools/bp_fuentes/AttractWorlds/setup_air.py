import json
# setup_air.py (2026-11-17) - configura un nivel de la segunda ronda (copia de Test_Attract_Spiral): el director en MODE con su
# AirMat; el instrumento con color por nota en la familia ambar; esconde el salar (BP_ChladniFloor_SC, el suelo nuevo va en la
# misma altura). No saca ni agrega actores: cuenta antes y despues y guarda solo si no cambio.
LEVEL = '__LEVEL__'
MODE = __MODE__
MI = '__MI__'
DBG = __DBG__
OT = 'editor_toolset.toolsets.object.ObjectTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []
def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200])
        return None
def SP(r, vals):
    for k, v in vals.items():
        T(OT + 'set_properties', {'instance': {'refPath': r}, 'values': json.dumps({k: v})})
def run():
    try:
        L = '/Game/SoulCharger/Mechanics/Harp/Maps/' + LEVEL + '.' + LEVEL + ':PersistentLevel.'
        n0 = len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or [])
        SP(L + 'BP_AttractWorld_SC_C_0', {'Mode': MODE, 'Voices': 9, 'SymStep': 0, 'bDebugNotes': DBG,
                                          'AirMat': {'refPath': '/Game/SoulCharger/Mechanics/Harp/Materials/' + MI + '.' + MI}})
        SP(L + 'BP_Harp_SC_C_0', {'NoteHueStart': 38.0, 'NoteHueRange': -32.0})
        SP(L + 'BP_ChladniFloor_SC_C_0', {'bHidden': True})
        out = {'dir': T(OT + 'get_properties', {'instance': {'refPath': L + 'BP_AttractWorld_SC_C_0'}, 'properties': ['Mode', 'Voices', 'bDebugNotes', 'AirMat']}),
               'floor': T(OT + 'get_properties', {'instance': {'refPath': L + 'BP_ChladniFloor_SC_C_0'}, 'properties': ['bHidden']})}
        n1 = len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or [])
        out['actores'] = [n0, n1]
        if n0 == n1:
            T(AS + 'save_assets', {'asset_paths': ['/Game/SoulCharger/Mechanics/Harp/Maps/' + LEVEL]})
            out['guardado'] = True
        out['log'] = LOG[:10]
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': LOG[:10]}
