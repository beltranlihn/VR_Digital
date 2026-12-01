# tk39_gen.py (MEC 17:15) · TK-39 fase 1 (alcance recortado por el director 17:10): genera out/tk39_dsl.json con las funciones del lab v2.
# 5 ranuras con mano FIJA: 0 mando R (der) · 1 mando L (izq) · 2 sensor R (der) · 3 sensor L (izq) · 4 paleta (izq).
# Fuente de las poses = perillas de la INSTANCIA del lab: PoseMando y PoseSensor (lado DERECHO) y PosePaleta (su lado real, IZQUIERDO).
# Izquierda = Espejo(derecha) o K:  K0 (sensor, malla simetrica) = I ; K1 (mando, malla L = espejo X) = Rz 180 local.
# Espejo por vectores (sin Break): loc = TL(t,0)*(1,-1,1); X = TD(t,X)*(1,-1,1); Z = TD(t,Z)*(1,-1,1); rot = MakeRotFromXZ(+-X, Z); esc = |TL(t,X)-TL(t,0)|.
# Vista previa (REV): raices PF<k> (flotante en Base<k>) y PO<k> (objeto sobre su mano de referencia, en PoseDe(k)); las mallas son
# componentes con bHiddenInGame (los pone tk39_comp.py). LabPrev (Construction Script) es el unico escritor de esas raices.
import json
TOQUE_CM = 9.0
H = [0, 1, 0, 1, 1]
LAB = '/Game/SoulCharger/ObraV7/Blueprints/Lab/'
CLASES = [LAB + 'BP_ObjMandoRV7_SC.BP_ObjMandoRV7_SC_C', LAB + 'BP_ObjMandoLV7_SC.BP_ObjMandoLV7_SC_C',
          LAB + 'BP_ObjSensorV7_SC.BP_ObjSensorV7_SC_C', LAB + 'BP_ObjSensorV7_SC.BP_ObjSensorV7_SC_C',
          LAB + 'BP_ObjPaletaV7_SC.BP_ObjPaletaV7_SC_C']
ARMC = '/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC.BPC_ArmadoV7_SC_C'
GAT = {'axis': (0.976, -0.2177, -0.0083), 'sign': -1.0, 'deg': 14.0, 'speed': 18.0}
def V(n): return '(Variables|Default|Get%s)' % n
def C(n): return '(Variables|Default|Get%s)' % n   # componente nativo: en este BP se lee como variable (visto 17:30)
def vec(x, y, z): return '(Math|Vector|MakeVector %s %s %s)' % (x, y, z)
def call(k, a): return '(Class|BPCArmadoV7SC|%s %s)' % (k, a)
def fase(a): return '(Class|BPCArmadoV7SC|GetFase %s)' % a
def TL(t, v): return '(Math|Transform|TransformLocation %s %s)' % (t, v)
def TD(t, v): return '(Math|Transform|TransformDirection %s %s)' % (t, v)
M = vec(1.0, -1.0, 1.0)
def espejo(t, k1):
    loc = '(* %s %s)' % (TL(t, vec(0.0, 0.0, 0.0)), M)
    x = '(* %s %s)' % (TD(t, vec(1.0, 0.0, 0.0)), M)
    z = '(* %s %s)' % (TD(t, vec(0.0, 0.0, 1.0)), M)
    if k1: x = '(* %s -1.0)' % x
    rot = '(Math|Rotator|MakeRotfromXZ %s %s)' % (x, z)
    s = '(Math|Vector|VectorLength (- %s %s))' % (TL(t, vec(1.0, 0.0, 0.0)), TL(t, vec(0.0, 0.0, 0.0)))
    return '(Math|Transform|MakeTransform %s %s (Math|Vector|MakeVector %s %s %s))' % (loc, rot, s, s, s)
def pose_expr(k):
    return [V('PoseMando'), espejo(V('PoseMando'), True), V('PoseSensor'), espejo(V('PoseSensor'), False), V('PosePaleta')][k]
def dsl_posede(k):
    return '(fn PoseDe%d ()\n  (Variables|Default|SetPoseTmp %s))' % (k, pose_expr(k))
