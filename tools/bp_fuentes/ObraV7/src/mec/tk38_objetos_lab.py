# tk38_objetos_lab.py (MEC, 2026-11-23 16:00) · TK-38: laboratorio de objetos en la mano (turnos/TK-38-MEC-objetos-lab.md). NO termina con
# result=run(). Idempotente. Regla de TURNO: < 60 s por corrida, sin PIE adentro. El sandbox no tiene exec: pegar.
# FASE 'fuentes' (lectura): las poses en la mano copiadas de los rigs (con su ORIGEN) -> out/tk38_poses.json. Una fuente por corrida (FUENTE).
# FASE 'sondear' (Test_QuestCtrl, lectura): type_id de los nodos que no estan verificados (Distance, Detach, SetActorTransform, BPC_ArmadoV7...).
# FASE 'nivel'   : Test_V7Objetos = copia de Test_QuestCtrl + 3 TargetPoints lab_* + BP_ManosV7_SC (conteo; guarda el nivel nuevo).
# FASE 'crear'   (Test_QuestCtrl): BP_ObjetosLab_SC (variables con poses + origen, PoseFuente por objeto, toque, secuencia, manos, flote,
#                gatillo); compila; guarda.
# FASE 'colocar' (Test_V7Objetos): el laboratorio con Base0..2 = transform de los TargetPoints, Clase0..2 = actores armables de ANI y las
#                poses de out/tk38_poses.json.
# Estados por objeto (Est): 0 flota armado · 1 se oculta para ir a la mano (desarmado 0,05 s en SILENCIO) · 2 en la mano (Armar 1,5 s, In)
#   · 3 se suelta (Desarmar 1,2 s, Out) · 4 se rearma en su lugar EN SILENCIO (decision del director). La mano se ve solo si no tiene objeto.
import json, math, time
FASE = 'fuentes'
FUENTE = 'seqrig'
OBJ = ['Mando', 'Sensor', 'Paleta']
# candidatas por objeto: (clave, nivel, patron del actor, propiedad R, propiedad L, nota). La PRIMERA es la por defecto (nota 1 de REV).
FUENTES = {
    'Mando': [('seqrig', '/Game/SoulCharger/ObraV7/Maps/V7_Attracting', 'SeqRig', ('qCtrlLocR', 'qCtrlRotR'), ('qCtrlLocL', 'qCtrlRotL'), 'MountQCtrl (laser de resultados / Attracting)'),
              ('usertool', '/Game/SoulCharger/ObraV7/L_SoulCharger_V7', 'UserToolV7', 'MandoXfR', 'MandoXfL', 'UserTool (Entering/Recognizing)'),
              ('harp', '/Game/SoulCharger/ObraV7/Maps/V7_Attracting', 'Harp', ('qCtrlLocR', 'qCtrlRotR'), ('qCtrlLocL', 'qCtrlRotL'), 'MountQCtrl del hang (si existe)')],
    'Sensor': [('usertool', '/Game/SoulCharger/ObraV7/L_SoulCharger_V7', 'UserToolV7', 'SensorXfR', 'SensorXfL', 'UserTool (Entering/Recognizing)'),
               ('hall', '/Game/SoulCharger/ObraV7/Maps/V7_Hall', 'UserTool', 'SensorXfR', 'SensorXfL', 'UserTool del Hall (si lo hay)')],
    'Paleta': [('tbdirector', '/Game/SoulCharger/ObraV7/Maps/V7_Surrounding', 'TBDirector', 'PALETA', 'PALETA', 'MountPalette+PlacePalette+ArtOffset/ArtRot (+P18-1)')]}
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
LAB_LV = '/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
LBP = HF + '/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
ARMC = HF + '/BPC_ArmadoV7_SC.BPC_ArmadoV7_SC_C'
QCC = '/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C'
M2 = '/Game/SoulCharger/ObraV7/Modelos/MandoV2/'
MI2 = '/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_Mando2_SC.MI_Mando2_SC'
TOQUE_CM = 9.0
IDS = {}   # los completa 'sondear' (o se fijan a mano): Distance, Detach, SetActorTransform, SetActorLocation, Armar, Desarmar, SetDuraciones, GetFase, Get/SetSonidoIn/Out
def I(k, d): return IDS.get(k, d)
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def neutro():
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    return str(cur) == NEUTRO and pie is False
def gp(r, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props})
    try: return json.loads(v) if isinstance(v, str) else {}
    except BaseException: return {}
