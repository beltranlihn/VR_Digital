# obrav6_dsl.py (2026-11-21, pista paralela de la noche V6) - los grafos de BP_ObraV6_SC (el director de la V6, T14) y de
# BP_StageStub_V6_SC (el guion de prueba). Patron de Demo2/flow_dsl.py e InnerCanvas/ic_flow2_dsl.py: un dict CODES con un
# (fn ...) por funcion; las variables se leen con la categoria de spec_obrav6.py (G/S/AR).
#   python spec_obrav6.py && python obrav6_dsl.py
#   -> dsl/<BP>/<Funcion>.dsl (un archivo por grafo, para leer y para escribir a mano si hace falta)
#   -> obrav6_dsl.json {bps: [{bp, order, codes, evg}]}  (lo lee build_obrav6.py en modo "grafos")
# Reglas que se respetan aca (ver LEEME_FUENTES.md):
#  - ningun tiempo narrativo como numero: todo sale de las copias locales de la Partitura (categoria C-Partitura, que
#    V6LoadPartitura llena desde DA_Partitura_V6); los unicos literales son tecnicos (frames, pisos del material, 0,05 s de Dt);
#  - a una funcion PROPIA no se le pasa un literal (se pierde, dsl.md §4): GoFase, StageCall y CellLoad leen variables
#    (FaseNext, Verb, NextIdx) y los argumentos que si van llegan cableados;
#  - IsValid / switch / cast con ramas solo AL FINAL de su funcion (gotcha 645);
#  - el director solo conoce a los guiones de etapa (GetActorOfClass + switch por K) y al BP_HallDirector_SC (el plan lo
#    pide: la fase 1 sale con su bHallDone); nunca a las mecanicas.
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spec_obrav6 as SP

V6 = SP.V6
CAT = {}
for b in SP.BPS:
    for n, t, c, ed, arr in b['vars']:
        CAT[(b['name'], n[1:] if (n.startswith('b') and n[1:2].isupper()) else n)] = c
BPN = 'BP_ObraV6_SC'


def G(n, bp=None):
    k = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
    c = CAT.get((bp or BPN, k))
    if c is None:
        raise SystemExit('variable desconocida: %s (%s)' % (n, bp or BPN))
    return '(Variables|%s|Get%s)' % (c, k)


def S(n, val, bp=None):
    k = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
    c = CAT.get((bp or BPN, k))
    if c is None:
        raise SystemExit('variable desconocida: %s (%s)' % (n, bp or BPN))
    return '(Variables|%s|Set%s %s)' % (c, k, val)


AR = lambda n, i: '(Utilities|Array|Get(acopy) %s %s)' % (G(n), i)
GO = lambda n: '%s\n    (CallFunction|V6GoFase)' % S('FaseNext', n)
P = lambda s: '(Development|PrintString "%s" :bPrintToScreen false)' % s
CAM = '(Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))'
CAMROT = '(Camera|GetCameraRotation (Game|GetPlayerCameraManager 0))'
EASE = lambda k: '(Math|Float|FInterpEaseinOut 0.0 1.0 %s 2.0)' % k
MAP = lambda v, a, b: '(Math|Float|MapRangeClamped %s %s %s 0.0 1.0)' % (v, a, b)
APP = lambda a, b: '(Utilities|String|Append %s %s)' % (a, b)
ITS = lambda x: '(Utilities|String|ToString(Integer) %s)' % x
FTS = lambda x: '(Utilities|String|ToString(Float) %s)' % x
LEN = lambda x: '(Utilities|Array|Length %s)' % x
VEIL = '(Variables|Default|GetVeil)'
TITLE = '(Variables|Default|GetTitle)'
FWD = '(Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0)'
ZERO = '(Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0)'
C_ALMA, C_HUD, C_HALL, C_SOUL, C_STUB = SP.C_ALMA, SP.C_HUD, SP.C_HALL, SP.C_SOUL, SP.C_STUB
C_HALLSTAGE = V6 + 'Blueprints/BP_StageHall_V6_SC.BP_StageHall_V6_SC_C'
STAGE_BP = ['BP_StageEntering_V6_SC', 'BP_StageRecognizing_V6_SC', 'BP_StageLoving_V6_SC', 'BP_StageAttracting_V6_SC',
            'BP_StageSurrounding_V6_SC']
CLS = lambda bp: '%sBlueprints/%s.%s_C' % (V6, bp, bp)
DN = lambda bp: bp.replace('_', '')            # BP_StageEntering_V6_SC -> BPStageEnteringV6SC (prefijo Class| del DSL)
C_AMB = '/Game/SoulCharger/Demo/Blueprints/BP_DemoAmb_SC.BP_DemoAmb_SC_C'
HUDART = ('(Utilities|Casting|CastToBP_HUDArt_SC (Class|ChildActorComponent|GetChildActor (Class|BPSoulHUD3DSC|GetArt %s)))'
          % G('Hud'))
CODES = {}

# ================================================================================================= arranque
CODES['V6Boot'] = '''(fn V6Boot ()
  ;; arranque (fase 0): velo NEGRO pleno, linea de comandos, Partitura, referencias, HUD oculto, manos, precalentado y la
  ;; primera celda (V6_Hall; en debug 5 V6_Surrounding; en debug 0-4 ninguna: la carga la fase 3 de esa etapa).
  ;; Sin DestroyTestOnly (pedido): las copias V6 ya estan limpias y V6_Loving necesita su Loving_Ganzfeld (tag TestOnly).
  (Input|EnableInput self (Game|GetPlayerController 0))
  (Transformation|SetAbsolute %(veil)s true true true)
  (Transformation|SetAbsolute %(title)s true true true)
  (Rendering|Material|SetScalarParameterValueonMaterials %(veil)s "Amount" 1.0)
  (Rendering|Material|SetScalarParameterValueonMaterials %(veil)s "Floor" 0.0)
  (Rendering|Material|SetColorParameterValueonMaterials %(veil)s "CTop" %(top5)s)
  (Rendering|Material|SetColorParameterValueonMaterials %(veil)s "CHor" %(hor5)s)
  (CallFunction|V6CmdLine)
  (CallFunction|V6LoadPartitura)
  (CallFunction|V6FindRefs)
  (CallFunction|V6HudHide)
  (CallFunction|V6HandsApply)
  (CallFunction|V6PrewarmStart)
  %(t0)s
  %(k0)s
  %(n0)s
  %(next)s
  (if (>= %(nidx)s 0)
    (CallFunction|V6CellLoad))
  %(p)s
  %(go)s)
''' % dict(veil=VEIL, title=TITLE, top5=AR('VeilTop', 5), hor5=AR('VeilHor', 5), t0=S('T', '0.0'), k0=S('K', '-1'), n0=S('LoadN', '0'),
           next=S('NextIdx', '(select (or (< %s 0) (== %s 6)) 0 (select (== %s 5) 5 -1))' % (G('DebugStage'), G('DebugStage'), G('DebugStage'))),
           nidx=G('NextIdx'), p='(Development|PrintString %s :bPrintToScreen false)' % APP('"V6: arranque, DebugStage = "', ITS(G('DebugStage'))),
           go=GO('0'))

CODES['V6CmdLine'] = '''(fn V6CmdLine ()
  ;; -V6Start=N (DebugStage) · -V6Speed=N · -V6Auto (los guiones simulan al usuario) · -V6Smoke (prueba de humo: implica
  ;; -V6Auto y al ver V6 END sale del juego). Copia de ObraCmdLine (Obra) con los nombres de la V6.
  (bind _cmd (Utilities|GetCommandLine))
  (bind (_sv _sf) (Utilities|ParseParamValue _cmd "V6Speed="))
  (bind (_dv _df) (Utilities|ParseParamValue _cmd "V6Start="))
  (if _sf
    %(sp)s)
  (if _df
    %(ds)s)
  (if (Utilities|ParseParam _cmd "V6Auto")
    %(au)s)
  (if (Utilities|ParseParam _cmd "V6Smoke")
    %(sm)s
    %(au)s)
  (Development|PrintString %(cfg)s :bPrintToScreen false)
  (if (or (!= %(spd)s 1.0) (or (>= %(dbg)s 0) (or %(aut)s %(stub)s)))
    %(warn)s))
''' % dict(sp=S('Speed', '(Utilities|String|StringToFloat _sv)'), ds=S('DebugStage', '(Utilities|String|StringToInteger _dv)'),
           au=S('bAuto', 'true'), sm=S('bSmoke', 'true'),
           cfg=APP(APP(APP(APP(APP(APP(APP('"V6 CONFIG: Speed="', FTS(G('Speed'))), '" DebugStage="'), ITS(G('DebugStage'))), '" Auto="'),
                           '(Utilities|String|ToString(Boolean) %s)' % G('bAuto')), '" Stub="'), '(Utilities|String|ToString(Boolean) %s)' % G('bUseStub')),
           spd=G('Speed'), dbg=G('DebugStage'), aut=G('bAuto'), stub=G('bUseStub'),
           warn=P('V6 CONFIG: ATENCION - hay perillas de prueba encendidas: esto NO es un build de publico'))

