import json
# fix_echo.py (2026-11-17) - Beltran: "que el echo sea el mismo sonido". La voz del eco (BP_Harp_SC_C_1) de los niveles nuevos
# venia de Test_AttractingHang con SoundIndex 0 (arpa) y RootNote 62. Se copia el sonido del hang (BP_Harp_SC_C_0) a la voz.
LEVEL = '__LEVEL__'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
P = ['InstrumentType', 'SoundIndex', 'RootNote', 'HangSteps', 'HangDecay', 'HangMetal', 'HangShimmer', 'HangT60Tilt', 'HangBodyOther']
def run():
    try:
        L = '/Game/SoulCharger/Mechanics/Harp/Maps/' + LEVEL + '.' + LEVEL + ':PersistentLevel.'
        n0 = len(execute_tool(ST + 'find_actors', json.dumps({'name': '', 'tag': '', 'collision_channels': []}))['returnValue'])
        h = json.loads(execute_tool(OT + 'get_properties', json.dumps({'instance': {'refPath': L + 'BP_Harp_SC_C_0'}, 'properties': P}))['returnValue'])
        for k in P:
            execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_Harp_SC_C_1'}, 'values': json.dumps({k: h[k]})}))
        v = json.loads(execute_tool(OT + 'get_properties', json.dumps({'instance': {'refPath': L + 'BP_Harp_SC_C_1'}, 'properties': P + ['HapticScale']}))['returnValue'])
        n1 = len(execute_tool(ST + 'find_actors', json.dumps({'name': '', 'tag': '', 'collision_channels': []}))['returnValue'])
        same = all(v[k] == h[k] for k in P)
        if same and n0 == n1:
            execute_tool(AS + 'save_assets', json.dumps({'asset_paths': ['/Game/SoulCharger/Mechanics/Harp/Maps/' + LEVEL]}))
        return {'igual': same, 'actores': [n0, n1], 'voz': {k: v[k] for k in ['SoundIndex', 'RootNote', 'HapticScale']}}
    except BaseException as e:
        return {'err': str(e)[:300]}
