import json
# level_cfg.py - configuracion de los tres niveles de Attracting (copias de Test_AttractingHang). Escribe level_cfg.json.
CFG = {
 'Test_Attract_Ridge': {'mode': 0, 'dir': {'Voices': 17, 'SymStep': 6, 'bDebugNotes': True},
                        'harp': {'InstrumentType': 0, 'SoundIndex': 1}, 'voice': {'InstrumentType': 0, 'SoundIndex': 0, 'RootNote': 38, 'HapticScale': 0.0}},
 'Test_Attract_Sun': {'mode': 1, 'dir': {'Voices': 9, 'SymStep': 0, 'bDebugNotes': True},
                      'harp': {'SoundIndex': 2}, 'voice': {'HapticScale': 0.0}},
 'Test_Attract_Spiral': {'mode': 2, 'dir': {'Voices': 9, 'SymStep': 0, 'bDebugNotes': True},
                         'harp': {'SoundIndex': 3}, 'voice': {'HapticScale': 0.0}},
}
json.dump(CFG, open('level_cfg.json', 'w'))
print('ok')
