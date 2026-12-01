# Simulador del mundo PIE para validar la logica de prueba_cabeza.py sin editor.
import json, math, sys
SRC = sys.argv[1]
code = open(SRC, encoding="utf-8").read()
P = '/Game/X/UEDPIE_0_L.L:PersistentLevel.'
W = {'t': 0.0, 'cam_parent': 'VROrigin', 'rig_parent': None,
     'rig': {'l': [500, 0, 0], 'r': [0, 0, 0]}, 'pawn': {'l': [0, 0, 0], 'r': [0, 0, 0]}, 'cam_rel': [0, 0, 120],
     'ctl_parent': None}
WRITES = {}
import importlib
def ejes(rot):
    p, y, r = [math.radians(a) for a in rot]
    return [math.cos(p)*math.cos(y), math.cos(p)*math.sin(y), math.sin(p)], [-math.sin(y), math.cos(y), 0], [0, 0, 1]
def cam():
    if W['cam_parent'] == 'rig':
        return W['rig']['l'][:], W['rig']['r'][:]
    return [W['pawn']['l'][i] + W['cam_rel'][i] for i in range(3)], W['pawn']['r'][:]
def front(off):
    cl, cr = cam(); f, ri, u = ejes(cr)
    return [cl[i] + off[0]*f[i] + off[1]*ri[i] + off[2]*u[i] for i in range(3)], cr
def actor(n):
    t = W['t']
    if n == 'PlayerCameraManager_0': l, r = cam(); return l, r, l
    if n == 'BP_Alma_SC_C_0': cl, cr = cam(); return [250, 30, 120], [0, cr[1] + 180, 0], [250, 30, 120]   # mira al usuario, quieta
    if n == 'BP_AlmaOrientaYSigue_C_0': l, r = front([200, 0, 0]); return l, r, l   # pegada a la cabeza (control A3)
    if n == 'Fijo_1': return [300, 100, 50], [0, 10, 0], [300, 100, 50]
    if n == 'BP_TituloPegado_C_0': l, r = front([150, 0, 0]); return l, r, l           # pegado por Tick
    if n == 'BP_Velo_C_0': cl, _ = cam(); return [0, 0, 0], [0, 0, 0], cl                # actor quieto, componente en la camara
    if n == 'BP_Flota_C_0': return [200, 0, 100 + 5*math.sin(t*3)], [0, 0, 0], [200, 0, 100 + 5*math.sin(t*3)]  # se mueve solo
    if n == 'BP_SoulHUD3D_SC_C_0': l, r = front([40, 0, -10]); return l, r, l
    if n == 'BP_VRPawn_SC_C_0': return W['pawn']['l'], W['pawn']['r'], W['pawn']['l']
    if n == 'Caja_Control': 
        if W['ctl_parent'] == 'cam': l, r = cam(); return l, r, l
        return [100, -200, 0], [0, 0, 0], [100, -200, 0]
    if n == 'TargetPoint_9':
        if W['rig_parent'] == 'cam': l, r = cam(); return l, r, l
        return W['rig']['l'], W['rig']['r'], W['rig']['l']