_lp = '\n'.join('      %s' % S(SP.DN(r), '(Class|BPPartituraV6SC|Get%s _p)' % SP.DN(r)) for r in SP.PART_ROWS)
CODES['V6LoadPartitura'] = '''(fn V6LoadPartitura ()
  ;; copia las filas que usa el director desde DA_Partitura_V6 (clase BP_PartituraV6_SC). El DSL quita los guiones bajos:
  ;; la fila Carga_Dur se lee Class|BPPartituraV6SC|GetCargaDur (convencion de gen_obra_part.py de la Obra). Sin DA quedan los
  ;; valores del CDO, que son los de creacion de la Partitura (spec_obrav6.py los copia de partitura_v6_def.py).
  (bind _p %(part)s)
  (Utilities|IsValid _p
    (:"Is Valid"
%(lines)s
      %(ok)s)
    (:"Is Not Valid"
      %(bad)s)))
''' % dict(part=G('Partitura'), lines=_lp, ok=P('V6: partitura cargada (DA_Partitura_V6)'),
           bad=P('V6: ATENCION - sin DA_Partitura_V6: quedan los valores por defecto del Blueprint'))

CODES['V6FindRefs'] = '''(fn V6FindRefs ()
  ;; lo que vive en el persistente L_SoulCharger_V6. El director de etapa de prueba (stub) se spawnea si bUseStub.
  %(alma)s
  %(soul)s
  %(hud)s
  (if %(us)s
    %(stub)s
    %(p)s))
''' % dict(alma=S('Alma', '(Actor|GetActorOfClass "%s")' % C_ALMA), soul=S('Soul', '(Actor|GetActorOfClass "%s")' % C_SOUL),
           hud=S('Hud', '(Actor|GetActorOfClass "%s")' % C_HUD), us=G('bUseStub'),
           stub=S('Stub', '(Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform :Location %s) "AlwaysSpawn")' % (C_STUB, ZERO)),
           p=P('V6: guion de prueba BP_StageStub_V6_SC para todas las etapas'))

CODES['V6HudHide'] = '''(fn V6HudHide ()
  ;; el HUD del alma nace oculto (como StartObra de la Obra: HUDHideNow). Nace en el Hall (V6HudBirth, bHudBorn).
  ;; VERIFICAR: la Obra ademas hacia SetbBioFound false + SetBirthT 0 + PushBirth en BP_SoulHUD_SC; ver si la V6 lo necesita.
  (Utilities|IsValid %(hud)s
    (:"Is Valid"
      (Class|BPHUDArtSC|HUDHideNow %(art)s))))
''' % dict(hud=G('Hud'), art=HUDART)

CODES['V6HandsApply'] = '''(fn V6HandsApply ()
  ;; las manos de Inner Canvas en el pawn (FHands de ic_flow2_dsl.py): malla SKM_ICMano8_R/L, MI_Hand_SC, escala HandScale.
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandRight")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c %(mr)s)
          (Rendering|Material|SetMaterial _c 0 %(mat)s)
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector %(sc)s %(sc)s %(sc)s)))
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandLeft")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c %(ml)s)
          (Rendering|Material|SetMaterial _c 0 %(mat)s)
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector %(sc)s %(sc)s %(sc)s)))))
    (:"Is Not Valid"
      %(p)s)))
''' % dict(mr=G('HandMeshR'), ml=G('HandMeshL'), mat=G('HandMat'), sc=G('HandScale'), p=P('V6: ATENCION - sin pawn al arrancar: manos sin cambiar'))

CODES['V6HandsTick'] = '''(fn V6HandsTick (Dt)
  ;; el indice de cada mano sigue al gatillo (IA_Shoot_*): PoseAlphaIndexCurl con FInterpTo HandCurlRate (ic_flow2_dsl.py).
  ;; VERIFICAR: EnhancedActionValues necesita input habilitado en este actor (V6Boot hace EnableInput) y el IMC de IA_Shoot.
  (bind _shr (select (Input|EnhancedActionValues|IA_Shoot_Right) 1.0 0.0))
  (bind _shl (select (Input|EnhancedActionValues|IA_Shoot_Left) 1.0 0.0))
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (for _hc (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|Contains (Utilities|GetObjectName _hc) "Hand")
          (Class|ABPMannequinsXR|SetPoseAlphaIndexCurl :self (Utilities|Casting|CastToABP_MannequinsXR (Components|SkeletalMesh|GetAnimInstance _hc)) :PoseAlphaIndexCurl (Math|Interpolation|FInterpTo (Class|ABPMannequinsXR|GetPoseAlphaIndexCurl (Utilities|Casting|CastToABP_MannequinsXR (Components|SkeletalMesh|GetAnimInstance _hc))) (select (Utilities|String|Contains (Utilities|GetObjectName _hc) "HandRight") _shr _shl) Dt %(rate)s)))))))
''' % dict(rate=G('HandCurlRate'))

CODES['V6PrewarmStart'] = '''(fn V6PrewarmStart ()
  ;; B10: bajo el velo negro del arranque, un plano chico (escala 0,01) a PrewarmDist de la camara con cada material
  ;; translucido de la V6, visible PrewarmFrames cuadros, para que el Quest compile sus shaders antes de que se vean.
  ;; Despues se ocultan (no se destruyen: DestroyComponent no aparece en ninguna fuente que compilo; oculto no cuesta).
  (bind _yaw (.yaw %(camrot)s))
  (bind _p (+ %(cam)s (* %(fwd)s %(dist)s)))
  (Utilities|Array|Clear %(pc)s)
  (for _m %(mats)s
    (bind c (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location %(zero)s)))
    (Transformation|SetMobility c "Movable")
    (Transformation|SetAbsolute c true true true)
    (Components|StaticMesh|SetStaticMesh c %(mesh)s)
    (Rendering|Material|SetMaterial c 0 _m)
    (Collision|SetCollisionEnabled c "NoCollision")
    (Rendering|SetCastShadow c false)
    (Transformation|SetWorldLocation c _p)
    (Transformation|SetWorldScale3D c (Math|Vector|MakeVector 0.01 0.01 0.01))
    (Utilities|Array|Add %(pc)s c))
  %(f0)s
  %(w0)s
  (Development|PrintString %(msg)s :bPrintToScreen false))
''' % dict(camrot=CAMROT, cam=CAM, fwd=FWD, dist=G('PrewarmDist'), pc=G('PrewarmC'), mats=G('PrewarmMats'), zero=ZERO,
           mesh=G('PrewarmMesh'), f0=S('PrewarmF', '0'), w0=S('bPrewarmed', 'false'),
           msg=APP('"V6: precalentando materiales translucidos: "', ITS(LEN(G('PrewarmMats')))))

CODES['V6PrewarmTick'] = '''(fn V6PrewarmTick ()
  (if (not %(pw)s)
    %(fp)s
    (bind _yaw (.yaw %(camrot)s))
    (for _c %(pc)s
      (Transformation|SetWorldLocation _c (+ %(cam)s (* %(fwd)s %(dist)s))))
    (if (> %(f)s %(frames)s)
      (for _c2 %(pc)s
        (Rendering|SetVisibility _c2 false false))
      %(pw1)s
      %(p)s)))
''' % dict(pw=G('bPrewarmed'), fp=S('PrewarmF', '(+ %s 1)' % G('PrewarmF')), camrot=CAMROT, pc=G('PrewarmC'), cam=CAM, fwd=FWD,
           dist=G('PrewarmDist'), f=G('PrewarmF'), frames=G('PrewarmFrames'), pw1=S('bPrewarmed', 'true'),
           p=P('V6: materiales precalentados'))

# ================================================================================================= reloj y fases
_sw = '\n'.join('    (:%d\n      (CallFunction|V6F%02d))' % (n, n) for n in range(19))
CODES['V6Run'] = '''(fn V6Run (Dt)
  ;; B13: un solo reloj, Dt = min(DeltaSeconds, 0,05) x Speed. T = reloj total, PT = reloj de la fase.
  ;; Las manos usan el Dt real (no se aceleran con Speed).
  %(dts)s
  %(t)s
  %(pt)s
  (CallFunction|V6PrewarmTick)
  (CallFunction|V6CellTick)
  (CallFunction|V6VeilTick)
  (CallFunction|V6TitleTick)
  (CallFunction|V6AlmaTalkCalc)
  (CallFunction|V6AlmaTick :Dt %(dtv)s)
  (CallFunction|V6HandsTick :Dt (Math|Float|Min(Float) Dt 0.05))
  (switch Utilities|FlowControl|Switch|SwitchonInt %(fase)s
%(sw)s))
''' % dict(dts=S('DtS', '(* (Math|Float|Min(Float) Dt 0.05) %s)' % G('Speed')), t=S('T', '(+ %s %s)' % (G('T'), G('DtS'))),
           pt=S('PT', '(+ %s %s)' % (G('PT'), G('DtS'))), dtv=G('DtS'), fase=G('Fase'), sw=_sw)

CODES['V6GoFase'] = '''(fn V6GoFase ()
  ;; = GoFase(n) del plan, sin parametro (un literal a una funcion propia se pierde): quien llama pone FaseNext antes.
  %s
  %s
  %s
  %s
  %s
  %s
  %s
  %s
  %s
  (CallFunction|V6Mark))
''' % (S('Fase', G('FaseNext')), S('PT', '0.0'), S('bFA', 'false'), S('bFB', 'false'), S('bFC', 'false'), S('bFD', 'false'),
       S('bSaid', 'false'), S('bDone', 'false'), S('bReady', 'false'))

