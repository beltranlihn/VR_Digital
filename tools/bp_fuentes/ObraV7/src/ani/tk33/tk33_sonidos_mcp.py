import json
# tk33_sonidos_mcp.py (ANI, TK-33) - execute_tool_script (< 60 s, sin PIE). Con el nivel V7 que tenga el BP_UserToolV7_SC abierto.
# SECO = True: solo lee y escribe el plan en out/ani/tk33_<nivel>.json. SECO = False: aplica y relee. NO guarda.
#  1. Los 6 SoundWave nuevos (importados con importar_fx.py): copia de Tomado / ProtoSelect la MISMA configuracion de reproduccion
#     (attenuationSettings, soundClassObject, loadingBehavior). No toca el audio (sin procesar: regla de Beltran).
#  2. BP_UserToolV7_SC colocado (dato de instancia, peldano 1; el padre y su plantilla no se tocan):
#     - Appear.AppearSound  ProtoSelect            -> BreathSensorIn_SC   (sensor aparece: ToSensor)
#     - Appear.VanishSound  VR_shep_scale_down_02  -> BreathSensorOut_SC  (sensor se va: Release)
#     - MandoSound          Tomado                 -> MotionControllerIn_SC (el mando aparece en la mano: ShowMando)
#     Cada propiedad en su propia llamada (gotcha: set_properties con dos sonidos aplica solo el primero) y relectura.
SECO = True
A = '/Game/SoulCharger/ObraV7/Audio/Objetos/'
NUEVOS = ['BreathSensorIn_SC', 'BreathSensorOut_SC', 'MotionControllerIn_SC', 'MotionControllerOut_SC', 'PaletteIn_SC', 'PaletteOut_SC']
MODELO = '/Game/SoulCharger/Shared/UserTool/Tomado.Tomado'
UT = '/Game/SoulCharger/ObraV7/Blueprints/BP_UserToolV7_SC.BP_UserToolV7_SC_C'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk33_'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def snd(n):
    return {'refPath': A + n + '.' + n}
def run():
    out = {'seco': SECO}
    try:
        ok, lv = T(ST + 'get_current_level', {})
        out['nivel'] = lv
        props = ['attenuationSettings', 'soundClassObject', 'loadingBehavior']
        ok, mod = T(OT + 'get_properties', {'instance': {'refPath': MODELO}, 'properties': props})
        out['modelo_Tomado'] = mod
        m = json.loads(mod) if ok else {}
        out['nuevos'] = {}
        for n in NUEVOS:
            ok, ex = T(AS + 'exists', {'path': A + n})
            ent = {'existe': ex}
            if ex:
                ok, a = T(OT + 'get_properties', {'instance': snd(n), 'properties': props})
                ent['antes'] = a
                if not SECO:
                    for k in props:
                        if k in m:
                            T(OT + 'set_properties', {'instance': snd(n), 'values': json.dumps({k: m[k]})})
                    ok, d = T(OT + 'get_properties', {'instance': snd(n), 'properties': props})
                    ent['despues'] = d
            out['nuevos'][n] = ent
        ok, r = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': [], 'actor_type': {'refPath': UT}})
        uts = [x['refPath'] for x in (r or [])]
        out['usertools'] = []
        for u in uts:
            e = {'actor': u}
            ok, a1 = T(OT + 'get_properties', {'instance': {'refPath': u + '.Appear'}, 'properties': ['AppearSound', 'VanishSound']})
            ok, a2 = T(OT + 'get_properties', {'instance': {'refPath': u}, 'properties': ['MandoSound']})
            e['antes'] = [a1, a2]
            if not SECO:
                T(OT + 'set_properties', {'instance': {'refPath': u + '.Appear'}, 'values': json.dumps({'AppearSound': snd('BreathSensorIn_SC')})})
                T(OT + 'set_properties', {'instance': {'refPath': u + '.Appear'}, 'values': json.dumps({'VanishSound': snd('BreathSensorOut_SC')})})
                T(OT + 'set_properties', {'instance': {'refPath': u}, 'values': json.dumps({'MandoSound': snd('MotionControllerIn_SC')})})
                ok, b1 = T(OT + 'get_properties', {'instance': {'refPath': u + '.Appear'}, 'properties': ['AppearSound', 'VanishSound']})
                ok, b2 = T(OT + 'get_properties', {'instance': {'refPath': u}, 'properties': ['MandoSound']})
                e['despues'] = [b1, b2]
            out['usertools'].append(e)
        # REV T33-b (decision del director): el sensor del Hall (tag hall_sensor, BP_BioSensorArt_SC en V7_Hall) suena igual
        ok, r = T(ST + 'find_actors', {'name': '', 'tag': 'hall_sensor', 'collision_channels': []})
        out['hall_sensor'] = []
        for u in [x['refPath'] for x in (r or [])]:
            e = {'actor': u}
            ok, a1 = T(OT + 'get_properties', {'instance': {'refPath': u + '.Appear'}, 'properties': ['AppearSound', 'VanishSound']})
            e['antes'] = a1
            if not SECO:
                T(OT + 'set_properties', {'instance': {'refPath': u + '.Appear'}, 'values': json.dumps({'AppearSound': snd('BreathSensorIn_SC')})})
                T(OT + 'set_properties', {'instance': {'refPath': u + '.Appear'}, 'values': json.dumps({'VanishSound': snd('BreathSensorOut_SC')})})
                ok, b1 = T(OT + 'get_properties', {'instance': {'refPath': u + '.Appear'}, 'properties': ['AppearSound', 'VanishSound']})
                e['despues'] = b1
            out['hall_sensor'].append(e)
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:12]
    nm = str(out.get('nivel', 'x')).split('/')[-1]
    T(AS + 'write_file', {'file_path': OUT + nm + ('_seco' if SECO else '') + '.json', 'content': json.dumps(out, indent=1)})
    return {'n_usertools': len(out.get('usertools', [])), 'fatal': out.get('fatal'), 'log': LOG[:4]}