def dsl_prev():
    s = '(fn LabPrev ()\n'
    for k in range(5):
        s += '  (Transformation|SetRelativeTransform %s %s)\n' % (C('PF%d' % k), V('Base%d' % k))
        s += '  (CallFunction|PoseDe%d)\n  (Transformation|SetRelativeTransform %s %s)\n' % (k, C('PO%d' % k), V('PoseTmp'))
    return s.rstrip('\n') + ')'
def grip(k): return V('GripL') if H[k] else V('GripR')
def soltando(h):
    t = ['(== %s 3)' % V('Est%d' % j) for j in range(5) if H[j] == h]
    e = t[-1]
    for x in reversed(t[:-1]): e = '(or %s %s)' % (x, e)
    return e
def ocupada(h):
    t = ['(or (== %s 1) (== %s 3))' % (V('Est%d' % j), V('Est%d' % j)) for j in range(5) if H[j] == h]
    e = t[-1]
    for x in reversed(t[:-1]): e = '(or %s %s)' % (x, e)
    return e
def en_mano(h):
    js = [j for j in range(5) if H[j] == h]
    e = '-1'
    for j in reversed(js): e = '(select (and (>= %s 1) (<= %s 3)) %d %s)' % (V('Est%d' % j), V('Est%d' % j), j, e)
    return e
def bob(k): return vec(0.0, 0.0, '(* 0.8 (Math|Trig|Sin(Radians) (+ (* 1.5708 %s) %s)))' % (V('T'), round(2.1 * k, 3)))
def dsl_paso(k):
    h = H[k]
    s = '(fn Paso%d ()\n  (bind _est %s)\n' % (k, V('Est%d' % k))
    s += '  (if (== _est 0)\n    (Transformation|SetActorLocation %s (+ %s %s))\n    (else\n' % (V('Obj%d' % k), TL(V('Base%d' % k), vec(0.0, 0.0, 0.0)), bob(k))
    s += '      (if (and (== _est 1) (not %s))\n' % soltando(h)
    s += '        (Transformation|AttachActorToComponent %s %s "None" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)\n' % (V('Obj%d' % k), grip(k))
    s += '        (CallFunction|PoseDe%d)\n        (Transformation|SetActorRelativeTransform %s %s)\n' % (k, V('Obj%d' % k), V('PoseTmp'))
    s += '        ' + call('ArmarDesdeCero', V('Arm%d' % k)) + '\n'
    s += '        (Variables|Default|SetEst%d 2)\n        (else\n' % k
    s += '          (if (and (== _est 3) (== %s 0))\n' % fase(V('Arm%d' % k))
    s += '            (Transformation|DetachFromActor %s "KeepWorld" "KeepWorld" "KeepWorld")\n' % V('Obj%d' % k)
    s += '            (Transformation|SetActorTransform %s %s)\n' % (V('Obj%d' % k), V('Base%d' % k))
    s += '            ' + call('ArmarDesdeCeroMudo', V('Arm%d' % k)) + '\n'
    s += '            (Variables|Default|SetEst%d 4)\n            (else\n' % k
    s += '              (if (and (== _est 4) (== %s 2))\n                (Variables|Default|SetEst%d 0)))))))))' % (fase(V('Arm%d' % k)), k)
    return s
def dsl_toque(k):
    h = H[k]; G = 'GripL' if h else 'GripR'
    dist = '(Math|Vector|Distance(Vector) (Transformation|GetWorldLocation %s) (Transformation|GetActorLocation %s))' % (V(G), V('Obj%d' % k))
    s = '(fn Toque%d ()\n  (Utilities|IsValid %s\n    (:"Is Valid"\n' % (k, V(G))
    s += '      (bind _dentro (< %s %s))\n' % (dist, TOQUE_CM)
    s += '      (if (and _dentro (and (not %s) (and (== %s 0) (not %s))))\n' % (V('Prev%d' % k), V('Est%d' % k), V('OcupadaL' if h else 'OcupadaR'))
    for j in range(5):
        if j == k or H[j] != h: continue
        s += '        (if (== %s 2)\n          (Variables|Default|SetEst%d 3)\n          %s)\n' % (V('Est%d' % j), j, call('Desarmar', V('Arm%d' % j)))
    s += '        (Variables|Default|SetEst%d 1))\n' % k
    s += '      (Variables|Default|SetPrev%d _dentro))))' % k
    return s
