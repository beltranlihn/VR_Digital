import json
# ue_mpc.py - (execute_tool_script) creates/updates MPC_ArbCampo_SC from mpc_campo.json (keeps the ids, adds missing scalars,
# never changes a value that already exists: those are Beltran's). Never raises.
DIRP = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Arbustos/'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None


def G(ref, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': props})
    try:
        return json.loads(v) if isinstance(v, str) else v
    except BaseException:
        return None


def run():
    out = {}
    try:
        sp = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': DIRP + 'mpc_campo.json'}))['returnValue'])
        ref = sp['path']; path = ref.split('.')[0]; folder, name = path.rsplit('/', 1)
        ok, ex = T(AS + 'exists', {'path': path})
        if not ex:
            out['create'] = str(T(MT + 'create_parameter_collection', {'folder_path': folder, 'asset_name': name})[0])
        g = G(ref, ['ScalarParameters'])
        cur = (g or {}).get('ScalarParameters', []) or []
        have = set(p.get('parameterName') for p in cur)
        new = [dict(p) for p in cur] + [p for p in sp['scalars'] if p['parameterName'] not in have]
        if len(new) != len(cur):
            ok, _ = T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({'ScalarParameters': new})})
            out['set'] = str(ok)
        g = G(ref, ['ScalarParameters'])
        out['now'] = [(p.get('parameterName'), p.get('defaultValue')) for p in (g or {}).get('ScalarParameters', [])]
        T(AS + 'save_assets', {'asset_paths': [path]})
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:10])
    return out
