# V7-201 · Sensor v4 (P0) por DATOS DE INSTANCIA (peldaño 1, DECISIONES #10). Ficha 1 de notas/MEC.md.
# Para ProgrammaticToolset.execute_tool_script (plantilla safe_script.py + receta de usertool/p4b_usertool_apply.py).
# NO termina con `result = run()`. NO guarda: se guarda aparte con rutas explicitas.
# Una corrida por nivel ABIERTO (el turno hace load_level con is_dirty antes). Elegir NIVEL abajo:
#   'obra'     -> /Game/SoulCharger/ObraV7/L_SoulCharger_V7      actor de la clase BP_UserTool_SC
#   'entering' -> /Game/SoulCharger/ObraV7/Maps/V7_Entering      actor de la clase BP_UserTool_SC (Entering_UserTool, TestOnly)
#   'hall'     -> /Game/SoulCharger/ObraV7/Maps/V7_Hall          actor con tag hall_sensor (BP_BioSensorArt_SC)
# MODO 'leer' solo vuelca el antes; 'aplicar' escribe y relee. Siempre escribe el json a ObraV7/out/.
# El MANDO del UserTool va en el mismo actor pero en V7-202 (MANDO=True lo incluye si el director junta los turnos).
import json

NIVEL = 'obra'
MODO = 'leer'
MANDO = False

LEVELS = {
    'obra': '/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.',
    'entering': '/Game/SoulCharger/ObraV7/Maps/V7_Entering.V7_Entering:PersistentLevel.',
    'hall': '/Game/SoulCharger/ObraV7/Maps/V7_Hall.V7_Hall:PersistentLevel.',
}
MOD = '/Game/SoulCharger/ObraV7/Modelos/'
# Materiales: RUTAS FINALES de MAT (notas/MAT.md, Traspasos, 03:40). Se crean en TK-04 (antes de V7-201 en la cola).
# Si no existen todavia, el modo 'aplicar' no escribe nada y lo informa en 'faltan'.
MAT_SENSOR = '/Game/SoulCharger/ObraV7/Materials/SensorBio/MI_Sensor4_SC'
MAT_WAVES = '/Game/SoulCharger/ObraV7/Materials/SensorBio/M_Sensor4Waves_SC'
MAT_MANDO = '/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_Mando2_SC'
# PivotDepth del Appear: None = no se toca. Se decide en el turno mirando la rendija (hoy 0,608 con el sensor viejo).
PIVOT = None

OT = 'editor_toolset.toolsets.object.ObjectTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
AT = 'editor_toolset.toolsets.asset.AssetTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
ERRS = []

def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERRS.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None

def rp(x): return x['refPath'] if isinstance(x, dict) else str(x)

def gp(ref, keys):
    ok, g = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': keys})
    try: return json.loads(g)
    except BaseException: return g

def sp(ref, key, val):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({key: val})})[0]

def obj(path):
    n = path.split('/')[-1]
    return {'refPath': path + '.' + n}

def actors(lvl):
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    return [rp(x) for x in (a or []) if lvl in rp(x)]

def plan_sensor():
    # componente -> lista de (propiedad, valor)
    return {
        'Body': [('StaticMesh', obj(MOD + 'SensorBio/SM_Sensor4_SC')), ('OverrideMaterials', [obj(MAT_SENSOR)])],
        'Waves': [('StaticMesh', obj(MOD + 'SensorBio/SM_Sensor4Waves_SC')), ('OverrideMaterials', [obj(MAT_WAVES)])],
        'Button': [('StaticMesh', None)],          # el sensor v4 no tiene boton
        'Appear': [('NoTrace', True)] + ([('PivotDepth', PIVOT)] if PIVOT is not None else []),
    }

def plan_mando():
    p = {}
    for s in ('R', 'L'):
        p['MandoBody' + s] = [('StaticMesh', obj(MOD + 'MandoV2/SM_Mando2_Cuerpo_' + s + '_SC')), ('OverrideMaterials', [obj(MAT_MANDO)])]
        p['MandoTrig' + s] = [('StaticMesh', obj(MOD + 'MandoV2/SM_Mando2_Gatillo_' + s + '_SC')), ('OverrideMaterials', [obj(MAT_MANDO)])]
    return p

def run():
    try:
        lvl = LEVELS[NIVEL]
        acts = actors(lvl); n0 = len(acts)
        if NIVEL == 'hall':
            ok, tagged = T(SC + 'find_actors', {'name': '', 'tag': 'hall_sensor', 'collision_channels': []})
            cand = [rp(x) for x in (tagged or []) if lvl in rp(x)]
        else:
            cand = [r for r in acts if '.BP_UserTool_SC_C' in r or 'UserTool' in r.split('.')[-1]]
        if len(cand) != 1:
            return {'errores': ERRS[:8], 'aviso': 'se esperaba 1 actor y hay: ' + str(cand), 'actores': n0}
        inst = cand[0]
        # los assets nuevos tienen que existir antes de escribir nada
        faltan = []
        for path in [MOD + 'SensorBio/SM_Sensor4_SC', MOD + 'SensorBio/SM_Sensor4Waves_SC', MAT_SENSOR, MAT_WAVES] + \
                    ([MOD + 'MandoV2/SM_Mando2_Cuerpo_R_SC', MAT_MANDO] if MANDO else []):
            ok, ex = T(AT + 'exists', {'path': path})
            if not ex: faltan.append(path)
        plan = plan_sensor()
        if MANDO and NIVEL != 'hall': plan.update(plan_mando())
        rep = {'nivel': NIVEL, 'modo': MODO, 'inst': inst, 'faltan': faltan, 'antes': {}, 'despues': {}}
        for comp, props in plan.items():
            rep['antes'][comp] = gp(inst + '.' + comp, [k for k, _ in props])
        if MODO == 'aplicar':
            if faltan:
                rep['aviso'] = 'faltan assets: no se escribio nada'
            else:
                for comp, props in plan.items():
                    for k, v in props:
                        sp(inst + '.' + comp, k, v)
                    rep['despues'][comp] = gp(inst + '.' + comp, [k for k, _ in props])
        n1 = len(actors(lvl))
        rep['canario'] = str(n0) + ' -> ' + str(n1)
        rep['perdio_actores'] = n1 < n0
        T(AT + 'write_file', {'file_path': OUT + 'v7201_' + NIVEL + '_' + MODO + '.json', 'content': json.dumps(rep, indent=1)})
        return {'errores': ERRS[:10], 'canario': rep['canario'], 'perdio_actores': rep['perdio_actores'],
                'faltan': faltan, 'json': 'v7201_' + NIVEL + '_' + MODO + '.json'}
    except BaseException as e:
        return {'errores': ERRS[:10] + ['run :: ' + str(e)[:300]]}