# ------------------------------------------------------------ fuentes (una por corrida: el nivel de la fuente tiene que estar abierto)
def fuentes():
    ok, cur = T(SC + 'get_current_level', {})
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk38_poses.json'})
    try: poses = json.loads(s) if ok and s else {}
    except BaseException: poses = {}
    if not isinstance(poses, dict): poses = {}
    hechas = []
    for obj, cands in FUENTES.items():
        for clave, nivel, pat, pr, pl, nota in cands:
            if clave != FUENTE or str(cur) != nivel: continue
            ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
            acts = [rp(x) for x in (a if isinstance(a, list) else []) if pat in rp(x).split('.')[-1]]
            if not acts: poses[obj + '|' + clave] = {'err': 'sin actor ' + pat + ' en ' + nivel}; continue
            act = acts[0]
            if pr == 'PALETA':
                d = gp(act, ['PaletteOffset', 'PaletteRot', 'MirrorPalette', 'bMirrorLeft'])
                poses[obj + '|' + clave] = {'origen': nivel + ' · ' + act.split('.')[-1] + ' · PaletteOffset/PaletteRot (+ ArtOffset/ArtRot del CDO de BP_TBPalette, + P18-1)', 'nota': nota, 'crudo': d}
            else:
                def leer(p):
                    if isinstance(p, tuple):
                        d = gp(act, list(p)); return {'location': d.get(p[0]), 'rotation': d.get(p[1])}
                    return gp(act, [p]).get(p)
                poses[obj + '|' + clave] = {'origen': nivel + ' · ' + act.split('.')[-1] + ' · ' + str(pr) + ' / ' + str(pl), 'nota': nota, 'R': leer(pr), 'L': leer(pl)}
            hechas.append(obj + '|' + clave)
    if 'Paleta|tbdirector' in hechas:
        ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': '/SC_Draw/Blueprints/BP_TBPalette.BP_TBPalette'}})
        poses['Paleta|tbdirector']['art'] = gp(rp(cdo), ['ArtOffset', 'ArtRot', 'ArtScale'])
    T(AS + 'write_file', {'file_path': O + 'tk38_poses.json', 'content': json.dumps(poses, indent=0)})
    return {'nivel': str(cur), 'fuente': FUENTE, 'hechas': hechas, 'todas': list(poses.keys())}
# ------------------------------------------------------------ sondear
def sondear():
    out = {}
    G = {'refPath': '/Game/SoulCharger/ObraV7/Blueprints/BP_SeqRigV7_SC.BP_SeqRigV7_SC:EventGraph'}
    for f in ('Distance', 'DetachFromActor', 'SetActorTransform', 'SetActorLocation', 'SpawnActorfromClass', 'CastToBPC_ArmadoV7',
              'BPCArmadoV7SC|Armar', 'BPCArmadoV7SC|Desarmar', 'BPCArmadoV7SC|SetDuraciones', 'BPCArmadoV7SC|GetFase',
              'BPCArmadoV7SC|GetSonidoIn', 'BPCArmadoV7SC|SetSonidoIn', 'BPCArmadoV7SC|GetSonidoOut', 'BPCArmadoV7SC|SetSonidoOut', 'IA_Shoot_Right', 'IA_Hand_IndexCurl_Right'):
        ok, c = T(BT + 'find_node_types', {'graph': G, 'type_id_filter': f, 'context_pins': []})
        out[f] = [tid(x) for x in (c if isinstance(c, list) else [])][:4]
    return out
