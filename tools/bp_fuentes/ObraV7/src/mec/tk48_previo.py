# tk48_previo.py (MEC 23:22) · TK-48d, antes de tocar nada: SOLO LECTURA. Test_V7Objetos aparece sucio (*) y no es de QA.
# Cuenta actores (deben ser 22) y lee la instancia de la plataforma. NO guarda: si todo coincide, el guardado va en otra llamada.
import json
SC = 'editor_toolset.toolsets.scene.SceneTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
LV = '/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos'
A = LV + '.Test_V7Objetos:PersistentLevel.BP_ScanPlatVisor_SC_C_0'
ESPERADO = {'HundidoMax': 1.2, 'ArosBrillo': 2.5, 'ZonaX': 24, 'ZonaYMin': -17, 'ZonaYMax': 15, 'ZonaZMin': -3, 'ZonaZMax': 8,
            'ZonaMargen': 2, 'ManosMin': 2, 'PruebaManos': False}
def T(n, p):
    try: return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e: return 'ERR ' + str(e)[:200]
def run():
    r = {'pie': str(T('EditorToolset.EditorAppToolset.IsPIERunning', {})), 'nivel': str(T(SC + 'get_current_level', {})),
         'dirty': str(T(AS + 'is_dirty', {'asset_path': LV}))}
    a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    r['n'] = len(a) if isinstance(a, list) else -1
    r['actores'] = json.dumps(sorted(x.split('.')[-1] if isinstance(x, str) else str(x.get('refPath', x)).split('.')[-1] for x in (a if isinstance(a, list) else [])))[:1500]
    g = T(OT + 'get_properties', {'instance': {'refPath': A}, 'properties': list(ESPERADO.keys())})
    try: v = json.loads(g) if isinstance(g, str) else g
    except BaseException: v = {}
    r['inst'] = json.dumps(v)
    r['difiere'] = json.dumps({k: v.get(k) for k, e in ESPERADO.items() if not isinstance(v, dict) or v.get(k) != e})
    r['aros'] = str(T(OT + 'get_properties', {'instance': {'refPath': A + '.Aros'}, 'properties': ['staticMesh', 'bVisible']}))[:300]
    return r
result = run()
