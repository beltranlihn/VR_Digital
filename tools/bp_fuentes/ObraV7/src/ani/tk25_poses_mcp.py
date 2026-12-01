import json
# tk25_poses_mcp.py (ANI, TK-25) - execute_tool_script, SOLO LECTURA, con V7_Entering abierto (editor, no PIE).
# Vuelca las poses de mundo de los TargetPoints de Alma, el blob, el pacer, el PlayerStart y las dos Almas a out/ani/tk25_poses.json.
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk25_poses.json'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LABELS = ['TP_sc0_alma_in', 'TP_sc0_alma_side', 'Entering_Blob', 'PlayerStart', 'Alma_Ensayo', 'AlmaV7_Piel']
CLASES = ['/SC_Breath/Blueprints/BP_Pacer_SC.BP_Pacer_SC_C']
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else x
def run():
    out = {'actores': {}}
    try:
        ok, lv = T(ST + 'get_current_level', {})
        out['nivel'] = lv
        ok, todos = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
        out['n_actores'] = len(todos or [])
        for a in (todos or []):
            p = rp(a)
            ok, lab = T(AT + 'get_label', {'actor': {'refPath': p}})
            if lab in LABELS or 'Pacer' in str(p):
                ok, xf = T(AT + 'get_actor_transform', {'actor': {'refPath': p}})
                ok, b = T(AT + 'get_actor_bounds', {'actor': {'refPath': p}})
                out['actores'][lab] = {'ref': p, 'xf': xf, 'bounds': b}
        ok, bp = T(OT + 'get_properties', {'instance': {'refPath': out['actores'].get('Entering_Blob', {}).get('ref', '')}, 'properties': ['SizeCM', 'bMeshMode']})
        out['blob_props'] = bp
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:10]
    T(AS + 'write_file', {'file_path': OUT, 'content': json.dumps(out, indent=1)})
    return {'n': out.get('n_actores'), 'encontrados': list(out['actores'].keys()), 'fatal': out.get('fatal')}