CODES['V6Mark'] = '''(fn V6Mark ()
  ;; la marca que leen tools/unreal/smoke_obra_v6.py y tools/obra_v6/medir_v6.sh: "V6 FASE <n> K=<K>" (no cambiar el formato)
  (Development|PrintString %s :bPrintToScreen false))
''' % APP(APP(APP('"V6 FASE "', ITS(G('Fase'))), '" K="'), ITS(G('K')))

# ================================================================================================= celdas
CODES['V6CellLoad'] = '''(fn V6CellLoad ()
  ;; carga la celda NextIdx (0 Hall, 1-5 las etapas) con LoadLevelInstance (gotcha de Level Streaming: no hace falta
  ;; registrarla). Nombre unico por carga (V6Cell<n>): el Hall se carga dos veces. Aplica el RenderPct de la celda.
  ;; VERIFICAR NODO: LevelStreaming|LoadLevelInstance(byName) aparece en el grafo de BP_StageTour (dump en
  ;; Saved/ClaudeScripts/obra/spawn/bp_stagetour_sc.dsl.txt) con 4 posicionales (LevelName, Location, Rotation, nombre).
  ;; Se escribe igual; si el write pide otras claves, mirar get_node_type_pins. La salida es el LevelStreamingDynamic.
  %(ln)s
  %(ci)s
  %(lo)s
  %(cv)s
  %(ls)s
  %(pi)s
  (CallFunction|V6RenderPct)
  (Development|PrintString %(msg)s :bPrintToScreen false))
''' % dict(ln=S('LoadN', '(+ %s 1)' % G('LoadN')), ci=S('CurIdx', G('NextIdx')), lo=S('bLoaded', 'true'), cv=S('bCellVis', 'false'),
           ls=('(bind (_lok _lls) (LevelStreaming|LoadLevelInstance(byName) %s %s (Math|Rotator|MakeRotator 0.0 0.0 0.0) %s)) '
               % (AR('CellPath', G('CurIdx')), ZERO, APP('"V6Cell"', ITS(G('LoadN'))))) + S('CurLS', '_lls'),
           pi=S('PctIdx', '(select (>= %s 10) 6 %s)' % (G('Fase'), G('CurIdx'))),
           msg=APP('"V6: pide la celda "', AR('CellName', G('CurIdx'))))

UNLOAD = ('(LevelStreaming|SetIsRequestingUnloadandRemoval :self %s :bInIsRequestingUnloadAndRemoval true)')
CODES['V6CellUnload'] = '''(fn V6CellUnload ()
  ;; descarga la celda actual. La fase 3 espera a que su tag de prueba (CellProbe) desaparezca antes de cargar la otra
  ;; (R09: una celda a la vez). VERIFICAR NODO: el plan dice UnloadLevelInstance y la gotcha de Level Streaming nombra
  ;; "Default|UnloadLevelInstance", pero ninguna fuente que compilo lo usa. Se escribe el metodo de ULevelStreaming
  ;; SetIsRequestingUnloadAndRemoval(true) (descarga y quita el streaming level); si el DSL no lo encuentra, buscar con
  ;; find_node_types "UnloadLevelInstance" y "SetIsRequestingUnloadAndRemoval" y usar el que exista.
  %(ut)s
  %(lo)s
  %(cv)s
  (Utilities|IsValid %(ls)s
    (:"Is Valid"
      %(un)s
      (Development|PrintString %(msg)s :bPrintToScreen false))))
''' % dict(ut=S('UnloadTag', AR('CellProbe', G('CurIdx'))), lo=S('bLoaded', 'false'), cv=S('bCellVis', 'false'), ls=G('CurLS'),
           un=UNLOAD % G('CurLS'), msg=APP('"V6: descarga la celda "', AR('CellName', G('CurIdx'))))

CODES['V6UnloadKeep'] = '''(fn V6UnloadKeep ()
  ;; el final: V6_Surrounding (el dibujo) convive con V6_Hall hasta los creditos; aca se descarga (fase 17).
  (Utilities|IsValid %(ls)s
    (:"Is Valid"
      %(un)s
      %(p)s)))
''' % dict(ls=G('KeepLS'), un=UNLOAD % G('KeepLS'), p=P('V6: descarga V6_Surrounding (fin del dibujo)'))

CODES['V6CellTick'] = '''(fn V6CellTick ()
  ;; "celda visible" = ya hay en el mundo un actor con su tag de prueba (CellProbe: hall_tiles / v6_start). Los actores de un
  ;; nivel en streaming solo existen para GetAllActorsWithTag cuando el nivel ya se agrego al mundo. Marca "V6 CELL <nombre>".
  (bind _n %(n)s)
  (if (and %(lo)s (and (not %(cv)s) (> _n 0)))
    %(cv1)s
    (Development|PrintString %(msg)s :bPrintToScreen false)
    (CallFunction|V6CellReady)))
''' % dict(n=LEN('(Actor|GetAllActorswithTag %s)' % AR('CellProbe', G('CurIdx'))), lo=G('bLoaded'), cv=G('bCellVis'),
           cv1=S('bCellVis', 'true'), msg=APP('"V6 CELL "', AR('CellName', G('CurIdx'))))

CODES['V6CellReady'] = '''(fn V6CellReady ()
  ;; la celda quedo en el mundo: Hall -> referencia a su director y StagePrepare del guion del Hall; etapa (fase 3) ->
  ;; PawnTo(v6_start) + StagePrepare(bRight, bAuto); arranque de debug 5 -> solo PawnTo.
  (if (== %(ci)s 0)
    %(hall)s
    (CallFunction|V6HallPrep)
    (elif (== %(fase)s 3)
      (CallFunction|V6PawnTo)
      %(v0)s
      (CallFunction|V6StageCall)
      (elif (== %(fase)s 0)
        (CallFunction|V6PawnTo)))))
''' % dict(ci=G('CurIdx'), hall=S('Hall', '(Actor|GetActorOfClass "%s")' % C_HALL), fase=G('Fase'), v0=S('Verb', '0'))

CODES['V6CellFadeAudio'] = '''(fn V6CellFadeAudio ()
  ;; al cerrar el velo: funde la musica de la celda (BP_DemoAmb_SC con tag v6_amb, FadeAll como el EndTick de la demo)
  (for _a (Actor|GetAllActorsOfClasswithTag "%(amb)s" %(tag)s)
    (Class|BPDemoAmbSC|FadeAll _a))
  %(p)s)
''' % dict(amb=C_AMB, tag=G('AmbTag'), p=P('V6: se funde la musica de la celda'))

CODES['V6RenderPct'] = '''(fn V6RenderPct ()
  ;; resolucion del visor por tramo (RenderPctStep de la demo), siempre con el velo pleno. Indice: 0 Hall, 1-5 etapas, 6 final.
  (bind _pct %(pct)s)
  (if (> _pct 0.0)
    (Development|ExecuteConsoleCommand %(cmd)s)
    (Development|PrintString %(msg)s :bPrintToScreen false)))
''' % dict(pct=AR('RenderPct', G('PctIdx')), cmd=APP('"xr.SecondaryScreenPercentage.HMDRenderTarget "', FTS('_pct')),
           msg=APP('"V6: resolucion del visor al "', FTS('_pct')))

# ================================================================================================= velo y titulo
_amount = ('(select (== _ph 0) 1.0 (select (== _ph 1) (- 1.0 %(hall)s) (select (== _ph 2) %(close)s (select (== _ph 3) 1.0 '
           '(select (== _ph 4) (- 1.0 %(open)s) (select (== _ph 10) %(neg)s (select (== _ph 11) 1.0 (select (== _ph 12) (- 1.0 %(open)s) '
           '(select (== _ph 18) %(fun)s 0.0)))))))))') % dict(
    hall=EASE(MAP('_pt', G('HallVeloAbreIni'), G('HallVeloAbreFin'))), close=EASE(MAP('_pt', '0.0', G('TransVeloCierra'))),
    open=EASE(MAP('_pt', '0.0', G('TransVeloAbre'))), neg=EASE(MAP('_pt', '0.0', G('FinalNegroRampa'))),
    fun=EASE(MAP('_pt', '0.0', G('FundidoDur'))))
CODES['V6VeilTick'] = '''(fn V6VeilTick ()
  ;; EL UNICO ESCRITOR DEL VELO. Pegado a la camara. Amount por fase (§3.1 del guion): 0 negro · 1 abre del negro al Hall ·
  ;; 2 cierra al color de la etapa K (Trans_VeloCierra) · 3 pleno · 4 abre (Trans_VeloAbre) · 5-9 abierto · 10-12 y 18 son del
  ;; final (provisorio hasta T26/T27: negro en Final_NegroRampa, pleno en el viaje, abre al regreso, fundido final).
  ;; Color: VeilTop/VeilHor[K] en las transiciones; indice 5 (NEGRO) en el arranque, el Hall y el final.
  (bind _ph %(ph)s)
  (bind _pt %(pt)s)
  (bind _a %(amount)s)
  (bind _ci (select (or (<= _ph 1) (>= _ph 10)) 5 %(k)s))
  (Transformation|SetWorldLocation %(veil)s %(cam)s)
  (Rendering|Material|SetScalarParameterValueonMaterials %(veil)s "Amount" _a)
  (Rendering|Material|SetScalarParameterValueonMaterials %(veil)s "Floor" (select (or (> _a 0.985) (== _ci 5)) 0.0 0.02))
  (Rendering|Material|SetColorParameterValueonMaterials %(veil)s "CTop" (Utilities|Array|Get(acopy) %(top)s _ci))
  (Rendering|Material|SetColorParameterValueonMaterials %(veil)s "CHor" (Utilities|Array|Get(acopy) %(hor)s _ci))
  (Rendering|SetVisibility %(veil)s (> _a 0.001)))
''' % dict(ph=G('Fase'), pt=G('PT'), amount=_amount, k=G('K'), veil=VEIL, cam=CAM, top=G('VeilTop'), hor=G('VeilHor'))

