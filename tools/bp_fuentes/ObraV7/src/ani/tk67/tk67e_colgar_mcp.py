import json
# TK-67e (ANI) · Alma se mueve arrastrando UN actor: la PIEL (AlmaGaleria_Piel, BP_AlmaV7_SC), que es lo que se ve y se clica.
# Por que la piel: en el editor su Construction pone su Body sobre el Body del Driver (V7EdPlace); si se arrastra sola, "vuelve".
# En el juego la piel tampoco mueve su ACTOR: dibuja sus componentes donde esta el Body del Driver. Ningun codigo recoloca al
# Driver al Play (Appear no teletransporta; AppearAt si, pero la galeria no lo usa).
# => Se cuelgan del actor piel (attach en el nivel, misma transformada de mundo) el Driver (AlmaGaleria_Driver) y la voz
# (AlmaGaleria_Voz). Arrastrar la piel arrastra a los dos; su Construction vuelve a dibujarla sobre el Driver ya movido.
# MODO = 'colgar' | 'probar' (mueve la piel DY cm en Y, en el editor) | 'volver' (la deja donde estaba). Regla 4: solo texto.
MODO = 'colgar'
DY = 120.0
L = '/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos'
PL = L + '.Test_V7Objetos:PersistentLevel.'
PIEL, DRV, VOZ = PL + 'BP_AlmaV7_SC_C_0', PL + 'BP_Alma_SC_C_0', PL + 'BP_AlmaGaleria_SC_C_0'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk67e_antes.json'
def T(name, payload):
    try:
        return execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        return 'ERR ' + str(e)[:200]
def rp(a):
    return a['refPath'] if isinstance(a, dict) else str(a)
def xf(a):
    t = T(AT + 'get_actor_transform', {'actor': {'refPath': a}})
    return t if isinstance(t, dict) else {}
def loc(a):
    l = xf(a).get('location', {})
    return '(%.1f, %.1f, %.1f)' % (l.get('x', 0), l.get('y', 0), l.get('z', 0))
def run():
    o = {}
    lv = T(ST + 'get_current_level', {})
    if lv != L or str(T('EditorToolset.EditorAppToolset.IsPIERunning', {})) != 'False':
        return {'corte': 'nivel ' + str(lv) + ' o PIE corriendo'}
    o['sucio_al_llegar'] = str(T(AS + 'is_dirty', {'asset_path': L}))
    o['n0'] = str(len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []))
    o['antes'] = 'piel ' + loc(PIEL) + ' driver ' + loc(DRV) + ' voz ' + loc(VOZ)
    rpiel = rp(T(AT + 'get_root_component', {'actor': {'refPath': PIEL}}))
    if MODO == 'colgar':
        T(AS + 'write_file', {'file_path': OUT, 'content': json.dumps({'piel': xf(PIEL), 'driver': xf(DRV), 'voz': xf(VOZ)})})
        for a in (DRV, VOZ):
            r = rp(T(AT + 'get_root_component', {'actor': {'refPath': a}}))
            o['parent_' + a.split('.')[-1]] = str(T(AT + 'set_parent_component', {'component': {'refPath': r}, 'parent': {'refPath': rpiel}}))[:80]
            o['padre_ahora_' + a.split('.')[-1]] = str(rp(T(AT + 'get_parent_component', {'component': {'refPath': r}})))[-60:]
        o['despues'] = 'piel ' + loc(PIEL) + ' driver ' + loc(DRV) + ' voz ' + loc(VOZ)
    elif MODO in ('probar', 'volver'):
        l = xf(PIEL).get('location', {})
        y = l.get('y', 0) + (DY if MODO == 'probar' else -DY)
        T(OT + 'set_properties', {'instance': {'refPath': rpiel}, 'values': json.dumps({'relativeLocation': '(X=%f,Y=%f,Z=%f)' % (l.get('x', 0), y, l.get('z', 0))})})
        o['despues'] = 'piel ' + loc(PIEL) + ' driver ' + loc(DRV) + ' voz ' + loc(VOZ)
        o['body_piel'] = str(T(AT + 'get_actor_bounds', {'actor': {'refPath': PIEL}}))[:160]
    o['n1'] = str(len(T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []))
    if MODO != 'probar':   # 'probar' no guarda: PIE usa el estado del editor; 'volver' guarda el lugar original
        o['save'] = str(T(AS + 'save_assets', {'asset_paths': [L]}))
    return o
