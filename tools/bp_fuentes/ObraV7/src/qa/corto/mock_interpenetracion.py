# mock_interpenetracion.py - prueba EN SECO de interpenetracion.py contra un mundo simulado (sin editor).
#   python mock_interpenetracion.py interpenetracion.py
# Casos que tienen que salir: el control positivo (dos cubos encimados) y el negativo (a 3 m); Alma corta al HUD2 (5 cm);
# el portal CRUZA EL BORDE de la boveda hueca; el UserTool girado 45 grados a 60 cm de Alma NO corta (prueba el SAT con giro);
# Alma NO corta la boveda (esta adentro de una malla hueca) ni el piso (20 cm arriba).
import json, math, sys
SRC = sys.argv[1]
P = '/Game/X/UEDPIE_0_L.L:PersistentLevel.'
MESH = {'Cube': ([0, 0, 0], [50, 50, 50]), 'SM_AlmaLab': ([0, 0, 0], [20, 20, 20]), 'SM_HUD2': ([0, 0, 0], [15, 15, 15]),
        'Boveda': ([0, 0, 0], [500, 500, 500]), 'Piso': ([0, 0, 0], [500, 500, 5]), 'SM_Portal': ([0, 0, 0], [110, 20, 110]),
        'SM_Sensor4': ([0, 0, 0], [20, 20, 20]), 'Pared': ([0, 0, 0], [5, 500, 500])}
W = {
    'StaticMeshActor_28': {'l': [0, 0, 0], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], 'Cube')}},
    'StaticMeshActor_29': {'l': [-500, 0, 0], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], 'Cube')}},
    'BP_AlmaV7_SC_C_0': {'l': [1000, 0, 100], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], None), 'Body': ('Root', [0, 0, 0], [0, 0, 0], 'SM_AlmaLab')}},
    'BP_SoulHUD3DV7_SC_C_0': {'l': [1030, 0, 100], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], 'SM_HUD2')}},
    'BP_Hall2_V7_SC_C_0': {'l': [1000, 0, 0], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], None), 'Boveda': ('Root', [0, 0, 0], [0, 0, 0], 'Boveda'), 'Piso': ('Root', [0, 0, -5], [0, 0, 0], 'Piso')}},
    'BP_PortalV7_SC_C_0': {'l': [1000, 490, 120], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], 'SM_Portal')}},
    'BP_AlmaV7_SC_C_1': {'l': [1000, 200, 490], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], 'SM_AlmaLab')}},
    'BP_Muro_C_0': {'l': [1405, 0, 0], 'r': [0, 0, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], 'Pared')}},
    'PlayerCameraManager_0': {'l': [1000, 0, 100], 'r': [0, 0, 0], 'c': {}},
    'BP_UserToolV7_SC_C_0': {'l': [1000, -60, 100], 'r': [0, 45, 0], 'c': {'Root': (None, [0, 0, 0], [0, 0, 0], 'SM_Sensor4')}},
}


# colisiones del mundo simulado: la boveda (hueca: el rayo de adentro pega en su cara interior) y el muro (solido)
def colisiones():
    hall = W['BP_Hall2_V7_SC_C_0']['l']; mu = W['BP_Muro_C_0']['l']
    return [('hueca', [hall[0] - 500, hall[1] - 500, hall[2] - 500], [hall[0] + 500, hall[1] + 500, hall[2] + 500]),
            ('solida', [mu[0] - 5, mu[1] - 500, mu[2] - 500], [mu[0] + 5, mu[1] + 500, mu[2] + 500])]


def rayo(a, b):
    d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in d)); u = [x / L for x in d]
    best = None
    for tipo, lo, hi in colisiones():
        t0, t1 = -1e18, 1e18
        for i in range(3):
            if abs(u[i]) < 1e-9:
                if a[i] < lo[i] or a[i] > hi[i]:
                    t0, t1 = 1, 0
                continue
            ta, tb = (lo[i] - a[i]) / u[i], (hi[i] - a[i]) / u[i]
            t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
        if t0 > t1:
            continue
        dentro = t0 < 0 < t1
        t = (t1 if (tipo == 'hueca' and dentro) else (t0 if t0 > 0 else None))
        if tipo == 'solida' and dentro:
            t = None
        if t is not None and t <= L and (best is None or t < best):
            best = t
    return best


