import json
# almav7_colocar_mcp.py (ANI, V7-205, TK-06) - execute_tool_script. UN nivel por corrida: el que este abierto (se carga antes con
# is_dirty + load_level, fuera del script). Riesgo A: no guarda; el guardado va aparte, con la ruta del nivel, si el
# resultado da bien (conteo +1 exacto, Driver leido, valores del Driver releidos).
#  1. cuenta actores; busca la(s) BP_Alma_SC del nivel (tiene que haber exactamente una);
#  2. lee sus valores de instancia (los de Beltran se conservan: solo se escriben AppearTime y DisappearTime, D28);
#  3. coloca BP_AlmaV7_SC en el lugar del cuerpo del Driver, label AlmaV7_Piel, Driver = esa Alma, y el tag TestOnly si la
#     Alma lo tiene (en los ensayos; en el persistente no);
#  4. relee todo y vuelve a contar.
NIVEL = ''   # lo llena quien corre el script, para el acta (p. ej. '/Game/SoulCharger/ObraV7/Maps/V7_Entering')
DUR_IN, DUR_OUT = 1.8, 1.8   # D30 (por defecto). Volver a la Obra: 1.2 / 0.6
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
        out['nivel_abierto'] = str(lv)[:200]
        out['actores_antes'] = len(actors())
        almas = [rp(a) for a in actors(actor_type={'refPath': ALMA_C})]
        pieles = [rp(a) for a in actors(actor_type={'refPath': PIEL + '_C'})]
        out['almas'] = almas
        out['pieles_previas'] = pieles
        if len(almas) != 1 or pieles:
            out['corte'] = 'no hay exactamente una BP_Alma_SC, o ya hay piel: no se toca nada'
            return out
        d = almas[0]
        keep = ['size', 'appearTime', 'disappearTime', 'travelTime', 'bStartHidden', 'vOVolume', 'vODelayIn', 'vODelayOut']
        ok, antes = T(OT + 'get_properties', {'instance': {'refPath': d}, 'properties': keep})
        out['driver_antes'] = antes
        ok, tags = T(AT + 'get_tags', {'actor': {'refPath': d}})
        out['driver_tags'] = tags
        ok, xf = T(AT + 'get_actor_transform', {'actor': {'refPath': d}})
        loc = (xf or {}).get('location', {'x': 0, 'y': 0, 'z': 0}) if isinstance(xf, dict) else {'x': 0, 'y': 0, 'z': 0}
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
        out['conteo_ok'] = out['actores_despues'] == out['actores_antes'] + 1
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:16]
    nm = (NIVEL.split('/')[-1] or 'nivel')
    T(AS + 'write_file', {'file_path': OUT + nm + '.json', 'content': json.dumps(out, indent=1)})
    return out
