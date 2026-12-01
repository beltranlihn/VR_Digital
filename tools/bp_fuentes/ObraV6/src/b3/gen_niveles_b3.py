# gen_niveles_b3.py - los cambios de NIVEL de la B3 como pasos de ObjectTools.set_properties / SceneTools (los corre el agente de
# Unreal, con is_dirty antes del load_level y contando actores antes y despues). Escribe niveles_b3.json.
#   T23b (V6_Loving): quitar BP_MindDirector_SC_C_0 (previsto en el plan) y colocar BP_LovingFocus_V6_SC con sus valores;
#                     BP_LovingCell_SC_C_0 a z 120.
#   T20b (V6_Hall):   valores de instancia de BP_HallDirector_SC_C_0 y reemplazo de sus voces SIN cambiar el largo del arreglo.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
LOV = '/Game/SoulCharger/ObraV6/Maps/V6_Loving.V6_Loving:PersistentLevel.'
HALL = '/Game/SoulCharger/ObraV6/Maps/V6_Hall.V6_Hall:PersistentLevel.'
VO = lambda n: '/Game/SoulCharger/ObraV6/Audio/VO/%s.%s' % (n, n)
SIL = '/Game/SoulCharger/Demo/Audio/SND_Demo_Silence.SND_Demo_Silence'   # VERIFICAR la ruta de SND_Demo_Silence
doc = {
 'T23b_V6_Loving': {
  'nivel': '/Game/SoulCharger/ObraV6/Maps/V6_Loving',
  'pasos': [
   {'n': 1, 'que': 'leer y GUARDAR en out/ los valores de BP_MindDirector_SC_C_0 distintos del CDO (ya estan en out/t01_mind_diffs.json: Mode 1, StageTime 90, FillMotes 6, Main, Fluid)'},
   {'n': 2, 'que': 'colocar BP_LovingFocus_V6_SC', 'tool': 'SceneTools.add_to_scene_from_asset',
    'args': {'asset_path': '/Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC', 'name': 'LovingFocus',
             'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}}},
   {'n': 3, 'que': 'valores de la instancia (los de Test_Mind_Still + los del 11-20)', 'tool': 'ObjectTools.set_properties (uno por propiedad)',
    'instance': '<el LovingFocus colocado>',
    'values': {'Mode': 1, 'FillMotes': 6.0, 'StartDelay': 99999.0, 'RecvScale': 0.0, 'PulseScale': 0.0,
               'Main': {'refPath': LOV + 'BP_LovingCell_SC_C_0'}, 'Fluid': {'refPath': LOV + 'BP_FluidMedium_SC_C_0'},
               'ApproachTime': 7.0, 'MergeTime': 1.2},
    'nota': 'ApproachTime 7 y MergeTime 1,2 son los del PLAN T23b ("FillMotes 6, ApproachTime 7, MergeTime 1,2..."): VERIFICAR contra la instancia de Test_Mind_Still'},
   {'n': 4, 'que': 'quitar BP_MindDirector_SC_C_0 de la COPIA (previsto en el plan, T23b)', 'tool': 'SceneTools.remove_from_scene',
    'args': {'actor': {'refPath': LOV + 'BP_MindDirector_SC_C_0'}}},
   {'n': 5, 'que': 'la ameba a la altura de los ojos', 'tool': 'ActorTools.set_actor_transform',
    'args': {'actor': {'refPath': LOV + 'BP_LovingCell_SC_C_0'}, 'xform': {'location': {'x': 195, 'y': 0, 'z': 120}, 'rotation': {'pitch': 0, 'yaw': 180, 'roll': 0}, 'scale': {'x': 0.7, 'y': 0.7, 'z': 0.7}}, 'worldspace': True}},
   {'n': 6, 'que': 'un solo escritor del EEG del fluido: si StageCouple de BP_LovingCell_SC escribe el EEG de BP_FluidMedium_SC, poner en None la referencia Fluid de la CELULA (solo en la copia). Leer el grafo StageCouple antes (T01-5).'},
   {'n': 7, 'que': 'contar actores, guardar el nivel con ruta explicita'}]},
 'T20b_V6_Hall': {
  'nivel': '/Game/SoulCharger/ObraV6/Maps/V6_Hall', 'instancia': HALL + 'BP_HallDirector_SC_C_0',
  'valores': {'IntroHold': 10.0, 'JourneyTime': 20.0, 'BellHold': 1.5, 'FW_Bell': 12.0, 'FW_Tool': 15.0, 'FW_Choose': 20.0, 'EnterTime': 6.0,
              'PaceReturnDark': 0.0, 'ReturnTime': 6.0},
  'voces': {'regla': 'leer el arreglo VO de la instancia (21 clips), reemplazar CADA entrada por nombre de asset segun este mapa y escribirlo con el MISMO largo (PLAN T20b)',
            'mapa': {'VO_01a': VO('V6_01'), 'VO_01b': SIL, 'VO_01c': VO('V6_02'), 'VO_02': VO('V6_03'), 'VO_03': VO('V6_04'), 'VO_04': VO('V6_05'),
                     'VO_05': VO('V6_06'), 'VO_06a': SIL, 'VO_06b': VO('V6_07a'), 'VO_06c': VO('V6_07b'), 'VO_06d': VO('V6_07c'), 'VO_06e': VO('V6_07d'),
                     'VO_06f': VO('V6_07e'), 'VO_06g': VO('V6_07f'), 'VO_07': VO('V6_08'), 'VO_34a': VO('V6_62'), 'VO_35a': SIL},
            'nota': 'V6_07a..e: VERIFICAR que P1 los haya cortado (vo_v6.json lista V6_07 entero y V6_07f); si no estan, V6_07 en la primera y silencio en las otras cuatro'},
  'plan_b': 'si una propiedad no se puede escribir por instancia, se deja la del original y se anota (no se toca el grafo de BP_HallDirector_SC)'},
}
json.dump(doc, open(os.path.join(HERE, 'niveles_b3.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('niveles_b3.json ok')