def dsl_gatillo():
    ax, sg, dg, sp = GAT['axis'], GAT['sign'], GAT['deg'], GAT['speed']
    sh = lambda L: '(Math|Float|Max(Float) (select (Input|EnhancedActionValues|IA_Shoot_' + L + ') 1.0 0.0) (Math|Float|Clamp(Float) (Input|EnhancedActionValues|IA_Hand_IndexCurl_' + L + ')))'
    s = '(fn Gatillo (Dt)\n'
    for k, lado, gat, gv, eje in ((0, 'Right', 'GatR', 'GatVR', vec(ax[0], ax[1], ax[2])), (1, 'Left', 'GatL', 'GatVL', vec(ax[0], -ax[1], -ax[2]))):
        s += '  (if (== %s 2)\n' % V('Est%d' % k)
        s += '    (Variables|Default|Set%s (Math|Interpolation|FInterpTo %s %s Dt %s))\n' % (gv, V(gv), sh(lado), sp)
        s += '    (Transformation|SetRelativeRotation %s (Math|Vector|RotatorFromAxisAndAngle %s (* %s (* %s %s)))))\n' % (V(gat), eje, sg, V(gv), dg)
    return s.rstrip('\n') + ')'
def dsl_pawn():
    return ('(fn LabPawn ()\n  (Utilities|IsValid %s\n    (:"Is Not Valid"\n' % V('GripR') +
            '      (Utilities|IsValid (Game|GetPlayerPawn 0)\n        (:"Is Valid"\n'
            '          (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SceneComponent")\n'
            '            (if (Utilities|String|Contains (Utilities|GetObjectName _c) "MotionControllerRightGrip") (Variables|Default|SetGripR _c))\n'
            '            (if (Utilities|String|Contains (Utilities|GetObjectName _c) "MotionControllerLeftGrip") (Variables|Default|SetGripL _c))\n'
            '            (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandRight") (Variables|Default|SetHandR _c))\n'
            '            (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandLeft") (Variables|Default|SetHandL _c))))))))')
def dsl_init():
    s = '(fn LabInit ()\n  (Input|EnableInput self (Game|GetPlayerController 0))\n'
    for k in range(5):
        s += '  (Variables|Default|SetObj%d (Game|SpawnActorfromClass "%s" %s "AlwaysSpawn"))\n' % (k, CLASES[k], V('Base%d' % k))
        s += '  (Variables|Default|SetArm%d (Utilities|Casting|CastToBPC_ArmadoV7_SC (Actor|GetComponentbyClass %s "%s")))\n' % (k, V('Obj%d' % k), ARMC)
        s += '  (Variables|Default|SetEst%d 0)\n' % k
    for k, var in ((0, 'GatR'), (1, 'GatL')):
        s += '  (for _g (Actor|GetComponentsByClass %s "/Script/Engine.StaticMeshComponent")\n    (if (Utilities|String|Contains (Utilities|GetObjectName _g) "Gatillo") (Variables|Default|Set%s _g)))\n' % (V('Obj%d' % k), var)
    s += '  (Variables|Default|SetEnManoR -1)\n  (Variables|Default|SetEnManoL -1))'
    return s