CODES['V6TitleTick'] = '''(fn V6TitleTick ()
  ;; el titulo de la etapa sobre el velo pleno: frente a la camara (yaw de la camara, TitleDist), se revela en la fase 3 a
  ;; Trans_TituloRevelaA durante Trans_TituloDur y se va en los primeros Trans_TituloDur de la apertura (fase 4).
  ;; Orientacion y escala del plano: las de FPlaceTitle de la demo (MakeRotator 90 0 90 combinado con el yaw; 4 x 1 x 1).
  (bind _ph %(ph)s)
  (bind _pt %(pt)s)
  (bind _yaw (.yaw %(camrot)s))
  (Transformation|SetWorldLocationAndRotation %(title)s (+ %(cam)s (* %(fwd)s %(dist)s)) (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator 90.0 0.0 90.0) (Math|Rotator|MakeRotator 0.0 0.0 _yaw)))
  (Rendering|Material|SetScalarParameterValueonMaterials %(title)s "LT" %(t)s)
  (Rendering|Material|SetScalarParameterValueonMaterials %(title)s "Reveal" (select (== _ph 3) %(rev)s 1.0))
  (Rendering|Material|SetScalarParameterValueonMaterials %(title)s "Out" (select (== _ph 4) %(out)s 0.0))
  (Rendering|SetVisibility %(title)s (or (== _ph 3) (and (== _ph 4) (< _pt %(dur)s)))))
''' % dict(ph=G('Fase'), pt=G('PT'), camrot=CAMROT, title=TITLE, cam=CAM, fwd=FWD, dist=G('TitleDist'), t=G('T'),
           rev=EASE(MAP('_pt', G('TransTituloRevelaA'), '(+ %s %s)' % (G('TransTituloRevelaA'), G('TransTituloDur')))),
           out=EASE(MAP('_pt', '0.0', G('TransTituloDur'))), dur=G('TransTituloDur'))

# ================================================================================================= pawn
CODES['V6PawnTo'] = '''(fn V6PawnTo ()
  ;; reubica al usuario (sentado) en el TP con tag v6_start de la celda, bajo el velo, y recentra el visor.
  (bind _tps (Actor|GetAllActorswithTag %(tag)s))
  (if (> %(n)s 0)
    %(sl)s
    %(sy)s
    (Transformation|SetActorLocationAndRotation (Game|GetPlayerPawn 0) %(loc)s (Math|Rotator|MakeRotator 0.0 0.0 %(yaw)s) false true)
    (CallFunction|V6Recenter)
    %(p)s
    (else
      %(bad)s)))
''' % dict(tag=G('StartTag'), n=LEN('_tps'), sl=S('StartLoc', '(Transformation|GetActorLocation (Utilities|Array|Get(acopy) _tps 0))'),
           sy=S('StartYaw', '(.yaw (Transformation|GetActorRotation (Utilities|Array|Get(acopy) _tps 0)))'), loc=G('StartLoc'),
           yaw=G('StartYaw'), p=P('V6: el usuario en v6_start'), bad=P('V6: ATENCION - la celda no tiene un TP con tag v6_start'))

CODES['V6Recenter'] = '''(fn V6Recenter ()
  ;; VERIFICAR NODO: RecenterSeated de BP_VRPawn_SC (lo usa HallStart de la Obra, cosechado: obra_hallstart.dsl, con el cast
  ;; en forma de ramas). Aca el cast va puro, como el CastToBP_HUDArt_SC de Demo2/kit_dsl.py. Si el write se queja, usar el
  ;; cast con ramas (:then ...).
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (Class|BPVRPawnSC|RecenterSeated (Utilities|Casting|CastToBP_VRPawn_SC (Game|GetPlayerPawn 0))))))
'''

# ================================================================================================= Alma y la voz
CODES['V6AlmaTalkCalc'] = '''(fn V6AlmaTalkCalc ()
  ;; bAlmaTalk = el VOComp de Alma esta sonando (patron de los subtitulos: GetVOComp + IsPlaying)
  %(f)s
  (Utilities|IsValid %(alma)s
    (:"Is Valid"
      (bind _vc (Class|BPAlmaSC|GetVOComp :self %(alma)s))
      (Utilities|IsValid _vc
        (:"Is Valid"
          %(t)s)))))
''' % dict(f=S('bAlmaTalk', 'false'), alma=G('Alma'), t=S('bAlmaTalk', '(Audio|Components|Audio|IsPlaying _vc)'))

CODES['V6AlmaTick'] = '''(fn V6AlmaTick (Dt)
  ;; LA UNICA que escribe la escala de Alma (AlmaSclTick de la Obra): sigue a AlmaScl (la escala X del TP de destino) a
  ;; AlmaSclRate. El tinte por etapa (T30) se agrega aca.
  (Utilities|IsValid %(alma)s
    (:"Is Valid"
      (bind _x (.x (Transformation|GetActorScale3D %(alma)s)))
      (bind _n (+ _x (* (- %(tgt)s _x) (Math|Float|Min(Float) 1.0 (* Dt %(rate)s)))))
      (if (or (> (- _x %(tgt)s) 0.002) (< (- _x %(tgt)s) -0.002))
        (Transformation|SetActorScale3D %(alma)s (Math|Vector|MakeVector _n _n _n))))))
''' % dict(alma=G('Alma'), tgt=G('AlmaScl'), rate=G('AlmaSclRate'))

CODES['V6AlmaPlace'] = '''(fn V6AlmaPlace (Src Dst)
  ;; copia el TP de la celda (Src, p. ej. sc<K>_alma_in) al TP del persistente (Dst, ObraAlmaA/B) con la correccion de altura
  ;; de la cabeza (TPOverA de la Obra): Alma busca su punto por tag y solo ve lo cargado; el persistente siempre lo esta.
  (bind _s (Actor|GetAllActorswithTag Src))
  (bind _d (Actor|GetAllActorswithTag Dst))
  (if (and (> %(ns)s 0) (> %(nd)s 0))
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _d 0) (+ (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _s 0)) (Math|Vector|MakeVector 0.0 0.0 (- (.z %(cam)s) (+ (.z %(sl)s) %(eye)s)))) false true)
    %(scl)s
    (else
      %(bad)s)))
''' % dict(ns=LEN('_s'), nd=LEN('_d'), cam=CAM, sl=G('StartLoc'), eye=G('EyeRef'),
           scl=S('AlmaScl', '(.x (Transformation|GetActorScale3D (Utilities|Array|Get(acopy) _s 0)))'),
           bad=P('V6: ATENCION - falta un TP de Alma (el de la celda o ObraAlmaA/B del persistente)'))

CODES['V6AlmaIn'] = '''(fn V6AlmaIn ()
  ;; bienvenida: Alma aparece al centro (sc<K>_alma_in)
  (CallFunction|V6AlmaPlace :Src %(src)s :Dst %(dst)s)
  (Utilities|IsValid %(alma)s
    (:"Is Valid"
      (Class|BPAlmaSC|AppearAt %(alma)s :PointTag %(dst)s)
      %(p)s)))
''' % dict(src=AR('TpIn', G('K')), dst=G('AlmaTagA'), alma=G('Alma'), p=P('V6: Alma entra (bienvenida)'))

CODES['V6AlmaAside'] = '''(fn V6AlmaAside ()
  ;; instrucciones: Alma se corre al costado (sc<K>_alma_side), viajando
  (CallFunction|V6AlmaPlace :Src %(src)s :Dst %(dst)s)
  (Utilities|IsValid %(alma)s
    (:"Is Valid"
      (Class|BPAlmaSC|MoveTo %(alma)s :PointTag %(dst)s))))
''' % dict(src=AR('TpSide', G('K')), dst=G('AlmaTagB'), alma=G('Alma'))

CODES['V6AlmaBack'] = '''(fn V6AlmaBack ()
  ;; cierre: Alma reaparece al costado (aparece, no viaja: estaba disuelta)
  (CallFunction|V6AlmaPlace :Src %(src)s :Dst %(dst)s)
  (Utilities|IsValid %(alma)s
    (:"Is Valid"
      (Class|BPAlmaSC|AppearAt %(alma)s :PointTag %(dst)s)
      %(p)s)))
''' % dict(src=AR('TpSide', G('K')), dst=G('AlmaTagB'), alma=G('Alma'), p=P('V6: Alma vuelve (cierre)'))

CODES['V6AlmaOut'] = '''(fn V6AlmaOut ()
  (Utilities|IsValid %(alma)s
    (:"Is Valid"
      (Class|BPAlmaSC|Disappear %(alma)s)
      %(p)s)))
''' % dict(alma=G('Alma'), p=P('V6: Alma se retira'))

