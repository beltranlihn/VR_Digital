import json, math
# ue_campo.py - (execute_tool_script) the bush field in the OPEN level (Test_ArbustosCampo): one actor ArbCampo_<key> per
# (form, tier) of plan_campo.json, all BP_ArbCampo_SC (its Construction Script adds an HISM from the instance variables
# Mesh / Mat / Xf: PerInstanceSMData can not be written by set_properties - text fails, JSON drops the translation).
# Idempotent: actors found by label are only re-set. Placeholder __ONLY__ = '' (all) or one key (e.g. 'ArbOlaT3').
ONLY = '__ONLY__'
DIRP = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Arbustos/'
BP = '/Game/SoulCharger/Mechanics/Arbustos/Blueprints/BP_ArbCampo_SC'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
HISM = '/Script/Engine.HierarchicalInstancedStaticMeshComponent'
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:160])
        return False, None


def refp(r):
    if isinstance(r, dict) and 'refPath' in r:
        return r['refPath']
    if isinstance(r, list) and r:
        return refp(r[0])
    return None


def xf(x, y, z, yaw, s):             # the MCP's own transform format (Rotation/Translation/Scale3D keys are ignored silently)
    return {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0.0, 'yaw': yaw, 'roll': 0.0}, 'scale': {'x': s, 'y': s, 'z': s}}


def run():
    out = {}
    try:
        plan = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': DIRP + 'plan_campo.json'}))['returnValue'])
        for key, v in plan.items():
            if ONLY and key != ONLY:
                continue
            lab = 'ArbCampo_' + key
            ok, f = T(SC + 'find_actors', {'name': lab, 'tag': '', 'collision_channels': []})
            act = refp(f) if ok and f else None
            if not act:
                ok, r = T(SC + 'add_to_scene_from_asset', {'asset_path': BP, 'name': lab,
                                                          'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0},
                                                                    'scale': {'x': 1, 'y': 1, 'z': 1}}})
                act = refp(r)
                if act:
                    T(AT + 'set_label', {'actor': {'refPath': act}, 'label': lab})
            if not act:
                out[key] = 'NO actor'
                continue
            okv = T(OT + 'set_properties', {'instance': {'refPath': act}, 'values': json.dumps(
                {'Mesh': {'refPath': v['mesh']}, 'Mat': {'refPath': v['mat']}, 'Xf': [xf(*i) for i in v['inst']]})})[0]
            ok, comps = T(AT + 'get_components', {'actor': {'refPath': act}, 'component_type': {'refPath': HISM}})
            n = -1; last = ''
            c = refp(comps)
            if c:
                ok, g = T(OT + 'get_properties', {'instance': {'refPath': c}, 'properties': ['PerInstanceSMData']})
                try:
                    d = json.loads(g)['PerInstanceSMData']; n = len(d); last = json.dumps(d[-1])[-90:]
                except BaseException:
                    pass
            out[key] = 'set=%s comps=%d n=%d/%d %s' % (okv, len(comps or []), n, len(v['inst']), last)
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:10])
    return out