# ------------------------------------------------------------ DSL generado (contrato de ANI, TK-38 "Parte ANI")
# Entidades: 0 mando (dos actores: Obj0 = R flota, Obj3 = L, oculto en el punto), 1 sensor (Obj1), 2 paleta (Obj2). Arm<k> = su BPC_ArmadoV7_SC.
LAB_CL = '/Game/SoulCharger/ObraV7/Blueprints/Lab/'
CLASES = [LAB_CL + 'BP_ObjMandoRV7_SC.BP_ObjMandoRV7_SC_C', LAB_CL + 'BP_ObjSensorV7_SC.BP_ObjSensorV7_SC_C',
          LAB_CL + 'BP_ObjPaletaV7_SC.BP_ObjPaletaV7_SC_C', LAB_CL + 'BP_ObjMandoLV7_SC.BP_ObjMandoLV7_SC_C']
NCAND = [2, 1, 1]          # Mando: seqrig, usertool · Sensor: usertool · Paleta: tbdirector
CAND = [['Mando|seqrig', 'Mando|usertool'], ['Sensor|usertool'], ['Paleta|tbdirector']]
GAT = {'axis': (0.976, -0.2177, -0.0083), 'sign': 1.0, 'deg': 14.0, 'speed': 18.0}   # 'sondear' los lee del CDO de BP_QuestCtrl_SC
def V(n): return '(Variables|Default|Get%s)' % n
def ACT(e): return ('(select (== %s 1) %s %s)' % (V('Mano0'), V('Obj3'), V('Obj0'))) if e == 0 else V('Obj%d' % e)
def ARM(e): return ('(select (== %s 1) %s %s)' % (V('Mano0'), V('Arm3'), V('Arm0'))) if e == 0 else V('Arm%d' % e)
def FA(e): return V('Obj0') if e == 0 else V('Obj%d' % e)
def FARM(e): return V('Arm0') if e == 0 else V('Arm%d' % e)
def call(k, a): return '(' + I(k, 'Class|BPCArmadoV7SC|' + k) + ' ' + a + ')'
def fase(a): return '(' + I('GetFase', 'Class|BPCArmadoV7SC|GetFase') + ' ' + a + ')'
def soltando(hexpr):
    # alguna entidad de esa mano se esta desarmando (Est 3)
    t = ['(and (== %s %s) (== %s 3))' % (V('Mano%d' % j), hexpr, V('Est%d' % j)) for j in range(3)]
    return '(or %s (or %s %s))' % (t[0], t[1], t[2])
def ocupada(h):
    t = ['(and (== %s %d) (or (== %s 1) (== %s 3)))' % (V('Mano%d' % j), h, V('Est%d' % j), V('Est%d' % j)) for j in range(3)]
    return '(or %s (or %s %s))' % (t[0], t[1], t[2])