CODES['V6Say'] = '''(fn V6Say (Clip)
  ;; las voces del director (bienvenida, cierre, invitacion). VoEndT = T + duracion del clip (la voz es lo unico que marca su
  ;; duracion). Sin clip: no espera nada y avisa.
  %(e0)s
  %(s1)s
  (Utilities|IsValid Clip
    (:"Is Valid"
      %(e1)s
      (CallFunction|V6SayAlma :Clip Clip))
    (:"Is Not Valid"
      %(p)s)))
''' % dict(e0=S('VoEndT', G('T')), s1=S('bSaid', 'true'), e1=S('VoEndT', '(+ %s (Class|SoundBase|GetDuration Clip))' % G('T')),
           p=P('V6: ATENCION - voz vacia'))

CODES['V6SayAlma'] = '''(fn V6SayAlma (Clip)
  (Utilities|IsValid %(alma)s
    (:"Is Valid"
      (Class|BPAlmaSC|SayClip :self %(alma)s :Clip Clip))
    (:"Is Not Valid"
      (Audio|PlaySound2D Clip))))
''' % dict(alma=G('Alma'))

# ================================================================================================= el contrato de etapa
VERBS = ['StagePrepare', 'StageIntro', 'StageBegin', 'StageRequestEnd', 'StageOutro']


def call_body(target, cls_dn):
    cases = ['      (:0\n        (Class|%s|StagePrepare :self %s :bRight %s :bAuto %s))' % (cls_dn, target, G('bRight'), G('bAuto'))]
    for i, vb in enumerate(VERBS[1:], 1):
        cases.append('      (:%d\n        (Class|%s|%s %s))' % (i, cls_dn, vb, target))
    return '(switch Utilities|FlowControl|Switch|SwitchonInt %s\n%s)' % (G('Verb'), '\n'.join(cases))


CODES['V6StageCall'] = '''(fn V6StageCall ()
  ;; StageCall(Verbo) del plan: Verb 0 Prepare(bRight, bAuto) · 1 Intro · 2 Begin · 3 RequestEnd · 4 Outro. Quien llama pone
  ;; Verb antes. Con bUseStub va al guion de prueba; si no, un switch por K y el guion de esa etapa por clase.
  (Development|PrintString %(msg)s :bPrintToScreen false)
  (if %(us)s
    (CallFunction|V6StubCall)
    (else
      (switch Utilities|FlowControl|Switch|SwitchonInt %(k)s
%(cases)s))))
''' % dict(msg=APP(APP(APP('"V6 STAGE verbo "', ITS(G('Verb'))), '" K="'), ITS(G('K'))), us=G('bUseStub'), k=G('K'),
           cases='\n'.join('        (:%d\n          (CallFunction|V6Call%d))' % (k, k) for k in range(5)))

CODES['V6StageRead'] = '''(fn V6StageRead ()
  ;; StageRead del plan: bReady <- bInstrReady del guion, bDone <- bStageDone del guion. Sin guion: los dos en true (nadie
  ;; queda trabado; V6StageCall ya avisa en el log).
  (if %(us)s
    (CallFunction|V6StubRead)
    (else
      (switch Utilities|FlowControl|Switch|SwitchonInt %(k)s
%(cases)s))))
''' % dict(us=G('bUseStub'), k=G('K'), cases='\n'.join('        (:%d\n          (CallFunction|V6Read%d))' % (k, k) for k in range(5)))

for k, bp in enumerate(STAGE_BP):
    CODES['V6Call%d' % k] = '''(fn V6Call%(k)d ()
  (bind _s (Actor|GetActorOfClass "%(cls)s"))
  (Utilities|IsValid _s
    (:"Is Valid"
      %(body)s)
    (:"Is Not Valid"
      %(p)s)))
''' % dict(k=k, cls=CLS(bp), body=call_body('_s', DN(bp)).replace('\n', '\n      '), p=P('V6: ATENCION - no esta %s en la celda' % bp))
    CODES['V6Read%d' % k] = '''(fn V6Read%(k)d ()
  (bind _s (Actor|GetActorOfClass "%(cls)s"))
  (Utilities|IsValid _s
    (:"Is Valid"
      %(r)s
      %(d)s)
    (:"Is Not Valid"
      %(r1)s
      %(d1)s)))
''' % dict(k=k, cls=CLS(bp), r=S('bReady', '(Class|%s|GetInstrReady _s)' % DN(bp)), d=S('bDone', '(Class|%s|GetStageDone _s)' % DN(bp)),
           r1=S('bReady', 'true'), d1=S('bDone', 'true'))

CODES['V6StubCall'] = '''(fn V6StubCall ()
  (Utilities|IsValid %(st)s
    (:"Is Valid"
      %(body)s)))
''' % dict(st=G('Stub'), body=call_body(G('Stub'), 'BPStageStubV6SC').replace('\n', '\n      '))

CODES['V6StubRead'] = '''(fn V6StubRead ()
  (Utilities|IsValid %(st)s
    (:"Is Valid"
      %(r)s
      %(d)s)
    (:"Is Not Valid"
      %(r1)s
      %(d1)s)))
''' % dict(st=G('Stub'), r=S('bReady', '(Class|BPStageStubV6SC|GetInstrReady %s)' % G('Stub')),
           d=S('bDone', '(Class|BPStageStubV6SC|GetStageDone %s)' % G('Stub')), r1=S('bReady', 'true'), d1=S('bDone', 'true'))

# ================================================================================================= el Hall
CODES['V6HallPrep'] = '''(fn V6HallPrep ()
  ;; el guion del Hall no usa el contrato entero (lo maneja FlowHall con el BP_HallDirector_SC de la celda); solo recibe
  ;; StagePrepare para saber si es una pasada automatica.
  (bind _s (Actor|GetActorOfClass "%(cls)s"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Class|BPStageHallV6SC|StagePrepare :self _s :bRight %(r)s :bAuto %(a)s))
    (:"Is Not Valid"
      %(p)s)))
''' % dict(cls=C_HALLSTAGE, r=G('bRight'), a=G('bAuto'), p=P('V6: ATENCION - no esta BP_StageHall_V6_SC en V6_Hall'))

CODES['V6HallIntro'] = '''(fn V6HallIntro ()
  (Utilities|IsValid %(h)s
    (:"Is Valid"
      (Class|BPHallDirectorSC|HallIntro %(h)s)
      %(p)s)
    (:"Is Not Valid"
      %(bad)s)))
''' % dict(h=G('Hall'), p=P('V6: Hall - HallIntro'), bad=P('V6: ATENCION - sin BP_HallDirector_SC: el Hall no arranca'))

CODES['V6FlowHall'] = '''(fn V6FlowHall ()
  ;; FlowHall del plan: titulo del inicio, nacimiento del HUD (bHudBorn), la mano y el alma elegidas, y bHallDone.
  ;; El alma del usuario (Born, GoHud, Blink) la maneja el guion del Hall, no el director.
  (CallFunction|V6IntroTitle)
  (Utilities|IsValid %(h)s
    (:"Is Valid"
      (if (and (Class|BPHallDirectorSC|GetHudBorn %(h)s) (not %(hd)s))
        %(hd1)s
        (CallFunction|V6HudBirth))
      %(r)s
      %(c)s
      %(d)s)))
''' % dict(h=G('Hall'), hd=G('bHudDone'), hd1=S('bHudDone', 'true'), r=S('bRight', '(Class|BPHallDirectorSC|GetRightHanded %s)' % G('Hall')),
           c=S('Chosen', '(Class|BPHallDirectorSC|GetChosenSoul %s)' % G('Hall')),
           d=S('bDone', '(and %s (Class|BPHallDirectorSC|GetHallDone %s))' % (G('bFA'), G('Hall'))))

CODES['V6HudBirth'] = '''(fn V6HudBirth ()
  (Utilities|IsValid %(hud)s
    (:"Is Valid"
      (Class|BPHUDArtSC|HUDAppear %(art)s)
      %(p)s)))
''' % dict(hud=G('Hud'), art=HUDART, p=P('V6: nace el HUD'))

_rev = ('(select (Utilities|String|Contains _nm "Logo") %(logo)s (select (Utilities|String|Contains _nm "SubP") %(sub)s %(tit)s))' % dict(
    logo=MAP(G('PT'), '(+ %s _lg)' % G('LogosRevelaIni'), '(+ %s _lg)' % G('LogosRevelaFin')),
    sub=MAP(G('PT'), G('BajadaRevelaIni'), G('BajadaRevelaFin')), tit=MAP(G('PT'), G('TituloRevelaIni'), G('TituloRevelaFin'))))
