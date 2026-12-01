import json
# almav7_colocar_nivel_mcp.py (ANI, TK-07) - version de almav7_colocar_mcp.py que tambien CARGA el nivel (con is_dirty del
# abierto antes) y GUARDA solo si todas las comprobaciones dan bien (una sola Alma, sin piel previa, conteo +1, Driver leido,
# valores del Driver iguales salvo appearTime/disappearTime). SAVE = False para mirar sin guardar.
NIVEL = '/Game/SoulCharger/ObraV7/Maps/V7_Entering'
SAVE = False
DUR_IN, DUR_OUT = 1.8, 1.8   # D30
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/colocar_'
ALMA_C = '/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C'
PIEL = '/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC.BP_AlmaV7_SC'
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
def actors(**kw):
    a = {'name': '', 'tag': '', 'collision_channels': []}
    a.update(kw)
    ok, r = T(ST + 'find_actors', a)
    return r if isinstance(r, list) else []
def run():
    out = {'nivel': NIVEL}
    try:
        ok, lv = T(ST + 'get_current_level', {})
        if lv != NIVEL:
            ok, dirty = T(AS + 'is_dirty', {'asset_path': lv})
            out['abierto_antes'] = [lv, dirty]
            if dirty:
                out['corte'] = 'el nivel abierto esta sucio: no se carga otro'
                return out
            ok, r = T(ST + 'load_level', {'level_path': NIVEL})
            ok, lv = T(ST + 'get_current_level', {})
        out['nivel_abierto'] = lv
        if lv != NIVEL:
            out['corte'] = 'no se pudo abrir el nivel'
            return out
        out['actores_antes'] = len(actors())
        almas = [rp(a) for a in actors(actor_type={'refPath': ALMA_C})]
        pieles = [rp(a) for a in actors(actor_type={'refPath': PIEL + '_C'})]
        out['almas'] = almas
        out['pieles_previas'] = pieles
        if len(almas) != 1 or pieles:
            out['corte'] = 'no hay exactamente una BP_Alma_SC, o ya hay piel'
            return out
        d = almas[0]
        keep = ['size', 'appearTime', 'disappearTime', 'travelTime', 'bStartHidden', 'vOVolume', 'vODelayIn', 'vODelayOut']
        ok, antes = T(OT + 'get_properties', {'instance': {'refPath': d}, 'properties': keep})
        out['driver_antes'] = antes
        ok, tags = T(AT + 'get_tags', {'actor': {'refPath': d}})
        out['driver_tags'] = tags
        ok, xf = T(AT + 'get_actor_transform', {'actor': {'refPath': d}})
        out['driver_xf'] = xf
        loc = xf['location'] if isinstance(xf, dict) and 'location' in xf else {'x': 0, 'y': 0, 'z': 0}
        T(OT + 'set_properties', {'instance': {'refPath': d}, 'values': json.dumps({'appearTime': DUR_IN, 'disappearTime': DUR_OUT})})
        ok, p = T(ST + 'add_to_scene_from_asset', {'asset_path': PIEL, 'name': 'AlmaV7_Piel',
                  'xform': {'location': loc, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
        piel = rp(p)
        out['piel'] = piel
        T(AT + 'set_label', {'actor': {'refPath': piel}, 'label': 'AlmaV7_Piel'})
        T(OT + 'set_properties', {'instance': {'refPath': piel}, 'values': json.dumps({'driver': {'refPath': d}})})
        if 'TestOnly' in str(tags):
            T(AT + 'add_tag', {'actor': {'refPath': piel}, 'tag': 'TestOnly'})
        ok, r1 = T(OT + 'get_properties', {'instance': {'refPath': piel}, 'properties': ['driver', 'size', 'v7JumpCm']})
        out['piel_leida'] = r1
        ok, r2 = T(AT + 'get_tags', {'actor': {'refPath': piel}})
        out['piel_tags'] = r2
        ok, despues = T(OT + 'get_properties', {'instance': {'refPath': d}, 'properties': keep})
        out['driver_despues'] = despues
        out['actores_despues'] = len(actors())
        a0, a1 = json.loads(antes), json.loads(despues)
        otros_igual = all(a0[k] == a1[k] for k in a0 if k not in ('appearTime', 'disappearTime'))
        chk = {'conteo': out['actores_despues'] == out['actores_antes'] + 1,
               'driver_ok': d.split('.')[-1] in str(r1),
               'dur_ok': abs(a1['appearTime'] - DUR_IN) < 1e-3 and abs(a1['disappearTime'] - DUR_OUT) < 1e-3,
               'otros_igual': otros_igual,
               'tag_ok': ('TestOnly' in str(tags)) == ('TestOnly' in str(r2))}
        out['checks'] = chk
        if SAVE and all(chk.values()):
            ok, s = T(AS + 'save_assets', {'asset_paths': [NIVEL]})
            out['guardado'] = s
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:16]
    T(AS + 'write_file', {'file_path': OUT + NIVEL.split('/')[-1] + '.json', 'content': json.dumps(out, indent=1)})
    return out
