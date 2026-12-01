import json
# ue_place.py - (execute_tool_script) places the actors of plan_place.json in the OPEN level (Test_Arbustos). Idempotent: an
# actor whose label exists is only re-set (mesh, material, transform). Transforms in Unreal TEXT format on the root component
# (the JSON form writes only X), and read back. Never raises.
DIRP = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Arbustos/'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:160])
        return False, None


def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]


def G(ref, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': props})
    try:
        return json.loads(v) if isinstance(v, str) else v
    except BaseException:
        return None


def refp(r):
    if isinstance(r, dict) and 'refPath' in r:
        return r['refPath']
    if isinstance(r, list) and r:
        return refp(r[0])
    return None


def run():
    out = {}
    try:
        plan = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': DIRP + 'plan_place.json'}))['returnValue'])
        done = []
        for a in plan:
            ok, f = T(SC + 'find_actors', {'name': a['label'], 'tag': '', 'collision_channels': []})
            act = refp(f) if ok and f else None
            if not act:
                ok, r = T(SC + 'add_to_scene_from_asset', {'asset_path': a['mesh'], 'name': a['label'],
                                                          'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0},
                                                                    'scale': {'x': 1, 'y': 1, 'z': 1}}})
                act = refp(r)
                if act:
                    T(AT + 'set_label', {'actor': {'refPath': act}, 'label': a['label']})
            if not act:
                done.append(a['label'] + ' NO')
                continue
            ok, root = T(AT + 'get_root_component', {'actor': {'refPath': act}})
            rc = refp(root)
            if rc:
                S(rc, {'OverrideMaterials': [a['mat']]})
                S(rc, {'CastShadow': False})
                S(rc, {'relativeLocation': '(X=%.3f,Y=%.3f,Z=%.3f)' % tuple(a['loc'])})
                S(rc, {'relativeRotation': '(Pitch=0.000000,Yaw=%.3f,Roll=0.000000)' % a['yaw']})
                S(rc, {'relativeScale3D': '(X=%.4f,Y=%.4f,Z=%.4f)' % (a['scale'], a['scale'], a['scale'])})
                g = G(rc, ['relativeLocation', 'relativeScale3D'])
                done.append(a['label'] + ' ' + json.dumps(g)[:110])
            else:
                done.append(a['label'] + ' sin root')
        out['placed'] = done
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:10])
    return out
