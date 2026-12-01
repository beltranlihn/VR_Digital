import json
# setup_level.py (2026-11-16) - arma un nivel de las tres versiones de Mind a partir de su copia de Test_Feed:
# saca de LA COPIA el director de Feed y sus 6 protoamebas, acerca la ameba (195, 0, 82: ~11 grados bajo los ojos) y coloca
# BP_MindDirector_SC con su modo y las referencias. LEVEL / MODE / OVR se reemplazan antes de mandarlo. Nunca levanta.
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
LEVEL = 'Test_Mind_Lantern'
MODE = 2
OVR = {'MoteCount': 10, 'MoteDark': 0.22, 'ShrinkBy': 0.15, 'bWords': False, 'FillMotes': 8.0, 'MoteSize': 0.09}
LOG = []


def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200])
        return None


def names():
    al = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []
    return [a['refPath'] for a in al]


def run():
    try:
        L = '/Game/SoulCharger/Mechanics/Mind/Maps/' + LEVEL + '.' + LEVEL + ':PersistentLevel.'
        before = names()
        out = {'antes': len(before)}
        quitar = [r for r in before if r.split('.')[-1].startswith('BP_FeedDirector_SC') or r.split('.')[-1].startswith('BP_ProtoSoul_SC')]
        for r in quitar:
            T(ST + 'remove_from_scene', {'actor': {'refPath': r}})
        out['quitados'] = [r.split('.')[-1] for r in quitar]
        cell = L + 'BP_LovingCell_SC_C_0'
        T(AT + 'set_actor_transform', {'actor': {'refPath': cell}, 'xform': {'location': {'x': 195, 'y': 0, 'z': 82}, 'rotation': {'pitch': 0, 'yaw': 180, 'roll': 0}, 'scale': {'x': 0.7, 'y': 0.7, 'z': 0.7}}, 'worldspace': True})
        have = [r for r in names() if r.split('.')[-1].startswith('BP_MindDirector_SC')]
        if have:
            d = have[0]
        else:
            r = T(ST + 'add_to_scene_from_asset', {'asset_path': '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_MindDirector_SC', 'name': 'MindDirector',
                                                     'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
            d = r['refPath'] if isinstance(r, dict) else None
        out['director'] = d
        if d:
            vals = {'Mode': MODE, 'Main': {'refPath': cell}, 'Fluid': {'refPath': L + 'BP_FluidMedium_SC_C_0'}}
            vals.update(OVR)
            for k, v in vals.items():
                T(OT + 'set_properties', {'instance': {'refPath': d}, 'values': json.dumps({k: v})})
            out['chk'] = T(OT + 'get_properties', {'instance': {'refPath': d}, 'properties': ['Mode', 'Main', 'Fluid'] + list(OVR.keys())})
        after = names()
        out['despues'] = len(after)
        out['cell'] = T(AT + 'get_actor_transform', {'actor': {'refPath': cell}})
        out['log'] = LOG[:15]
        return out
    except BaseException as e:
        return {'err': str(e)[:300], 'log': LOG[:15]}