CODES['V6IntroTitle'] = '''(fn V6IntroTitle ()
  ;; SOUL CHARGER + bajada + logos (IntroTitle de la Obra, con las filas Titulo_* de la Partitura V6: sale a los 10 s, C01).
  ;; El actor es el de V6_Hall con tag hall_intro_title (TituloInicio). TitleSt 0 coloca y muestra · 1 anima · 2 oculto.
  ;; LogoStagger: el retraso entre logos (JHU 1x, IDEAS 2x), igual que los 0,3/0,6 de la Obra.
  (bind _ts (Actor|GetAllActorswithTag %(tag)s))
  (if (and (> %(n)s 0) (< %(st)s 2))
    (for _a _ts
      (if (== %(st)s 0)
        (Transformation|SetActorLocation _a (+ (Transformation|GetActorLocation _a) (Math|Vector|MakeVector 0.0 0.0 (- (.z %(cam)s) (+ (.z (Transformation|GetActorLocation (Game|GetPlayerPawn 0))) %(eye)s)))) false true)
        (Rendering|SetActorHiddenInGame _a false))
      (for _c (Actor|GetComponentsByClass _a "/Script/Engine.StaticMeshComponent")
        (bind _nm (Utilities|GetObjectName _c))
        (bind _lg (* %(stag)s (select (Utilities|String|Contains _nm "JHU") 1.0 (select (Utilities|String|Contains _nm "IDEAS") 2.0 0.0))))
        (Rendering|Material|SetScalarParameterValueonMaterials _c "LT" %(pt)s)
        (Rendering|Material|SetScalarParameterValueonMaterials _c "Reveal" %(rev)s)
        (Rendering|Material|SetScalarParameterValueonMaterials _c "Out" %(out)s))
      (if (>= %(pt)s %(fin)s)
        (Rendering|SetActorHiddenInGame _a true)))
    %(st1)s))
''' % dict(tag=G('IntroTag'), n=LEN('_ts'), st=G('TitleSt'), cam=CAM, eye=G('EyeRef'), stag=G('LogoStagger'), pt=G('PT'), rev=_rev,
           out=MAP(G('PT'), G('TituloSaleIni'), G('TituloSaleFin')), fin=G('TituloFin'),
           st1=S('TitleSt', '(select (>= %s %s) 2 1)' % (G('PT'), G('TituloFin'))))

CODES['V6HallFlags'] = '''(fn V6HallFlags ()
  ;; bDone <- bReturnDone (fase 12) o bExitDone (fase 16) del director del Hall. Sin Hall: true (no trabar).
  (Utilities|IsValid %(h)s
    (:"Is Valid"
      %(d)s)
    (:"Is Not Valid"
      %(d1)s)))
''' % dict(h=G('Hall'), d=S('bDone', '(select (== %s 12) (Class|BPHallDirectorSC|GetReturnDone %s) (Class|BPHallDirectorSC|GetExitDone %s))'
                           % (G('Fase'), G('Hall'), G('Hall'))), d1=S('bDone', 'true'))

CODES['V6HallReturn'] = '''(fn V6HallReturn ()
  ;; regreso (stub de T26): LeadActor = el TP V6LeadTP y HallReturn. VERIFICAR: V6LeadTP tiene que llevar el TAG V6LeadTP.
  (bind _l (Actor|GetAllActorswithTag %(lt)s))
  (Utilities|IsValid %(h)s
    (:"Is Valid"
      (if (> %(n)s 0)
        (Class|BPHallDirectorSC|SetLeadActor :self %(h)s :LeadActor (Utilities|Array|Get(acopy) _l 0)))
      (Class|BPHallDirectorSC|HallReturn %(h)s)
      %(p)s)))
''' % dict(lt=G('LeadTag'), h=G('Hall'), n=LEN('_l'), p=P('V6: Hall - HallReturn'))

CODES['V6HallExit'] = '''(fn V6HallExit ()
  ;; salida (stub de T27): bExitDone en false ANTES de HallExit (B19: si no, la fase sale en el primer cuadro)
  (Utilities|IsValid %(h)s
    (:"Is Valid"
      (Class|BPHallDirectorSC|SetExitDone :self %(h)s :bExitDone false)
      (Class|BPHallDirectorSC|HallExit %(h)s)
      %(p)s)))
''' % dict(h=G('Hall'), p=P('V6: Hall - HallExit'))

# ================================================================================================= el alma (BP_SoulV6_SC, T12)
CODES['V6Charge'] = '''(fn V6Charge ()
  ;; Soul.Charge(K, sc<K>_charge, StageColor[K]). VERIFICAR: firma real de BP_SoulV6_SC.Charge (T12; el plan §1.5 dice
  ;; Charge(K, TP, Color)). Sin alma: la fase 8 espera los tiempos de la Partitura (V6SoulBusyCalc).
  (bind _tps (Actor|GetAllActorswithTag %(tp)s))
  (if (> %(n)s 0)
    %(ctp)s)
  (Utilities|IsValid %(soul)s
    (:"Is Valid"
      (Class|BPSoulV6SC|Charge :self %(soul)s :Stage %(k)s :Target %(gtp)s :Color %(col)s)
      (Development|PrintString %(msg)s :bPrintToScreen false))
    (:"Is Not Valid"
      %(bad)s)))
''' % dict(tp=AR('TpCharge', G('K')), n=LEN('_tps'), ctp=S('ChargeTP', '(Utilities|Array|Get(acopy) _tps 0)'), soul=G('Soul'), k=G('K'),
           gtp=G('ChargeTP'), col=AR('StageColor', G('K')), msg=APP('"V6: carga de la etapa "', ITS(G('K'))),
           bad=P('V6: ATENCION - sin BP_SoulV6_SC: la carga se simula con los tiempos de la Partitura'))

CODES['V6SoulBusyCalc'] = '''(fn V6SoulBusyCalc ()
  ;; bSoulBusy <- Soul.bBusy (VERIFICAR el getter: GetBusy). Sin alma: ocupado mientras PT < la suma de los tiempos de carga.
  %(fb)s
  (Utilities|IsValid %(soul)s
    (:"Is Valid"
      %(sb)s)))
''' % dict(fb=S('bSoulBusy', '(< %s (+ (+ (+ %s %s) %s) (+ (+ %s %s) %s)))' % (G('PT'), G('CargaAviso'), G('CargaVuelo'), AR('CargaDur', G('K')),
                                                                         G('CargaAsienta'), G('CargaVuelta'), G('CargaNido'))),
           soul=G('Soul'), sb=S('bSoulBusy', '(Class|BPSoulV6SC|GetBusy %s)' % G('Soul')))

CODES['V6FinalCharge'] = '''(fn V6FinalCharge ()
  ;; stub de T26: Soul.FinalCharge(sc4_charge). VERIFICAR la firma (plan §1.5: FinalCharge(TP)).
  (bind _tps (Actor|GetAllActorswithTag %(tp)s))
  (if (> %(n)s 0)
    %(ctp)s)
  (Utilities|IsValid %(soul)s
    (:"Is Valid"
      (Class|BPSoulV6SC|FinalCharge :self %(soul)s :Target %(gtp)s))))
''' % dict(tp=AR('TpCharge', '4'), n=LEN('_tps'), ctp=S('ChargeTP', '(Utilities|Array|Get(acopy) _tps 0)'), soul=G('Soul'), gtp=G('ChargeTP'))

CODES['V6Depart'] = '''(fn V6Depart ()
  ;; stub de T26: Soul.Depart() (plan §1.5). VERIFICAR la firma.
  (Utilities|IsValid %(soul)s
    (:"Is Valid"
      (Class|BPSoulV6SC|Depart %(soul)s))))
''' % dict(soul=G('Soul'))

CODES['V6DebugJump'] = '''(fn V6DebugJump ()
  ;; DebugStage 0-4: salta al velo pleno de esa etapa (fase 3, que carga su celda) · 5: la carga final (V6_Surrounding ya
  ;; cargada en el arranque) · 6: los resultados (V6_Hall ya cargado).
  (if (<= %(d)s 4)
    %(k)s
    %(g3)s
    (elif (== %(d)s 5)
      %(k4)s
      %(g10)s
      (else
        %(k4)s
        %(g13)s))))
''' % dict(d=G('DebugStage'), k=S('K', G('DebugStage')), g3=GO('3'), k4=S('K', '4'), g10=GO('10'), g13=GO('13'))

# ================================================================================================= las fases 0-9 (§1.3)
CODES['V6F00'] = '''(fn V6F00 ()
  ;; 0 Arranque: espera el precalentado y la celda (V6_Hall; en debug 0-4 no hay celda que esperar)
  (if (and %(pw)s (or %(cv)s (and (>= %(d)s 0) (<= %(d)s 4))))
    (if (< %(d)s 0)
      %(g1)s
      (else
        (CallFunction|V6DebugJump)))))
''' % dict(pw=G('bPrewarmed'), cv=G('bCellVis'), d=G('DebugStage'), g1=GO('1'))

CODES['V6F01'] = '''(fn V6F01 ()
  ;; 1 Hall: HallIntro a Hall_IntroA; sale con bHallDone (bDone de V6FlowHall). La mano elegida queda en bRight.
  (if (not %(fb)s)
    %(fb1)s
    %(pi)s
    (CallFunction|V6RenderPct))
  (if (and (not %(fa)s) (>= %(pt)s %(ia)s))
    %(fa1)s
    (CallFunction|V6HallIntro))
  (CallFunction|V6FlowHall)
  (if %(done)s
    %(k0)s
    %(g2)s))
''' % dict(fb=G('bFB'), fb1=S('bFB', 'true'), pi=S('PctIdx', '0'), fa=G('bFA'), pt=G('PT'), ia=G('HallIntroA'), fa1=S('bFA', 'true'),
           done=G('bDone'), k0=S('K', '0'), g2=GO('2'))