def execute_tool(name, payload):
    p = json.loads(payload); n = name.split('.')[-1]
    def ret(v): return {'returnValue': v}
    if n == 'find_actors':
        if p.get('name'):
            return ret([{'refPath': P + a} for a in W if a.startswith(p['name'])])
        return ret([{'refPath': P + a} for a in W])
    if n in ('get_actor_transform',):
        a = W[p['actor']['refPath'].split('.')[-1]]
        return ret({'location': dict(zip('xyz', a['l'])), 'rotation': dict(zip(['pitch', 'yaw', 'roll'], a['r'])), 'scale': {'x': 1, 'y': 1, 'z': 1}})
    if n == 'set_actor_transform':
        a = W[p['actor']['refPath'].split('.')[-1]]; x = p['xform']
        a['l'] = [x['location'][k] for k in 'xyz']; a['r'] = [x['rotation'][k] for k in ['pitch', 'yaw', 'roll']]
        return ret(True)
    if n == 'get_components':
        an = p['actor']['refPath'].split('.')[-1]
        return ret([{'refPath': P + an + '.' + c} for c in W[an]['c']])
    if n == 'get_root_component':
        return ret({'refPath': p['actor']['refPath'] + '.Root'})
    if n == 'get_parent_component':
        r = p['component']['refPath']; an, cn = r.split('PersistentLevel.')[-1].split('.')
        par = W[an]['c'][cn][0]
        return ret({'refPath': P + an + '.' + par} if par else None)
    if n == 'set_properties':
        return ret(True)
    if n == 'get_properties':
        r = p['instance']['refPath']
        if r.startswith('/Mallas/'):
            o, e = MESH[r.split('/')[-1]]
            return ret(json.dumps({'ExtendedBounds': {'origin': dict(zip('xyz', o)), 'boxExtent': dict(zip('xyz', e)), 'sphereRadius': 1}}))
        tail = r.split('PersistentLevel.')[-1]
        if '.' not in tail:
            return ret(json.dumps({'bHidden': False}))
        an, cn = tail.split('.')
        par, l, rr, mesh = W[an]['c'][cn]
        d = {'RelativeLocation': dict(zip('xyz', l)), 'RelativeRotation': dict(zip(['pitch', 'yaw', 'roll'], rr)),
             'RelativeScale3D': {'x': 1, 'y': 1, 'z': 1}, 'bAbsoluteLocation': False, 'bAbsoluteRotation': False, 'bVisible': True, 'bHiddenInGame': False}
        if mesh:
            d['StaticMesh'] = {'refPath': '/Mallas/' + mesh}
        return ret(json.dumps(d))
    if n == 'get_class':
        r = p['instance']['refPath']; an, cn = r.split('PersistentLevel.')[-1].split('.')
        return ret('/Script/Engine.StaticMeshComponent' if W[an]['c'][cn][3] else '/Script/Engine.SceneComponent')
    if n == 'trace_world':
        a = [p['start'][k] for k in 'xyz']; b = [p['end'][k] for k in 'xyz']
        return ret(rayo(a, b))
    if n == 'write_file':
        return ret(True)
    return ret(None)


code = open(SRC, encoding='utf-8').read().replace("TAMANOS = [", "TAMANOS = [('SM_AlmaLab', [20, 20, 20]), ('SM_HUD2', [15, 15, 15]), ('SM_Portal', [110, 20, 110]), ('SM_Sensor4', [20, 20, 20]), ('Boveda', [500, 500, 500]), ('Piso', [500, 500, 5]), ('Pared', [5, 500, 500]), ('Cube', [50, 50, 50])] + [", 1).replace("CONTROL_A = ''", "CONTROL_A = 'StaticMeshActor_28'").replace("CONTROL_B = ''", "CONTROL_B = 'StaticMeshActor_29'").replace("CONTROL_TRAZA = ''", "CONTROL_TRAZA = 'StaticMeshActor_28'")
gl = {'execute_tool': execute_tool}
exec(code, gl)
plano = gl['run']()   # regla 4: el return es plano (claves de texto, valores simples)
assert all(isinstance(k, str) and (v is None or isinstance(v, (str, bool, int, float))) for k, v in plano.items()), 'return NO plano'
r = {k: (json.loads(v) if isinstance(v, str) and v[:1] in '[{' else v) for k, v in plano.items()}
print(json.dumps(r['control'])); print('control trazas:', json.dumps(r['control_trazas'])); print('huecas sin cubrir:', r['huecas_sin_cubrir'])
for x in r['pares']:
    print(x)
esperado_ok = (r['control'] and r['control']['valido']
               and any(x[0] == 'CORTA' and 'AlmaV7' in x[1] + x[2] and 'HUD3DV7' in x[1] + x[2] for x in r['pares'])
               and any(x[0].startswith('CRUZA') and 'PortalV7' in x[1] and 'Boveda' in x[2] for x in r['pares'])
               and not any('UserToolV7' in x[1] + x[2] and 'AlmaV7' in x[1] + x[2] for x in r['pares'])
               and not any(x[1].startswith('BP_AlmaV7_SC_C_0') and ('Boveda' in x[2] or 'Piso' in x[2]) for x in r['pares'])
               and any(x[0] == 'CORTA (traza)' and x[1].startswith('BP_AlmaV7_SC_C_1') for x in r['pares'])
               and not any(x[0] == 'CORTA (traza)' and x[1].startswith('BP_AlmaV7_SC_C_0') for x in r['pares'])
               and r['control_trazas'] and r['control_trazas'].get('valido'))
print('VALIDACION EN SECO:', 'OK' if esperado_ok else 'FALLA', '| err:', r['err'])
