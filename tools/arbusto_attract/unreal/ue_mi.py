import json
# ue_mi.py - (execute_tool_script) creates/updates ONE material instance from mi_values.json. Placeholder: __NAME__.
NAME = '__NAME__'
DIRP = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Arbustos/'
FOLDER = '/Game/SoulCharger/Mechanics/Arbustos/Materials'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
MI = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools.'
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None


def run():
    out = {}
    try:
        v = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': DIRP + 'mi_values.json'}))['returnValue'])[NAME]
        ref = FOLDER + '/' + NAME + '.' + NAME
        ok, ex = T(AS + 'exists', {'path': FOLDER + '/' + NAME})
        if not ex:
            out['create'] = str(T(MI + 'create', {'folder_path': FOLDER, 'asset_name': NAME, 'parent': {'refPath': v['parent']}})[0])
        n = 0
        for k, t in v.get('tex', {}).items():
            n += 1 if T(MI + 'set_texture_parameter', {'instance': {'refPath': ref}, 'name': k, 'value': {'refPath': t}})[0] else 0
        for k, c in v.get('vec', {}).items():
            n += 1 if T(MI + 'set_vector_parameter', {'instance': {'refPath': ref}, 'name': k,
                                                      'value': {'r': c[0], 'g': c[1], 'b': c[2], 'a': c[3]}})[0] else 0
        for k, s in v.get('scalar', {}).items():
            n += 1 if T(MI + 'set_scalar_parameter', {'instance': {'refPath': ref}, 'name': k, 'value': s})[0] else 0
        out['params'] = n
        T(AS + 'save_assets', {'asset_paths': [FOLDER + '/' + NAME]})
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:10])
    return out
