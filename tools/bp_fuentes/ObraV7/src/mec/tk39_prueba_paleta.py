# tk39_prueba_paleta.py (MEC 18:55) · TK-39: prueba corta del fader y del ERASER en PIE. NO termina con result=run(). NO arranca PIE:
# StartPIE va en una llamada aparte (regla del 12:53); cada PASO es una llamada corta (< 5 s). Lab en Test_V7Objetos.
# Orden: StartPIE -> PASO 'preparar' -> 'ir' C2 -> 'leer' (si HoverColor = 1 en vez de 2, SIGNO_X = -1) -> 'ir' fader_bajo -> 'leer'
#        -> 'ir' fader_medio -> 'leer' -> 'ir' fader_alto -> 'leer' -> 'ir' erase -> 'leer' -> 'ir' fuera -> 'leer' (UndoPulse baja) -> StopPIE.
# Esperado (zonas de TK-18b, cm del modelo): fader_bajo (phi -0,5 rad) -> Thickness ~0,08 · medio (0) -> 0,50 · alto (+0,5) -> 0,92;
#   erase -> HoverUndo true y UndoPulse 1 (despues baja a 0 en ~0,35 s) · fuera -> todos los Hover en -1/false.
#   Con SIGNO_X = -1 el fader se lee al reves (1 - T): por eso se calibra primero con C2.
import json, math
PASO = 'preparar'
OBJETIVO = 'C2'
SIGNO_X = 1.0
W = '/Game/SoulCharger/ObraV7/Maps/UEDPIE_0_Test_V7Objetos.Test_V7Objetos:PersistentLevel.'
P = W + 'BP_VRPawn_SC_C_0'
L = W + 'BP_ObjetosLab_SC_C_0'
A = W + 'BP_DrawPaletteV7_SC_C_0'
M = W + 'BP_ObjMandoRV7_SC_C_0'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
def arco(phi): return (11.8 * math.sin(phi), -17.8 + 11.8 * math.cos(phi), 4.5)
OBJ = {'C2': (2.788, -0.422, 4.2), 'fader_bajo': arco(-0.5), 'fader_medio': arco(0.0), 'fader_alto': arco(0.5),
       'erase': (0.0, -12.2, 5.4), 'fuera': (0.0, 30.0, 20.0)}
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def gp(r, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props})
    try: return json.loads(v) if isinstance(v, str) else {}
    except BaseException: return {}
def R(p, y, r):
    # matriz de rotacion de UE (FRotationMatrix): columnas = ejes X, Y, Z del actor
    p, y, r = math.radians(p), math.radians(y), math.radians(r)
    sp, cp, sy, cy, sr, cr = math.sin(p), math.cos(p), math.sin(y), math.cos(y), math.sin(r), math.cos(r)
    X = (cp * cy, cp * sy, sp)
    Y = (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp)
    Z = (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)
    return X, Y, Z
def aplicar(x, v):
    X, Y, Z = R(x['rotation']['pitch'], x['rotation']['yaw'], x['rotation']['roll'])
    s = x['scale']['x']
    return tuple(x['location'][k] + s * (X[i] * v[0] + Y[i] * v[1] + Z[i] * v[2]) for i, k in enumerate('xyz'))
def run():
    out = {}
    ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if pie is not True: return {'err': 'PIE no corre: StartPIE aparte'}
    if PASO == 'preparar':
        ok, x = T(AC + 'get_actor_transform', {'actor': {'refPath': P}}); z = x['location']['z']; out['pawn'] = json.dumps(x)
        T(OT + 'set_properties', {'instance': {'refPath': P + '.MotionControllerLeftGrip'}, 'values': json.dumps({'relativeLocation': '(X=0.000000,Y=-60.000000,Z=0.000000)'})})
        b = lambda y: {'location': {'x': 0, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 180, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
        T(OT + 'set_properties', {'instance': {'refPath': L}, 'values': json.dumps({'Base0': b(0)})})
        T(OT + 'set_properties', {'instance': {'refPath': L}, 'values': json.dumps({'Base4': b(-60)})})
    elif PASO == 'ir':
        ok, xp = T(AC + 'get_actor_transform', {'actor': {'refPath': P}})
        ok, xm = T(AC + 'get_actor_transform', {'actor': {'refPath': M}})
        ok, xa = T(AC + 'get_actor_transform', {'actor': {'refPath': A}})
        pr = gp(L + '.Punta', ['relativeLocation'])['relativeLocation']
        g = gp(P + '.MotionControllerLeftGrip', ['relativeLocation'])['relativeLocation']
        o = OBJ[OBJETIVO]; o = (SIGNO_X * o[0], o[1], o[2])
        tip = aplicar(xm, (pr['x'], pr['y'], pr['z'])); key = aplicar(xa, o)
        d = [tip[i] - key[i] for i in range(3)]
        # el grip cuelga de VROrigin (raiz del pawn): el delta de mundo se lleva al marco del pawn (solo yaw)
        yw = math.radians(xp['rotation']['yaw']); c, s = math.cos(yw), math.sin(yw)
        dl = (c * d[0] + s * d[1], -s * d[0] + c * d[1], d[2])
        n = (g['x'] + dl[0], g['y'] + dl[1], g['z'] + dl[2])
        T(OT + 'set_properties', {'instance': {'refPath': P + '.MotionControllerLeftGrip'}, 'values': json.dumps({'relativeLocation': '(X=%f,Y=%f,Z=%f)' % n})})
        out['objetivo'] = OBJETIVO; out['delta'] = json.dumps([round(v, 2) for v in d]); out['grip_nuevo'] = json.dumps([round(v, 2) for v in n])
    out['lab'] = json.dumps(gp(L, ['Est0', 'Est4', 'PalPrevC', 'PalPrevU']))
    out['arte'] = json.dumps(gp(A, ['SelectedColor', 'HoverColor', 'SelectedBrush', 'HoverBrush', 'HoverUndo', 'UndoPulse', 'Thickness']))
    out['perilla'] = json.dumps(gp(A + '.PZKnob', ['relativeLocation']))
    out['log'] = json.dumps(LOG[:3])
    return out
