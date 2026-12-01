import json
# armado_prueba_mcp.py (ANI, V7-104) - execute_tool_script. Con Test_V7Modelos ABIERTO (y verificado con get_current_level).
# Coloca UN actor de prueba del armado con el sensor importado por MEC (V7-101) y los materiales de MAT (V7-102):
#   StaticMeshActor "ArmadoPrueba_Sensor" (raiz = SM_Sensor4_SC, tag ArmadoUso)
#     + SkeletalMeshComponent "SK" (SK_Sensor4_SC, tag ArmadoSK)
#     + StaticMeshComponent "Ondas" (SM_Sensor4Waves_SC, tag ArmadoOnda)
#     + BPC_ArmadoV7_SC "Armado" (AnimArmar / AnimDesarmar, bDemo true, bStartArmado false)
# No crea ningun BP de prueba (nada que limpiar despues). Cuenta actores antes y despues. NO guarda.
# Las rutas de los modelos salen del ticket de MEC; si cambian, se corrigen aca.
M = '/Game/SoulCharger/ObraV7/Modelos/SensorBio/'
MAT = '/Game/SoulCharger/ObraV7/Materials/SensorBio/'
P = {'sm': M + 'SM_Sensor4_SC.SM_Sensor4_SC', 'sk': M + 'SK_Sensor4_SC.SK_Sensor4_SC',
     'waves': M + 'SM_Sensor4Waves_SC.SM_Sensor4Waves_SC',
     'aA': M + 'A_Sensor4_Armado_SC.A_Sensor4_Armado_SC', 'aD': M + 'A_Sensor4_Desarmado_SC.A_Sensor4_Desarmado_SC',
     'mi': MAT + 'MI_Sensor4_SC.MI_Sensor4_SC', 'mw': MAT + 'M_Sensor4Waves_SC.M_Sensor4Waves_SC',
     'comp': '/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC.BPC_ArmadoV7_SC_C'}
XF = {'location': {'x': 70.0, 'y': 80.0, 'z': 150.0}, 'rotation': {'pitch': 0.0, 'yaw': 180.0, 'roll': 0.0}, 'scale': {'x': 3.0, 'y': 3.0, 'z': 3.0}}
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/armado_prueba_result.json'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:220])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else x
def count():
    ok, a = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    return len(a) if isinstance(a, list) else -1
def run():
    out = {'existen': {}}
    try:
        for k, v in P.items():
            ok, e = T(AS + 'exists', {'path': v.split('.')[0]})
            out['existen'][k] = e
        if not all(out['existen'].values()):
            out['corte'] = 'faltan assets: no se coloca nada'
            return out
        out['actores_antes'] = count()
        ok, a = T(ST + 'add_to_scene_from_asset', {'asset_path': P['sm'], 'name': 'ArmadoPrueba_Sensor', 'xform': XF})
        actor = rp(a)
        out['actor'] = actor
        ok, root = T(AT + 'get_root_component', {'actor': {'refPath': actor}})
        root_ref = rp(root)
        out['root'] = root_ref
        T(OT + 'set_properties', {'instance': {'refPath': root_ref}, 'values': json.dumps({'mobility': 'Movable', 'componentTags': ['ArmadoUso'], 'overrideMaterials': [{'refPath': P['mi']}]})})
        ok, sk = T(AT + 'add_component', {'owner': {'refPath': actor}, 'component_type': {'refPath': '/Script/Engine.SkeletalMeshComponent'}, 'name': 'SK'})
        out['sk'] = rp(sk)
        T(OT + 'set_properties', {'instance': {'refPath': rp(sk)}, 'values': json.dumps({'skeletalMeshAsset': {'refPath': P['sk']}, 'componentTags': ['ArmadoSK'], 'overrideMaterials': [{'refPath': P['mi']}]})})
        ok, w = T(AT + 'add_component', {'owner': {'refPath': actor}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': 'Ondas'})
        out['ondas'] = rp(w)
        T(OT + 'set_properties', {'instance': {'refPath': rp(w)}, 'values': json.dumps({'staticMesh': {'refPath': P['waves']}, 'componentTags': ['ArmadoOnda'], 'overrideMaterials': [{'refPath': P['mw']}]})})
        ok, c = T(AT + 'add_component', {'owner': {'refPath': actor}, 'component_type': {'refPath': P['comp']}, 'name': 'Armado'})
        out['comp'] = rp(c)
        T(OT + 'set_properties', {'instance': {'refPath': rp(c)}, 'values': json.dumps({'animArmar': {'refPath': P['aA']}, 'animDesarmar': {'refPath': P['aD']}, 'bDemo': True, 'bStartArmado': False})})
        out['leido'] = {}
        for k in ('sk', 'ondas', 'comp'):
            props = {'sk': ['skeletalMeshAsset', 'componentTags'], 'ondas': ['staticMesh', 'componentTags'], 'comp': ['animArmar', 'animDesarmar', 'bDemo', 'armarDur', 'desarmarDur']}[k]
            ok, r = T(OT + 'get_properties', {'instance': {'refPath': out[k]}, 'properties': props})
            out['leido'][k] = str(r)[:300]
        out['actores_despues'] = count()
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:16]
    T(AS + 'write_file', {'file_path': OUT, 'content': json.dumps(out, indent=1)})
    return out