CODES['V6F02'] = '''(fn V6F02 ()
  ;; 2 Velo cierra al color de la etapa K (Trans_VeloCierra); funde la musica de la celda; Alma se disuelve al AlmaVeloFrac
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6CellFadeAudio))
  (if (and (not %(fb)s) (>= %(pt)s (* %(vc)s %(fr)s)))
    %(fb1)s
    (CallFunction|V6AlmaOut))
  (if (>= %(pt)s %(vc)s)
    %(g3)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), fb=G('bFB'), fb1=S('bFB', 'true'), pt=G('PT'), vc=G('TransVeloCierra'), fr=G('AlmaVeloFrac'),
           g3=GO('3'))

CODES['V6F03'] = '''(fn V6F03 ()
  ;; 3 Velo pleno: descarga la celda anterior, espera que se vaya (su tag de prueba en 0, al menos 2 cuadros; plan B de R09),
  ;; carga la K, titulo (V6TitleTick). Al quedar visible: PawnTo + StagePrepare (V6CellReady). Sale con la celda visible y
  ;; PT >= Trans_VeloMinimo; tope Trans_VeloMinimo + Trans_CargaTope (abre igual y lo deja en el log).
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6CellUnload)
    %(cw0)s
    %(ni)s
    (Rendering|Material|SetMaterial %(title)s 0 %(tmi)s))
  %(cwp)s
  (if (and (not %(fb)s) (and (>= %(cw)s 3) (or (== %(gone)s 0) (>= %(pt)s %(tope)s))))
    %(fb1)s
    (CallFunction|V6CellLoad))
  (if (and %(fb)s (or (and %(cv)s (>= %(pt)s %(vm)s)) (>= %(pt)s (+ %(vm)s %(tope)s))))
    (if (not %(cv)s)
      %(late)s)
    %(g4)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), cw0=S('CellWait', '0'), ni=S('NextIdx', '(+ %s 1)' % G('K')), title=TITLE,
           tmi=AR('TitleMIs', G('K')), cwp=S('CellWait', '(+ %s 1)' % G('CellWait')), fb=G('bFB'), cw=G('CellWait'),
           gone=LEN('(Actor|GetAllActorswithTag %s)' % G('UnloadTag')), pt=G('PT'), tope=G('TransCargaTope'), fb1=S('bFB', 'true'),
           cv=G('bCellVis'), vm=G('TransVeloMinimo'), late=P('V6: ATENCION - la celda no quedo visible a tiempo: el velo abre igual'),
           g4=GO('4'))

CODES['V6F04'] = '''(fn V6F04 ()
  ;; 4 Abre y bienvenida: Alma al centro a Alma_EntraTrasVelo; VoWelcome[K] Alma_VozRetardo despues; sale Instr_SolapeVoz
  ;; antes del fin de la voz.
  (if (and (not %(fa)s) (>= %(pt)s %(ae)s))
    %(fa1)s
    (CallFunction|V6AlmaIn))
  (if (and (not %(fb)s) (>= %(pt)s (+ %(ae)s %(vr)s)))
    %(fb1)s
    (CallFunction|V6Say :Clip %(vo)s))
  (if (and %(fb)s (>= %(t)s (- %(ve)s %(sv)s)))
    %(g5)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), pt=G('PT'), ae=G('AlmaEntraTrasVelo'), fb=G('bFB'), fb1=S('bFB', 'true'),
           vr=G('AlmaVozRetardo'), vo=AR('VoWelcome', G('K')), t=G('T'), ve=G('VoEndT'), sv=G('InstrSolapeVoz'), g5=GO('5'))

CODES['V6F05'] = '''(fn V6F05 ()
  ;; 5 Instrucciones: StageIntro; Alma al costado. Sale con bInstrReady del guion (tope Instr_Tope[K]).
  (if (not %(fa)s)
    %(fa1)s
    %(v1)s
    (CallFunction|V6StageCall)
    (CallFunction|V6AlmaAside))
  (CallFunction|V6StageRead)
  (if (or %(rd)s (>= %(pt)s %(tope)s))
    %(g6)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), v1=S('Verb', '1'), rd=G('bReady'), pt=G('PT'), tope=AR('InstrTope', G('K')), g6=GO('6'))

CODES['V6F06'] = '''(fn V6F06 ()
  ;; 6 Practica: StageBegin; Alma se retira cuando deja de hablar por primera vez (o a Instr_Tope[K] si nunca hablo);
  ;; a Etapa_Tope[K] -> StageRequestEnd. Sale con bStageDone; tope: pedido + Corte_Espera.
  (if (not %(fa)s)
    %(fa1)s
    %(v2)s
    (CallFunction|V6StageCall)
    %(rq0)s
    %(at0)s
    %(ag0)s)
  (if %(talk)s
    %(at1)s)
  (if (and (not %(gone)s) (or (and %(talked)s (not %(talk)s)) (>= %(pt)s %(itope)s)))
    %(ag1)s
    (CallFunction|V6AlmaOut))
  (if (and (not %(rq)s) (>= %(pt)s %(etope)s))
    %(rq1)s
    %(ra)s
    %(v3)s
    (CallFunction|V6StageCall)
    (Development|PrintString %(msg)s :bPrintToScreen false))
  (CallFunction|V6StageRead)
  (if (or %(done)s (and %(rq)s (>= %(pt)s (+ %(rat)s %(ce)s))))
    %(g7)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), v2=S('Verb', '2'), rq0=S('bReq', 'false'), at0=S('bAlmaTalked', 'false'),
           ag0=S('bAlmaGone', 'false'), talk=G('bAlmaTalk'), at1=S('bAlmaTalked', 'true'), gone=G('bAlmaGone'), talked=G('bAlmaTalked'),
           pt=G('PT'), itope=AR('InstrTope', G('K')), ag1=S('bAlmaGone', 'true'), rq=G('bReq'), etope=AR('EtapaTope', G('K')),
           rq1=S('bReq', 'true'), ra=S('ReqAt', G('PT')), v3=S('Verb', '3'),
           msg=APP(APP('"V6: se acabo el tiempo de la etapa "', ITS(G('K'))), '" - se le pide que cierre por su propio camino"'),
           done=G('bDone'), rat=G('ReqAt'), ce=G('CorteEspera'), g7=GO('7'))

CODES['V6F07'] = '''(fn V6F07 ()
  ;; 7 Cierre: StageOutro; Alma al costado a Cierre_AlmaA; VoClose[K] Cierre_VozRetardo despues; a fin de voz menos
  ;; Carga_SaleAntesFinVoz -> carga (K < 4) o carga final (K = 4, fase 10). Leer los Res* del guion: T27.
  (if (not %(fa)s)
    %(fa1)s
    %(v4)s
    (CallFunction|V6StageCall))
  (if (and (not %(fb)s) (>= %(pt)s %(ca)s))
    %(fb1)s
    (CallFunction|V6AlmaBack))
  (if (and (not %(fc)s) (>= %(pt)s (+ %(ca)s %(cv)s)))
    %(fc1)s
    (CallFunction|V6Say :Clip %(vo)s))
  (if (and %(fc)s (>= %(t)s (- %(ve)s %(cs)s)))
    (if (< %(k)s 4)
      %(g8)s
      (else
        %(g10)s))))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), v4=S('Verb', '4'), fb=G('bFB'), fb1=S('bFB', 'true'), pt=G('PT'), ca=G('CierreAlmaA'),
           fc=G('bFC'), fc1=S('bFC', 'true'), cv=G('CierreVozRetardo'), vo=AR('VoClose', G('K')), t=G('T'), ve=G('VoEndT'),
           cs=G('CargaSaleAntesFinVoz'), k=G('K'), g8=GO('8'), g10=GO('10'))

CODES['V6F08'] = '''(fn V6F08 ()
  ;; 8 Carga (K < 4): Soul.Charge; sale cuando Soul.bBusy vuelve a false (se lee desde el segundo cuadro).
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6Charge))
  (CallFunction|V6SoulBusyCalc)
  (if (and %(fb)s (not %(busy)s))
    %(g9)s)
  %(fb1)s)
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), fb=G('bFB'), busy=G('bSoulBusy'), g9=GO('9'), fb1=S('bFB', 'true'))

CODES['V6F09'] = '''(fn V6F09 ()
  ;; 9 Invitacion: VoInvite[K] a Invita_Retardo; a fin de voz menos Invita_VeloAntesFinVoz -> K+1 y el velo cierra (fase 2)
  (if (and (not %(fa)s) (>= %(pt)s %(ir)s))
    %(fa1)s
    (CallFunction|V6Say :Clip %(vo)s))
  (if (and %(fa)s (>= %(t)s (- %(ve)s %(iv)s)))
    %(kp)s
    %(g2)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), pt=G('PT'), ir=G('InvitaRetardo'), vo=AR('VoInvite', G('K')), t=G('T'), ve=G('VoEndT'),
           iv=G('InvitaVeloAntesFinVoz'), kp=S('K', '(+ %s 1)' % G('K')), g2=GO('2'))