def dsl_tick():
    s = '(fn LabTick (Dt)\n  (bind _dt (Math|Float|Min(Float) Dt 0.0333))\n  (Variables|Default|SetT (+ %s _dt))\n  (CallFunction|LabPawn)\n' % V('T')
    s += '  (Variables|Default|SetOcupadaR %s)\n  (Variables|Default|SetOcupadaL %s)\n' % (ocupada(0), ocupada(1))
    for k in range(5): s += '  (CallFunction|Paso%d)\n' % k
    for k in range(5): s += '  (CallFunction|Toque%d)\n' % k
    s += '  (Variables|Default|SetEnManoR %s)\n  (Variables|Default|SetEnManoL %s)\n' % (en_mano(0), en_mano(1))
    s += '  (CallFunction|Gatillo :Dt _dt)\n'
    vl = '(Utilities|IsValid %s (:"Is Valid" (Rendering|SetVisibility %s (== %s -1))))' % (V('HandL'), V('HandL'), V('EnManoL'))
    s += '  (Utilities|IsValid %s\n    (:"Is Valid" (Rendering|SetVisibility %s (== %s -1)) %s)\n    (:"Is Not Valid" %s)))' % (V('HandR'), V('HandR'), V('EnManoR'), vl, vl)
    return s
def funciones():
    f = [('PoseDe%d' % k, dsl_posede(k), []) for k in range(5)]
    f += [('LabPrev', dsl_prev(), []), ('LabPawn', dsl_pawn(), []), ('Gatillo', dsl_gatillo(), [('Dt', 'float')])]
    f += [('Paso%d' % k, dsl_paso(k), []) for k in range(5)] + [('Toque%d' % k, dsl_toque(k), []) for k in range(5)]
    f += [('LabInit', dsl_init(), []), ('LabTick', dsl_tick(), [('Dt', 'float')])]
    return f
def variables():
    v = [('T', 'float'), ('GatVR', 'float'), ('GatVL', 'float'), ('EnManoR', 'int'), ('EnManoL', 'int'), ('OcupadaR', 'bool'), ('OcupadaL', 'bool'),
         ('PoseTmp', 'Transform'), ('PoseMando', 'Transform'), ('PoseSensor', 'Transform'), ('PosePaleta', 'Transform')]
    o = [('GripR', '/Script/Engine.SceneComponent'), ('GripL', '/Script/Engine.SceneComponent'), ('HandR', '/Script/Engine.SceneComponent'),
         ('HandL', '/Script/Engine.SceneComponent'), ('GatR', '/Script/Engine.SceneComponent'), ('GatL', '/Script/Engine.SceneComponent')]
    for k in range(5):
        v += [('Est%d' % k, 'int'), ('Base%d' % k, 'Transform'), ('Prev%d' % k, 'bool')]
        o += [('Obj%d' % k, '/Script/Engine.Actor'), ('Arm%d' % k, ARMC)]
    return v, o
# las de TK-38 que ya no se usan (se borran con el neutro abierto, REV): variables y funciones
BORRAR_VARS = ['GatV'] + ['Mano%d' % e for e in range(3)] + ['BaseLoc%d' % e for e in range(3)] + ['PoseFuente%d' % e for e in range(3)] + \
    ['Prev%s%d' % (h, e) for h in 'RL' for e in range(3)] + ['Pose0_0R', 'Pose0_0L', 'Pose0_1R', 'Pose0_1L', 'Pose1_0R', 'Pose1_0L', 'Pose2_0R', 'Pose2_0L',
    'Origen0_0', 'Origen0_1', 'Origen1_0', 'Origen2_0', 'Obj3', 'Arm3']
BORRAR_FUNCS = ['Pose0', 'Pose1', 'Pose2'] + ['Toque%s%d' % (h, e) for h in 'RL' for e in range(3)]
REESCRIBIR = ['LabPawn', 'Gatillo', 'Paso0', 'Paso1', 'Paso2', 'LabInit', 'LabTick']
if __name__ == '__main__':
    v, o = variables(); F = funciones()
    ie = ['PoseMando', 'PoseSensor', 'PosePaleta'] + ['Base%d' % k for k in range(5)]
    out = {'vars': v, 'objs': o, 'funcs': [[n, c, ps] for n, c, ps in F], 'ie': ie, 'borrar_vars': BORRAR_VARS, 'borrar_funcs': BORRAR_FUNCS, 'reescribir': REESCRIBIR}
    json.dump(out, open('../../out/tk39_dsl.json', 'w', encoding='utf-8'))
    print('funciones', len(F), 'vars', len(v), 'objs', len(o), 'bytes', len(json.dumps(out)), 'desbalanceadas', [n for n, c, _ in F if c.count('(') != c.count(')')])