def dsl_paso(e):
    grip = '(select (== %s 1) %s %s)' % (V('Mano%d' % e), V('GripL'), V('GripR'))
    pose = '(CallFunction|Pose%d :bL (== %s 1))' % (e, V('Mano%d' % e))
    bob = '(Math|Vector|MakeVector 0.0 0.0 (* 0.8 (Math|Trig|Sin(Radians) (+ (* 1.5708 %s) %s))))' % (V('T'), round(2.1 * e, 3))
    s = '(fn Paso%d ()\n  (bind _est %s)\n' % (e, V('Est%d' % e))
    s += '  (if (== _est 0)\n    (' + I('SetActorLocation', 'Transformation|SetActorLocation') + ' %s (+ %s %s))\n    (else\n' % (FA(e), V('BaseLoc%d' % e), bob)
    s += '      (if (and (== _est 1) (not %s))\n' % soltando(V('Mano%d' % e))
    if e == 0:
        s += '        (Rendering|SetActorHiddenInGame %s (== %s 1))\n        (Rendering|SetActorHiddenInGame %s (not (== %s 1)))\n' % (V('Obj0'), V('Mano0'), V('Obj3'), V('Mano0'))
    s += '        (Transformation|AttachActorToComponent %s %s "None" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)\n' % (ACT(e), grip)
    s += '        %s\n        (Transformation|SetActorRelativeTransform %s %s)\n' % (pose, ACT(e), V('PoseTmp'))
    s += '        ' + call('ArmarDesdeCero', ARM(e)) + '\n'
    s += '        (Variables|Default|SetEst%d 2)\n        (else\n' % e
    s += '          (if (and (== _est 3) (== %s 0))\n' % fase(ARM(e))
    s += '            (' + I('DetachFromActor', 'Transformation|DetachFromActor') + ' %s "KeepWorld" "KeepWorld" "KeepWorld")\n' % ACT(e)
    if e == 0:
        s += '            (Rendering|SetActorHiddenInGame %s true)\n            (Rendering|SetActorHiddenInGame %s false)\n' % (V('Obj3'), V('Obj0'))
    s += '            (' + I('SetActorTransform', 'Transformation|SetActorTransform') + ' %s %s)\n' % (FA(e), V('Base%d' % e))
    s += '            ' + call('ArmarDesdeCeroMudo', FARM(e)) + '\n'
    s += '            (Variables|Default|SetMano%d -1)\n            (Variables|Default|SetEst%d 4)\n            (else\n' % (e, e)
    s += '              (if (and (== _est 4) (== %s 2))\n                (Variables|Default|SetEst%d 0)))))))))' % (fase(FARM(e)), e)
    return s
def dsl_toque(h, e):
    H = 'RL'[h]  # 0 = derecha, 1 = izquierda, como Paso, Ocupada y EnMano (corregido 16:30: estaba 'LR' y el objeto iba a la mano contraria)
    dist = '(' + I('Distance', 'Math|Vector|Distance') + ' (Transformation|GetWorldLocation %s) (Transformation|GetActorLocation %s))' % (V('Grip' + H), FA(e))
    s = '(fn Toque%s%d ()\n  (bind _dentro (< %s %s))\n' % (H, e, dist, TOQUE_CM)
    s += '  (if (and _dentro (and (not %s) (and (== %s 0) (not %s))))\n' % (V('Prev%s%d' % (H, e)), V('Est%d' % e), V('Ocupada' + H))
    for j in range(3):
        if j == e: continue
        s += '    (if (and (== %s %d) (== %s 2))\n      (Variables|Default|SetEst%d 3)\n      %s)\n' % (V('Mano%d' % j), h, V('Est%d' % j), j, call('Desarmar', ARM(j)))
    s += '    (Variables|Default|SetMano%d %d)\n    (Variables|Default|SetEst%d 1))\n' % (e, h, e)
    s += '  (Variables|Default|SetPrev%s%d _dentro))' % (H, e)
    return s
def dsl_pose(e):
    ex = None
    for k in reversed(range(NCAND[e])):
        v = '(select bL %s %s)' % (V('Pose%d_%dL' % (e, k)), V('Pose%d_%dR' % (e, k)))
        ex = v if ex is None else '(select (== %s %d) %s %s)' % (V('PoseFuente%d' % e), k, v, ex)
    return '(fn Pose%d (bL)\n  (Variables|Default|SetPoseTmp %s))' % (e, ex)
def en_mano(h):
    # que entidad tiene la mano h (Est >= 1 con Mano == h), o -1
    c = lambda j: '(and (== %s %d) (>= %s 1))' % (V('Mano%d' % j), h, V('Est%d' % j))
    return '(select %s 0 (select %s 1 (select %s 2 -1)))' % (c(0), c(1), c(2))