# ================================================================================================= las fases 10-18 (stubs)
# Avanzan con la Partitura. Se reemplazan en T26 (10-12) y T27 (13-18); las marcas y las salidas no cambian.
CODES['V6F10'] = '''(fn V6F10 ()
  ;; 10 Carga final (STUB de T26): Soul.FinalCharge; el velo va a negro en Final_NegroRampa (provisorio: T26 lo hace "solo
  ;; entorno"). Sale a Carga_Dur[4] + Final_Giro + Final_AnilloSuelta + Final_Pausa.
  (if (not %(fa)s)
    %(fa1)s
    %(pi)s
    (CallFunction|V6RenderPct)
    (CallFunction|V6FinalCharge)
    %(p)s)
  (if (>= %(pt)s (+ (+ %(cd)s %(fg)s) (+ %(fs)s %(fp)s)))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), pi=S('PctIdx', '6'), p=P('V6: STUB fase 10 (carga final), T26 la completa'), pt=G('PT'),
           cd=AR('CargaDur', '4'), fg=G('FinalGiro'), fs=G('FinalAnilloSuelta'), fp=G('FinalPausa'), g=GO('11'))

CODES['V6F11'] = '''(fn V6F11 ()
  ;; 11 Viaje (STUB de T26): Soul.Depart; carga V6_Hall SIN descargar V6_Surrounding (conviven hasta los creditos: KeepLS).
  ;; Sale con el Hall visible y PT >= Final_Viaje (si el Hall tarda, el viaje se alarga; tope + Trans_CargaTope).
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6Depart)
    %(keep)s
    %(n0)s
    (CallFunction|V6CellLoad))
  (if (or (and %(cv)s (>= %(pt)s %(fv)s)) (>= %(pt)s (+ %(fv)s %(tope)s)))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), keep=S('KeepLS', G('CurLS')), n0=S('NextIdx', '0'), cv=G('bCellVis'), pt=G('PT'),
           fv=G('FinalViaje'), tope=G('TransCargaTope'), g=GO('12'))

CODES['V6F12'] = '''(fn V6F12 ()
  ;; 12 Regreso (STUB de T26): HallReturn con LeadActor = V6LeadTP. Sale con bReturnDone (cortafuegos Res_Tope).
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6HallReturn))
  (CallFunction|V6HallFlags)
  (if (or (and %(fa)s %(done)s) (>= %(pt)s %(rt)s))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), done=G('bDone'), pt=G('PT'), rt=G('ResTope'), g=GO('13'))

CODES['V6F13'] = '''(fn V6F13 ()
  ;; 13 Resultados (STUB de T27): sale a Res_PanelA + Res_AlmaA (T27: al fin de V6_63 con Res_Voz63_Cues)
  (if (>= %(pt)s (+ %(pa)s %(aa)s))
    %(g)s))
''' % dict(pt=G('PT'), pa=G('ResPanelA'), aa=G('ResAlmaA'), g=GO('14'))

CODES['V6F14'] = '''(fn V6F14 ()
  ;; 14 Explorar (STUB de T27): Res_Explorar
  (if (>= %(pt)s %(re)s)
    %(g)s))
''' % dict(pt=G('PT'), re=G('ResExplorar'), g=GO('15'))

CODES['V6F15'] = '''(fn V6F15 ()
  ;; 15 Compartir (STUB de T27): sin botones todavia: el cortafuegos Res_Cortafuegos elige KEEP
  (if (>= %(pt)s %(rc)s)
    %(p)s
    %(g)s))
''' % dict(pt=G('PT'), rc=G('ResCortafuegos'), p=P('V6: STUB fase 15, cortafuegos -> KEEP'), g=GO('16'))

CODES['V6F16'] = '''(fn V6F16 ()
  ;; 16 Salida (STUB de T27): HallExit (bExitDone en false antes); sale con bExitDone (cortafuegos Res_Tope)
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6HallExit))
  (CallFunction|V6HallFlags)
  (if (or (and %(fa)s %(done)s) (>= %(pt)s %(rt)s))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), done=G('bDone'), pt=G('PT'), rt=G('ResTope'), g=GO('17'))

CODES['V6F17'] = '''(fn V6F17 ()
  ;; 17 Constelacion y creditos (STUB de T27): descarga V6_Surrounding; Creditos_Dur
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6UnloadKeep))
  (if (>= %(pt)s %(cr)s)
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), pt=G('PT'), cr=G('CreditosDur'), g=GO('18'))

CODES['V6F18'] = '''(fn V6F18 ()
  ;; 18 Fin: el velo funde a negro en Fundido_Dur (V6VeilTick); a Fin_Espera marca "V6 END" y reinicia (OpenLevel) o, en la
  ;; prueba de humo (-V6Smoke), sale del juego. T27 agrega el texto final y V6_71.
  (if (and (not %(fa)s) (>= %(pt)s %(fe)s))
    %(fa1)s
    (Development|PrintString "V6 END" :bPrintToScreen false)
    (if %(sm)s
      (Game|QuitGame)
      (else
        (Game|OpenLevel(byName) %(lv)s)))))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), pt=G('PT'), fe=G('FinEspera'), sm=G('bSmoke'), lv=G('LevelName'))

EVG = '''(event EventBeginPlay
  (CallFunction|V6Boot))
(event EventTick (DeltaSeconds)
  (CallFunction|V6Run :Dt DeltaSeconds))
'''

# ================================================================================================= BP_StageStub_V6_SC
SB = 'BP_StageStub_V6_SC'
GS = lambda n: G(n, SB)
SS = lambda n, val: S(n, val, SB)
STUB = {}
STUB['StagePrepare'] = '''(fn StagePrepare (bRight bAuto)
  %s
  %s
  %s
  %s
  %s
  %s
  (Development|PrintString "V6 STUB: prepare" :bPrintToScreen false))
''' % (SS('bRightUse', 'bRight'), SS('bAutoSim', 'bAuto'), SS('bInstrReady', 'false'), SS('bStageDone', 'false'), SS('Step', '0'), SS('Clock', '0.0'))
STUB['StageIntro'] = '''(fn StageIntro ()
  %s
  %s
  (Development|PrintString "V6 STUB: intro" :bPrintToScreen false))
''' % (SS('Step', '1'), SS('Clock', '0.0'))
STUB['StageBegin'] = '''(fn StageBegin ()
  %s
  %s
  %s
  (Development|PrintString "V6 STUB: begin" :bPrintToScreen false))
''' % (SS('bInstrReady', 'true'), SS('Step', '2'), SS('Clock', '0.0'))
STUB['StageRequestEnd'] = '''(fn StageRequestEnd ()
  ;; el contrato: el pedido SIEMPRE termina en bStageDone
  %s
  (Development|PrintString "V6 STUB: request end" :bPrintToScreen false))
''' % SS('bStageDone', 'true')
STUB['StageOutro'] = '''(fn StageOutro ()
  %s
  (Development|PrintString "V6 STUB: outro" :bPrintToScreen false))
''' % SS('Step', '3')
STUB['StubTick'] = '''(fn StubTick (Dt)
  ;; espera StubWait (3 s) en las instrucciones y otros StubWait en la practica
  %(cp)s
  (if (and (== %(st)s 1) (>= %(c)s %(w)s))
    %(ir)s)
  (if (and (== %(st)s 2) (and (>= %(c)s %(w)s) (not %(sd)s)))
    %(sd1)s
    (Development|PrintString "V6 STUB: stage done" :bPrintToScreen false)))
''' % dict(cp=SS('Clock', '(+ %s Dt)' % GS('Clock')), st=GS('Step'), c=GS('Clock'), w=GS('StubWait'), ir=SS('bInstrReady', 'true'),
           sd=GS('bStageDone'), sd1=SS('bStageDone', 'true'))
STUB_EVG = '''(event EventTick (DeltaSeconds)
  (CallFunction|StubTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
'''


def check(codes):
    for k, v in codes.items():
        body = '\n'.join(l for l in v.splitlines() if not l.strip().startswith(';;'))
        if body.count('(') != body.count(')'):
            raise SystemExit('parentesis desparejos en %s: %d vs %d' % (k, body.count('('), body.count(')')))
        if not body.startswith('(fn %s ' % k):
            raise SystemExit('el bloque %s no empieza con (fn %s ...)' % (k, k))


def strip_comments(code):
    # los ;; se dejan en los .dsl (para leer) pero se quitan antes de mandarlos a write_graph_dsl
    return '\n'.join(l for l in code.splitlines() if not l.strip().startswith(';;')) + '\n'


if __name__ == '__main__':
    check(CODES)
    check(STUB)
    funcs = {b['name']: [f[0] for f in b['funcs']] for b in SP.BPS}
    falta = [f for f in funcs[BPN] if f not in CODES] + [f for f in funcs[SB] if f not in STUB]
    sobra = [f for f in CODES if f not in funcs[BPN]] + [f for f in STUB if f not in funcs[SB]]
    if falta or sobra:
        raise SystemExit('funciones sin codigo: %s / codigo sin funcion en el spec: %s' % (falta, sobra))
    out = []
    for bp, codes, evg in [(SB, STUB, STUB_EVG), (BPN, CODES, EVG)]:
        d = os.path.join(HERE, 'dsl', bp)
        os.makedirs(d, exist_ok=True)
        for k, v in codes.items():
            open(os.path.join(d, k + '.dsl'), 'w', encoding='utf-8').write(v)
        open(os.path.join(d, 'EventGraph.dsl'), 'w', encoding='utf-8').write(evg)
        path = [b['path'] for b in SP.BPS if b['name'] == bp][0]
        out.append({'bp': path + '.' + bp, 'order': list(codes.keys()), 'codes': {k: strip_comments(v) for k, v in codes.items()},
                    'evg': evg})
    json.dump({'bps': out}, open(os.path.join(HERE, 'obrav6_dsl.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('obrav6_dsl.json:', ', '.join('%s %d grafos + EventGraph' % (o['bp'].split('.')[-1], len(o['order'])) for o in out))