VEIL = lambda cl, cr: cl
TITLE_SIGUE = True
NAMES = ['BP_Alma_SC_C_0', 'BP_AlmaOrientaYSigue_C_0', 'PlayerCameraManager_0', 'Fijo_1', 'BP_TituloPegado_C_0', 'BP_Velo_C_0', 'BP_Flota_C_0', 'BP_SoulHUD3D_SC_C_0', 'BP_VRPawn_SC_C_0', 'Caja_Control', 'TargetPoint_9', 'BP_Obra_SC_C_0']
def execute_tool(name, payload):
    p = json.loads(payload); n = name.split('.')[-1]
    def ret(v): return {'returnValue': v}
    if n == 'IsPIERunning': return ret(True)
    if n == 'find_actors':
        if p['tag'] == 'sc4_title': return ret([{'refPath': P + 'TargetPoint_9'}])
        return ret([{'refPath': P + x} for x in NAMES])
    if n == 'get_components':
        a = p['actor']['refPath']
        if a.endswith('BP_Obra_SC_C_0'): return ret([{'refPath': a + '.' + c} for c in ('Root', 'Veil', 'Title', 'Fijo', 'Audio')])
        if 'BP_Alma' in a: return ret([])
        return ret([{'refPath': P + 'BP_VRPawn_SC_C_0.VROrigin'}, {'refPath': P + 'BP_VRPawn_SC_C_0.Camera'}])
    if n == 'get_root_component': return ret({'refPath': p['actor']['refPath'] + '.Root'})
    if n == 'get_parent_component':
        c = p['component']['refPath']
        if 'BP_Obra_SC_C_0.' in c: return ret(None if c.endswith('Root') else {'refPath': P + 'BP_Obra_SC_C_0.Root'})
        return ret({'refPath': P + 'BP_VRPawn_SC_C_0.VROrigin'})
    if n == 'set_parent_component':
        c = p['component']['refPath']; par = p['parent']['refPath'] if p['parent'] else None
        if c.endswith('Camera'): W['cam_parent'] = 'rig' if par and 'TargetPoint_9' in par else 'VROrigin'
        elif 'TargetPoint_9' in c:
            if par and par.endswith('Camera'): W['rig_parent'] = 'cam'
            else:
                l, r = cam(); W['rig'] = {'l': l, 'r': r}; W['rig_parent'] = None
        elif 'Caja_Control' in c: W['ctl_parent'] = 'cam' if par else None
        return ret(True)
    if n == 'set_properties': return ret(True)
    if n == 'get_properties':
        r = p['instance']['refPath']
        if r.endswith('BP_Obra_SC_C_0'): W['t'] += 0.05; return ret(json.dumps({'TourT': W['t']}))
        if 'BP_Obra_SC_C_0.' in r:
            c = r.split('.')[-1]; cl, cr = cam()
            def R(l, rot, ab): return ret(json.dumps({'RelativeLocation': dict(zip('xyz', l)), 'RelativeRotation': dict(zip(['pitch','yaw','roll'], rot)), 'RelativeScale3D': {'x':1,'y':1,'z':1}, 'bAbsoluteLocation': ab, 'bAbsoluteRotation': ab, 'bAbsoluteScale': False}))
            if c == 'Root': return R([0,0,0],[0,0,0],False)
            if c == 'Veil': return R(VEIL(cl, cr), [0,0,0], True)
            if c == 'Title': l, rr = front([150,0,0]); return R(l, rr, True) if TITLE_SIGUE else R([400,0,120],[0,180,0],True)
            if c == 'Fijo': return R([10,0,0],[0,0,0],False)
            return ret(json.dumps({}))
        return ret(json.dumps({'Mobility': 'Movable'}))
    nm = p.get('actor', {}).get('refPath', '').split('.')[-1] if 'actor' in p else ''
    if n == 'get_actor_transform':
        l, r, b = actor(nm); return ret({'location': dict(zip('xyz', l)), 'rotation': dict(zip(['pitch', 'yaw', 'roll'], r))})
    if n == 'get_actor_bounds':
        l, r, b = actor(nm); return ret({'origin': dict(zip('xyz', b)), 'boxExtent': {'x': 128, 'y': 128, 'z': 128}})
    if n == 'set_actor_transform':
        if nm == 'TargetPoint_9':
            x = p['xform']; W['rig'] = {'l': [x['location'][k] for k in 'xyz'], 'r': [x['rotation'][k] for k in ['pitch', 'yaw', 'roll']]}
        return ret(True)
    if n == 'write_file': WRITES[p['file_path']] = p['content']; return ret(True)
    return ret(None)
CASOS = [('', True, 'velo en el ojo, titulo pegado'), ('Caja_Control', True, 'idem + control'), ('', False, 'titulo fijo (la Obra sana)'),
         ('', 'giro', 'velo delante del ojo (gira)')]
for ctl, tit, desc in CASOS:
    TITLE_SIGUE = tit is True
    if tit == 'giro': VEIL = lambda cl, cr: front([30, 0, 0])[0]
    else: VEIL = lambda cl, cr: cl
    print('== caso:', desc)
    W.update({'t': 0.0, 'cam_parent': 'VROrigin', 'rig_parent': None, 'ctl_parent': None, 'rig': {'l': [500, 0, 0], 'r': [0, 0, 0]}})
    g = {'execute_tool': execute_tool}
    exec(code.replace("CONTROL_PEGAR = ''", "CONTROL_PEGAR = %r" % ctl), g)
    r = g['run']()
    print('control=%r' % ctl, r['veredicto'], r['instrumento'])
    print('   no permitidos:', r['no_permitidos'])
    print('   permitidos:', r['permitidos'], ' movida:', r['movida'], ' err:', r['err'])
    o = json.loads(list(WRITES.values())[-1]); print('   se mueven solos:', o['se_mueven_solos'])