def dsl_tick():
    s = '(fn LabTick (Dt)\n  (bind _dt (Math|Float|Min(Float) Dt 0.0333))\n  (Variables|Default|SetT (+ %s _dt))\n  (CallFunction|LabPawn)\n' % V('T')
    s += '  (Variables|Default|SetOcupadaR %s)\n  (Variables|Default|SetOcupadaL %s)\n' % (ocupada(0), ocupada(1))
    for e in range(3): s += '  (CallFunction|Paso%d)\n' % e
    for H in 'RL':
        for e in range(3): s += '  (CallFunction|Toque%s%d)\n' % (H, e)
    # unico escritor de la visibilidad de las manos: se ve solo si no tiene objeto (tocado, en la mano o soltandose)
    s += '  (Variables|Default|SetEnManoR %s)\n  (Variables|Default|SetEnManoL %s)\n' % (en_mano(0), en_mano(1))
    # IsValid es nodo de ramas: nada puede ir despues de el en la misma linea (Gatillo antes; la mano L anidada en las dos ramas de la R)
    s += '  (CallFunction|Gatillo :Dt _dt)\n'
    vl = '(Utilities|IsValid %s (:"Is Valid" (Rendering|SetVisibility %s (== %s -1))))' % (V('HandL'), V('HandL'), V('EnManoL'))
    s += '  (Utilities|IsValid %s\n    (:"Is Valid" (Rendering|SetVisibility %s (== %s -1)) %s)\n    (:"Is Not Valid" %s)))' % (V('HandR'), V('HandR'), V('EnManoR'), vl, vl)
    return s
def dsl_gatillo():
    ax, sg, dg, sp = GAT['axis'], GAT['sign'], GAT['deg'], GAT['speed']
    sh = lambda L: '(Math|Float|Max(Float) (select (' + I('IA_Shoot_' + L, 'Input|EnhancedActionValues|IA_Shoot_' + L) + ') 1.0 0.0) (Math|Float|Clamp(Float) (' + I('IA_Hand_IndexCurl_' + L, 'Input|EnhancedActionValues|IA_Hand_IndexCurl_' + L) + ')))'
    bl = '(== %s 1)' % V('Mano0')
    eje = '(select %s (Math|Vector|MakeVector %s %s %s) (Math|Vector|MakeVector %s %s %s))' % (bl, ax[0], -ax[1], -ax[2], ax[0], ax[1], ax[2])
    s = '(fn Gatillo (Dt)\n  (if (== %s 2)\n' % V('Est0')
    s += '    (Variables|Default|SetGatV (Math|Interpolation|FInterpTo %s (select %s %s %s) Dt %s))\n' % (V('GatV'), bl, sh('Left'), sh('Right'), sp)
    s += '    (Transformation|SetRelativeRotation (select %s %s %s) (Math|Vector|RotatorFromAxisAndAngle %s (* %s (* %s %s))))))' % (bl, V('GatL'), V('GatR'), eje, sg, V('GatV'), dg)
    return s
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
    base = [V('Base0'), V('Base1'), V('Base2'), V('Base0')]
    for k in range(4):
        s += '  (Variables|Default|SetObj%d (%s "%s" %s "AlwaysSpawn"))\n' % (k, I('SpawnActorfromClass', 'Game|SpawnActorfromClass'), CLASES[k], base[k])
        s += '  (Variables|Default|SetArm%d (Utilities|Casting|CastToBPC_ArmadoV7_SC (Actor|GetComponentbyClass %s "%s")))\n' % (k, V('Obj%d' % k), ARMC)
    s += '  (Rendering|SetActorHiddenInGame %s true)\n' % V('Obj3')
    for k, var in ((0, 'GatR'), (3, 'GatL')):
        s += '  (for _g (Actor|GetComponentsByClass %s "/Script/Engine.StaticMeshComponent")\n    (if (Utilities|String|Contains (Utilities|GetObjectName _g) "Gatillo") (Variables|Default|Set%s _g)))\n' % (V('Obj%d' % k), var)
    for e in range(3): s += '  (Variables|Default|SetEst%d 0)\n  (Variables|Default|SetMano%d -1)\n' % (e, e)
    s += '  (Variables|Default|SetEnManoR -1)\n  (Variables|Default|SetEnManoL -1))'
    return s
