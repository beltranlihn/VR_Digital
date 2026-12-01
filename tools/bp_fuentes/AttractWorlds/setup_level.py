import json
# setup_level.py - arma un nivel de Attracting (LEVEL) segun level_cfg.json: saca de LA COPIA la llamada, los chorros y la
# ameba; configura el instrumento y la voz del eco; coloca BP_AttractWorld_SC con su modo y referencias. Cuenta actores.
LEVEL = '__LEVEL__'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/AttractWorlds/'
LOG = []
def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200])
        return None
def names():
    return [a['refPath'] for a in (T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or [])]
def run():
    try:
        cfg = json.loads(T(AS + 'read_file', {'file_path': D + 'level_cfg.json'}))[LEVEL]
        L = '/Game/SoulCharger/Mechanics/Harp/Maps/' + LEVEL + '.' + LEVEL + ':PersistentLevel.'
        before = names()
        out = {'antes': len(before)}
        quitar = [r for r in before if r.split('.')[-1].split('_C_')[0] in ('BP_AttractCall_SC', 'BP_AttractStreams_SC', 'BP_ProtoSoul_SC')]
        for r in quitar:
            T(ST + 'remove_from_scene', {'actor': {'refPath': r}})
        out['quitados'] = [r.split('.')[-1] for r in quitar]
        for k, v in cfg['harp'].items():
            T(OT + 'set_properties', {'instance': {'refPath': L + 'BP_Harp_SC_C_0'}, 'values': json.dumps({k: v})})
        for k, v in cfg['voice'].items():
            T(OT + 'set_properties', {'instance': {'refPath': L + 'BP_Harp_SC_C_1'}, 'values': json.dumps({k: v})})
        have = [r for r in names() if r.split('.')[-1].startswith('BP_AttractWorld_SC')]
        if have:
            d = have[0]
        else:
            r = T(ST + 'add_to_scene_from_asset', {'asset_path': '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC', 'name': 'AttractWorld',
                                                     'xform': {'location': {'x': 362700, 'y': 100000, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
            d = r['refPath'] if isinstance(r, dict) else None
        out['director'] = d
        if d:
            vals = {'Mode': cfg['mode'], 'Harp': {'refPath': L + 'BP_Harp_SC_C_0'}, 'Voice': {'refPath': L + 'BP_Harp_SC_C_1'}}
            vals.update(cfg['dir'])
            for k, v in vals.items():
                T(OT + 'set_properties', {'instance': {'refPath': d}, 'values': json.dumps({k: v})})
            out['chk'] = T(OT + 'get_properties', {'instance': {'refPath': d}, 'properties': ['Mode', 'Voices', 'Harp', 'Voice', 'bDebugNotes']})
        out['harp'] = T(OT + 'get_properties', {'instance': {'refPath': L + 'BP_Harp_SC_C_0'}, 'properties': ['InstrumentType', 'SoundIndex']})
        after = names()
        out['despues'] = len(after)
        if len(after) == len(before) - len(quitar) + 1 and d:
            T(AS + 'save_assets', {'asset_paths': ['/Game/SoulCharger/Mechanics/Harp/Maps/' + LEVEL]})
            out['guardado'] = True
        out['log'] = LOG[:10]
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': LOG[:10]}