def funciones(ncand=None):
    f = [('LabInit', dsl_init(), []), ('LabPawn', dsl_pawn(), []), ('Gatillo', dsl_gatillo(), [('Dt', 'float')]), ('LabTick', dsl_tick(), [('Dt', 'float')])]
    for e in range(3):
        f += [('Pose%d' % e, dsl_pose(e), [('bL', 'bool')]), ('Paso%d' % e, dsl_paso(e), [])]
        for h in (0, 1): f.append(('Toque%s%d' % ('RL'[h], e), dsl_toque(h, e), []))
    return f
def variables(ncand=None):
    v = [('T', 'float'), ('GatV', 'float'), ('EnManoR', 'int'), ('EnManoL', 'int'), ('OcupadaR', 'bool'), ('OcupadaL', 'bool'), ('PoseTmp', 'Transform')]
    o = [('GripR', '/Script/Engine.SceneComponent'), ('GripL', '/Script/Engine.SceneComponent'), ('HandR', '/Script/Engine.SceneComponent'),
         ('HandL', '/Script/Engine.SceneComponent'), ('GatR', '/Script/Engine.SceneComponent'), ('GatL', '/Script/Engine.SceneComponent')]
    for e in range(3):
        v += [('Est%d' % e, 'int'), ('Mano%d' % e, 'int'), ('Base%d' % e, 'Transform'), ('BaseLoc%d' % e, 'Vector'), ('PoseFuente%d' % e, 'int')]
        v += [('Prev%s%d' % (h, e), 'bool') for h in 'RL']
        for k in range(NCAND[e]): v += [('Pose%d_%dR' % (e, k), 'Transform'), ('Pose%d_%dL' % (e, k), 'Transform'), ('Origen%d_%d' % (e, k), 'String')]
    for k in range(4): o += [('Obj%d' % k, '/Script/Engine.Actor'), ('Arm%d' % k, ARMC)]
    return v, o

# ------------------------------------------------------------ crear
def crear():
    out = {}
    ncand = NCAND
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_ObjetosLab_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_ObjetosLab_SC', 'asset_type': {'refPath': '/Script/Engine.Actor'}})[0]
    B = {'refPath': LBP}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    v, o = variables(ncand)
    for n, t in v:
        if ('"' + n + '"') not in sv:
            if t == 'Transform': T(BT + 'add_struct_variable', {'blueprint': B, 'name': n, 'struct_type': '/Script/CoreUObject.Transform'})
            elif t == 'Vector': T(BT + 'add_struct_variable', {'blueprint': B, 'name': n, 'struct_type': '/Script/CoreUObject.Vector'})
            elif t == 'String': T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': 'string'})
            else: T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': t})
    for n, c in o:
        if ('"' + n + '"') not in sv: T(BT + 'add_object_variable', {'blueprint': B, 'name': n, 'object_class': c})
    T(BT + 'compile_blueprint', {'blueprint': B})
    for i in range(3):
        for n in ['PoseFuente%d' % i, 'Base%d' % i, 'BaseLoc%d' % i] + ['Pose%d_%dR' % (i, k) for k in range(ncand[i])] + ['Pose%d_%dL' % (i, k) for k in range(ncand[i])] + ['Origen%d_%d' % (i, k) for k in range(ncand[i])]:
            T(BT + 'set_variable_instance_editable', {'blueprint': B, 'variable_name': n, 'instance_editable': True})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    F = funciones(ncand)
    for n, _, ps in F:
        if (':' + n + '"') not in sg:
            T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': n})
            for p, t in ps: T(BT + 'add_function_param', {'graph': {'refPath': LBP + ':' + n}, 'param_name': p, 'param_type': t, 'input_param': True})
    T(BT + 'compile_blueprint', {'blueprint': B})
    # orden: primero las hojas (Pose, Lado, Mudo), despues Paso/Toque/Gatillo/LabPawn, al final LabInit/LabTick
    orden = sorted(F, key=lambda x: 0 if x[0][:4] == 'Pose' else 2 if x[0] in ('LabInit', 'LabTick') else 1)
    for n, code, _ in orden:
        if time.time() - T0[0] > 45: out['corte'] = n; out['log'] = LOG[:4]; return out
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': LBP + ':' + n}})
        if str(d).count('(') > 3: out[n] = 'ya'; continue
        ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': LBP + ':' + n}, 'code': code}); out[n] = ok
        if not ok: out['code'] = code[:700]; out['log'] = LOG[:4]; return out
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': LBP + ':EventGraph'}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf if isinstance(inf, list) else []
    w = {}
    for ev, fn in (('AddEvent|EventBeginPlay', 'LabInit'), ('AddEvent|EventTick', 'LabTick')):
        if any(x['type_id'] in ('|' + fn, 'CallFunction|' + fn) for x in inf): w[fn] = 'ya'; continue
        e = [x for x in inf if x['type_id'] == ev]
        if e: ei = e[0]
        else:
            ok, en = T(BT + 'add_event', {'blueprint': B, 'event_name': ev.split('|')[-1].replace('Event', '', 1)})
            ok, ei = T(BT + 'get_node_infos', {'nodes': [en]}); ei = ei[0] if isinstance(ei, list) and ei else None
            if not ei: w[fn] = 'sin ' + ev; continue
        eo = [q for q in ei['output_pins'] if q['type_id'] == 'Exec'][0]
        ok, cn = T(BT + 'create_node', {'graph': {'refPath': LBP + ':EventGraph'}, 'type_id': 'CallFunction|' + fn, 'pos': {'x': ei['position']['x'] + 300, 'y': ei['position']['y']}})
        ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
        r = [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
        if fn == 'LabTick':
            so = [q for q in ei['output_pins'] if q['name'] == 'DeltaSeconds']; ti = [q for q in ci['input_pins'] if q['name'] == 'Dt']
            r.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin Dt')
        w[fn] = r
    out['wire'] = w
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    ok_w = all(x == 'ya' or (isinstance(x, list) and all(y is True for y in x)) for x in w.values())
    if out['compile_0'] and ok_w: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_ObjetosLab_SC']})[0]
    else: out['no_guardado'] = 'compilado o conexiones'
    out['log'] = LOG[:6]
    return out
# ------------------------------------------------------------ nivel y colocar
def nivel():
    out = {}
    ok, ex = T(AS + 'exists', {'path': LAB_LV})
    if not ex: out['dup'] = T(AS + 'duplicate', {'path': NEUTRO, 'new_path': LAB_LV})[0]
    if not neutro(): return dict(out, err='abrir Test_QuestCtrl antes')
    T(SC + 'load_level', {'level_path': LAB_LV})
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); acts = [rp(x) for x in (a if isinstance(a, list) else [])]
    out['antes'] = len(acts)
    for k, (nm, y) in enumerate((('lab_mando', -30.0), ('lab_sensor', 0.0), ('lab_paleta', 30.0))):
        if any(nm in x for x in acts): continue
        xf = {'location': {'x': 45.0, 'y': y, 'z': 90.0}, 'rotation': {'pitch': 0, 'yaw': 180, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
        ok, tp = T(SC + 'add_to_scene_from_class', {'actor_type': {'refPath': '/Script/Engine.TargetPoint'}, 'name': nm, 'xform': xf})
        r = rp(tp[0] if isinstance(tp, list) else tp); T(AC + 'set_label', {'actor': {'refPath': r}, 'label': nm}); T(AC + 'add_tag', {'actor': {'refPath': r}, 'tag': nm})
    if not any('BP_ManosV7_SC' in x for x in acts):
        T(SC + 'add_to_scene_from_asset', {'asset_path': HF + '/BP_ManosV7_SC', 'name': 'BP_ManosV7_SC_C_0', 'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); out['despues'] = len(a if isinstance(a, list) else [])
    out['saved'] = T(AS + 'save_assets', {'asset_paths': [LAB_LV]})[0]
    out['nota'] = 'TP a 45 cm al frente y 90 cm de altura (sentado: ojos ~120): se ajustan mirando'
    return out
def colocar():
    # el laboratorio en Test_V7Objetos: Base<e> = transform de su TargetPoint; poses (y su ORIGEN) de out/tk38_poses_final.json por CAND;
    # PoseFuente<e> = 0 (la por defecto: el mando del SeqRig, el sensor del UserTool; nota 1 de REV). Las clases de ANI van fijas en el BP.
    out = {}
    ok, cur = T(SC + 'get_current_level', {})
    if str(cur) != LAB_LV: return {'err': 'abrir ' + LAB_LV}
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk38_poses_final.json'})
    try: poses = json.loads(s)
    except BaseException: return {'err': 'sin out/tk38_poses_final.json'}
    if not isinstance(poses, dict): return {'err': 'tk38_poses_final.json no es un diccionario'}
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); acts = [rp(x) for x in (a if isinstance(a, list) else [])]
    out['antes'] = len(acts)
    labs = [x for x in acts if 'BP_ObjetosLab_SC' in x]
    if labs: L = labs[0]
    else:
        ok, n = T(SC + 'add_to_scene_from_asset', {'asset_path': HF + '/BP_ObjetosLab_SC', 'name': 'BP_ObjetosLab_SC_C_0', 'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
        if not ok: return {'err': 'no se coloco el laboratorio', 'log': LOG[:3]}
        L = rp(n[0] if isinstance(n, list) else n)
    # un Transform de variable de BP se escribe con las claves que devuelve la lectura (location/rotation/scale); con Translation/Scale3D solo pega la rotacion (visto 16:20)
    def tf(x): return {'location': x['location'], 'rotation': x['rotation'], 'scale': x['scale'] if 'scale' in x and x['scale'] else {'x': 1, 'y': 1, 'z': 1}}
    vals = {}; falt = []
    for e, ob in enumerate(OBJ):
        # los TargetPoint se llaman TargetPoint_N; 'lab_<obj>' es su etiqueta, que find_actors(name=) si encuentra
        ok, r = T(SC + 'find_actors', {'name': 'lab_' + ob.lower(), 'tag': '', 'collision_channels': []})
        tp = [rp(x) for x in (r if isinstance(r, list) else []) if 'ObjetosLab' not in rp(x)]
        if tp:
            ok, xf = T(AC + 'get_actor_transform', {'actor': {'refPath': tp[0]}}); vals['Base%d' % e] = tf(xf); vals['BaseLoc%d' % e] = xf['location']
        else: falt.append('TP lab_' + ob.lower())
        vals['PoseFuente%d' % e] = 0
        for k, clave in enumerate(CAND[e]):
            p = poses.get(clave)
            if not p or not isinstance(p.get('R'), dict) or not isinstance(p.get('L'), dict): falt.append(clave); continue
            vals['Origen%d_%d' % (e, k)] = p['origen']
            vals['Pose%d_%dR' % (e, k)] = tf(p['R']); vals['Pose%d_%dL' % (e, k)] = tf(p['L'])
    for k, v in vals.items():
        ok, _ = T(OT + 'set_properties', {'instance': {'refPath': L}, 'values': json.dumps({k: v})})
        if not ok: out.setdefault('fallas', []).append(k)
    out['faltan'] = falt; out['escritas'] = len(vals)
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); out['despues'] = len(a if isinstance(a, list) else [])
    if out['despues'] <= out['antes'] + 1 and not out.get('fallas') and not falt: out['saved'] = T(AS + 'save_assets', {'asset_paths': [LAB_LV]})[0]
    else: out['no_guardado'] = 'faltan valores o fallas'
    return out
def plano(d):
    # regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples; lo demas va como texto JSON
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def run():
  return plano(_run())
def _run():
  T0[0] = time.time()
  try:
    if FASE in ('sondear', 'crear') and not neutro(): return {'err': 'no neutro o PIE'}
    r = {'fuentes': fuentes, 'sondear': sondear, 'crear': crear, 'nivel': nivel, 'colocar': colocar}.get(FASE, lambda: {'err': 'FASE'})()
    r['fase'] = FASE; r['seg'] = round(time.time() - T0[0], 1)
    if 'log' not in r: r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
