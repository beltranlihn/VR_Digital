# gen1.py (agente Unreal, CORRECCIONES-1 items 1 y 6, 2026-11-21): velo de la Obra fijo en el mundo, titulo una sola vez,
# viaje final fisico (el alma adelante como cometa, el pawn la sigue) hasta la puerta Este del Hall.
#   python gen1.py -> spec_corr1.json + dsl_corr1_dir.json (formato split.py)
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
V6 = '/Game/SoulCharger/ObraV6/Blueprints/'
DIR = V6 + 'BP_ObraV6_SC.BP_ObraV6_SC'
PART = '/Game/SoulCharger/ObraV6/Partitura/BP_PartituraV6_SC'
DUST = '/Game/SoulCharger/Hall/VFX/NS_SpaceDust_SC.NS_SpaceDust_SC'

Z = 'Z-Estado'; A = 'A-Autor'; C = 'C-Partitura'
dvars = [['VeilLoc', 'Vector', Z], ['bTitleSet', 'bool', Z], ['TitleRel', 'Transform', Z], ['PawnOld', 'Transform', Z],
         ['bTravOn', 'bool', Z], ['bTravTry', 'bool', Z], ['bTravDone', 'bool', Z], ['TravT', 'float', Z], ['TravYaw', 'float', Z],
         ['PawnV', 'float', Z], ['LeadV', 'float', Z], ['TravEnd', 'Vector', Z], ['TravA', 'Vector', Z], ['TravDir', 'Vector', Z],
         ['LeadA', 'obj:/Script/Engine.Actor', Z], ['MPV', 'float', Z], ['MPA', 'float', Z], ['MSV', 'float', Z], ['MSA', 'float', Z],
         ['PPV', 'float', Z], ['PSV', 'float', Z], ['PPL', 'Vector', Z], ['PSL', 'Vector', Z],
         ['FinalVeloAbreIni', 'float', C], ['FinalVeloAbreFin', 'float', C], ['FinalSigueRetardo', 'float', C]]
knobs = [['TravLen', 900.0], ['TravVMax', 120.0], ['TravAcc', 50.0], ['TravMinV', 8.0], ['TravAhead', 250.0], ['TravUp', 110.0]]
spec = {'bps': [
    dict(name='BP_PartituraV6_SC', path=PART, create=False,
         vars=[['Final_VeloAbreIni', 'float', '11 Final', True, False], ['Final_VeloAbreFin', 'float', '11 Final', True, False],
               ['Final_SigueRetardo', 'float', '11 Final', True, False]], funcs=[], comps=[],
         cdo={'Final_VeloAbreIni': 1.5, 'Final_VeloAbreFin': 6.0, 'Final_SigueRetardo': 0.8, 'Final_Viaje': 12.0}),
    dict(name='BP_ObraV6_SC', path=V6 + 'BP_ObraV6_SC', create=False,
         vars=[[n, t, c, False, False] for n, t, c in dvars] + [[n, 'float', A, True, False] for n, _ in knobs],
         funcs=[[f, []] for f in ('V6TitlePlace', 'V6LoadPartFinal', 'V6TravPrep', 'V6TravStart', 'V6TravCarry', 'V6TravCarrySoul',
                                  'V6TravTick', 'V6TravLead', 'V6TravMeas')], comps=[],
         cdo=dict([(n, v) for n, v in knobs] + [('FinalVeloAbreIni', 1.5), ('FinalVeloAbreFin', 6.0), ('FinalSigueRetardo', 0.8),
                                                 ('FinalViaje', 12.0)]))]}

G = lambda v, c=Z: '(Variables|%s|Get%s)' % (c, v)
S = lambda v, x, c=Z: '(Variables|%s|Set%s %s)' % (c, v, x)
PAWN = '(Game|GetPlayerPawn 0)'
EASE = '(Math|Float|FInterpEaseInOut 0.0 1.0 (Math|Float|MapRangeClamped %s %s %s 0.0 1.0) 2.0)'
P = lambda v: G(v, C)
D = {}
D['V6VeilTick'] = '''(fn V6VeilTick ()
  (bind _pt %(pt)s)
  (bind _f %(f)s)
  (bind _c10 (+ (+ %(aviso)s %(vuelo)s) (Utilities|Array|Get(acopy) %(cdur)s 4)))
  (bind _a1 (- 1.0 %(e1)s))
  (bind _a2 %(e2)s)
  (bind _a4 (- 1.0 %(e4)s))
  (bind _a10 %(e10)s)
  (bind _a11 (select %(travon)s (- 1.0 %(e11)s) 1.0))
  (bind _a12 (select %(travon)s 0.0 _a4))
  (bind _a18 %(e18)s)
  (bind _a (select (== _f 0) 1.0 (select (== _f 1) _a1 (select (== _f 2) _a2 (select (== _f 3) 1.0 (select (== _f 4) _a4 (select (== _f 10) _a10 (select (== _f 11) _a11 (select (== _f 12) _a12 (select (== _f 18) _a18 0.0))))))))))
  (bind _ci (select (or (<= _f 1) (>= _f 10)) 5 %(k)s))
  (Transformation|SetWorldLocation (Variables|Default|GetVeil) %(veilloc)s)
  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetVeil) "Amount" _a)
  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetVeil) "Floor" (select (or (> _a 0.985) (== _ci 5)) 0.0 0.02))
  (Rendering|Material|SetColorParameterValueOnMaterials (Variables|Default|GetVeil) "CTop" (Utilities|Array|Get(acopy) (Variables|A-Autor|GetVeilTop) _ci))
  (Rendering|Material|SetColorParameterValueOnMaterials (Variables|Default|GetVeil) "CHor" (Utilities|Array|Get(acopy) (Variables|A-Autor|GetVeilHor) _ci))
  (Rendering|SetVisibility (Variables|Default|GetVeil) (> _a 0.001)))
''' % dict(pt=G('PT'), f=G('Fase'), aviso=P('CargaAviso'), vuelo=P('CargaVuelo'), cdur=P('CargaDur'), k=G('K'),
           e1=EASE % ('_pt', P('HallVeloAbreIni'), P('HallVeloAbreFin')), e2=EASE % ('_pt', '0.0', P('TransVeloCierra')),
           e4=EASE % ('_pt', '0.0', P('TransVeloAbre')), e10=EASE % ('_pt', '_c10', '(+ _c10 %s)' % P('FinalNegroRampa')),
           e11=EASE % (G('TravT'), P('FinalVeloAbreIni'), P('FinalVeloAbreFin')), e18=EASE % ('_pt', '0.0', P('FundidoDur')),
           travon=G('TravOn'), veilloc=G('VeilLoc'))

TITLE = '(Variables|Default|GetTitle)'
D['V6TitleTick'] = '''(fn V6TitleTick ()
  (bind _fase %(f)s)
  (bind _pt %(pt)s)
  (if (== _fase 2)
    %(unset)s)
  (if (and (== _fase 3) (not %(tset)s))
    %(set)s
    (CallFunction|V6TitlePlace))
  (Rendering|Material|SetScalarParameterValueOnMaterials %(T)s "LT" %(t)s)
  (Rendering|Material|SetScalarParameterValueOnMaterials %(T)s "Reveal" (select (== _fase 3) (Math|Float|FInterpEaseInOut 0.0 1.0 (Math|Float|MapRangeClamped _pt %(ra)s (+ %(ra)s %(td)s) 0.0 1.0) 2.0) 1.0))
  (Rendering|Material|SetScalarParameterValueOnMaterials %(T)s "Out" (select (== _fase 4) (Math|Float|FInterpEaseInOut 0.0 1.0 (Math|Float|MapRangeClamped _pt 0.0 %(td)s 0.0 1.0) 2.0) 0.0))
  (Rendering|SetVisibility %(T)s (or (== _fase 3) (and (== _fase 4) (< _pt %(td)s)))))
''' % dict(f=G('Fase'), pt=G('PT'), t=G('T'), T=TITLE, tset=G('TitleSet'), set=S('TitleSet', 'true'), unset=S('TitleSet', 'false'),
           ra=P('TransTituloRevelaA'), td=P('TransTituloDur'))
CAM = '(Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))'
YAW = '(.yaw (Camera|GetCameraRotation (Game|GetPlayerCameraManager 0)))'
# una sola vez, al cerrar el velo, frente al yaw que el usuario tiene en ese momento (CORRECCIONES-1 #1)
D['V6TitlePlace'] = '''(fn V6TitlePlace ()
  (Transformation|SetWorldLocationAndRotation %(T)s (Math|Vector|vector+vector %(cam)s (Math|Vector|vector*vector (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) %(yaw)s) (Math|Trig|Sin(Degrees) %(yaw)s)) (Variables|A-Autor|GetTitleDist))) (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator 90.0 0.0 90.0) (Math|Rotator|MakeRotator 0.0 0.0 %(yaw)s)))
  (Development|PrintString "V6 TITULO fijo en el mundo (una vez, al cerrar el velo)" :bPrintToScreen false))
''' % dict(T=TITLE, cam=CAM, yaw=YAW)
D['V6LoadPartFinal'] = '''(fn V6LoadPartFinal ()
  (bind _p (Variables|A-Autor|GetPartitura))
  (Utilities|IsValid _p
    (:"Is Valid"
      (Variables|C-Partitura|SetFinalVeloAbreIni (Class|BPPartituraV6SC|GetFinalVeloAbreIni _p))
      (Variables|C-Partitura|SetFinalVeloAbreFin (Class|BPPartituraV6SC|GetFinalVeloAbreFin _p))
      (Variables|C-Partitura|SetFinalSigueRetardo (Class|BPPartituraV6SC|GetFinalSigueRetardo _p)))))
'''
# V6PawnTo: el titulo viaja RIGIDO con el usuario (se coloco frente a el bajo el velo cerrado); el velo se centra en el asiento a
# 120 cm (como EnterStage de la Obra); el recentrado solo al arrancar en el Hall (la Obra recentraba solo en HallStart)
D['V6PawnTo'] = '''(fn V6PawnTo ()
  (bind _tps (Actor|GetAllActorswithTag (Variables|A-Autor|GetStartTag)))
  (if (> (Utilities|Array|Length _tps) 0)
    (Variables|Z-Estado|SetStartLoc (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _tps 0)))
    (Variables|Z-Estado|SetStartYaw (.yaw (Transformation|GetActorRotation (Utilities|Array|Get(acopy) _tps 0))))
    (Variables|Z-Estado|SetTitleRel (Math|Transform|MakeRelativeTransform (Transformation|GetWorldTransform %(T)s) (Transformation|GetActorTransform %(pawn)s)))
    (Transformation|SetActorLocationAndRotation %(pawn)s (Variables|Z-Estado|GetStartLoc) (Math|Rotator|MakeRotator 0.0 0.0 (Variables|Z-Estado|GetStartYaw)) false true)
    (Transformation|SetWorldTransform %(T)s (Math|Transform|ComposeTransforms (Variables|Z-Estado|GetTitleRel) (Transformation|GetActorTransform %(pawn)s)))
    (Variables|Z-Estado|SetVeilLoc (Math|Vector|vector+vector (Variables|Z-Estado|GetStartLoc) (Math|Vector|MakeVector 0.0 0.0 120.0)))
    (if (== (Variables|Z-Estado|GetFase) 0)
      (CallFunction|V6Recenter))
    (Development|PrintString "V6: el usuario en v6_start" :bPrintToScreen false)
    (else
      (Development|PrintString "V6: ATENCION - la celda no tiene un TP con tag v6_start" :bPrintToScreen false))))
''' % dict(T=TITLE, pawn=PAWN)

# ---- viaje final (CORRECCIONES-1 #6) ----
D['V6TravPrep'] = '''(fn V6TravPrep ()
  %s
  %s
  %s
  %s
  (bind _l (Actor|GetAllActorswithTag (Variables|A-Autor|GetLeadTag)))
  (if (> (Utilities|Array|Length _l) 0)
    (Variables|Z-Estado|SetLeadA (Utilities|Array|Get(acopy) _l 0)))
  (Utilities|IsValid (Variables|Z-Estado|GetLeadA)
    (:"Is Valid"
      (Utilities|IsValid (Variables|Z-Estado|GetSoul)
        (:"Is Valid"
          (Transformation|SetActorLocation (Variables|Z-Estado|GetLeadA) (Transformation|GetActorLocation (Variables|Z-Estado|GetSoul)) false true)
          (Actor|Tick|AddTickPrerequisiteActor :self (Variables|Z-Estado|GetSoul) :PrerequisiteActor self)
          (CallFunction|V6SoulFollow))))))
''' % (S('TravOn', 'false'), S('TravTry', 'false'), S('TravDone', 'false'), S('TravT', '0.0'))
DUSTSP = '''      (Niagara|SpawnSystematLocation :SystemTemplate "%s" :Location (Math|Vector|vector+vector (Math|Vector|vector+vector (Variables|Z-Estado|GetTravA) (Math|Vector|vector*vector (Variables|Z-Estado|GetTravDir) (* %%s (Variables|A-Autor|GetTravLen)))) (Math|Vector|MakeVector 0.0 0.0 200.0)))''' % DUST
D['V6TravStart'] = '''(fn V6TravStart ()
  %(try)s
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (Variables|Z-Estado|SetTravEnd (Transformation|GetWorldLocation (Class|BPHallDirectorSC|GetStopReturn (Variables|Z-Estado|GetHall))))
      (Variables|Z-Estado|SetTravYaw (.yaw (Transformation|GetWorldRotation (Class|BPHallDirectorSC|GetStopReturn (Variables|Z-Estado|GetHall)))))
      (Variables|Z-Estado|SetTravDir (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) (Variables|Z-Estado|GetTravYaw)) (Math|Trig|Sin(Degrees) (Variables|Z-Estado|GetTravYaw)) 0.0))
      (Variables|Z-Estado|SetTravA (Math|Vector|vector-vector (Variables|Z-Estado|GetTravEnd) (Math|Vector|vector*vector (Variables|Z-Estado|GetTravDir) (Variables|A-Autor|GetTravLen))))
      (Variables|Z-Estado|SetPawnOld (Transformation|GetActorTransform %(pawn)s))
      (Transformation|SetActorLocationAndRotation %(pawn)s (Variables|Z-Estado|GetTravA) (Math|Rotator|MakeRotator 0.0 0.0 (Variables|Z-Estado|GetTravYaw)) false true)
      (CallFunction|V6TravCarry)
      (Variables|Z-Estado|SetVeilLoc (Math|Vector|vector+vector (Variables|Z-Estado|GetTravA) (Math|Vector|MakeVector 0.0 0.0 120.0)))
      (Class|BPHallDirectorSC|HallLight :self (Variables|Z-Estado|GetHall) :Lit false)
%(d1)s
%(d2)s
%(d3)s
      (Variables|Z-Estado|SetPawnV 0.0)
      (Variables|Z-Estado|SetLeadV 0.0)
      (Variables|Z-Estado|SetTravT 0.0)
      (Variables|Z-Estado|SetMPV 0.0)
      (Variables|Z-Estado|SetMPA 0.0)
      (Variables|Z-Estado|SetMSV 0.0)
      (Variables|Z-Estado|SetMSA 0.0)
      (Variables|Z-Estado|SetPPV 0.0)
      (Variables|Z-Estado|SetPSV 0.0)
      (Variables|Z-Estado|SetPPL (Transformation|GetActorLocation %(pawn)s))
      (Variables|Z-Estado|SetPSL (Transformation|GetActorLocation (Variables|Z-Estado|GetLeadA)))
      %(on)s
      (Development|PrintString "V6 VIAJE inicio: el alma adelante, el pawn la sigue hacia la puerta Este del Hall" :bPrintToScreen false))))
''' % dict(try_=None, pawn=PAWN, on=S('TravOn', 'true'), d1=DUSTSP % '0.15', d2=DUSTSP % '0.5', d3=DUSTSP % '0.85',
           **{'try': S('TravTry', 'true')})
REL = '(Math|Transform|ComposeTransforms (Math|Transform|MakeRelativeTransform %s (Variables|Z-Estado|GetPawnOld)) (Transformation|GetActorTransform (Game|GetPlayerPawn 0)))'
D['V6TravCarry'] = '''(fn V6TravCarry ()
  (Transformation|SetWorldTransform %(T)s %(rt)s)
  (Utilities|IsValid (Variables|Z-Estado|GetLeadA)
    (:"Is Valid"
      (Transformation|SetActorTransform (Variables|Z-Estado|GetLeadA) %(rl)s false true)
      (CallFunction|V6TravCarrySoul))))
''' % dict(T=TITLE, rt=REL % ('(Transformation|GetWorldTransform %s)' % TITLE),
           rl=REL % '(Transformation|GetActorTransform (Variables|Z-Estado|GetLeadA))')
D['V6TravCarrySoul'] = '''(fn V6TravCarrySoul ()
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Transformation|SetActorTransform (Variables|Z-Estado|GetSoul) %s false true))))
''' % (REL % '(Transformation|GetActorTransform (Variables|Z-Estado|GetSoul))')
ACC, VMAX, MINV = '(Variables|A-Autor|GetTravAcc)', '(Variables|A-Autor|GetTravVMax)', '(Variables|A-Autor|GetTravMinV)'
DT = '(Math|Float|Max(Float) (Variables|Z-Estado|GetDtS) 0.0001)'
LAW = '(Math|Float|Min(Float) (Math|Float|Min(Float) (+ %s (* ' + ACC + ' %s)) ' + VMAX + ') (Math|Float|Max(Float) (Math|Float|Sqrt (* 2.0 (* ' + ACC + ' %s))) ' + MINV + '))'
PL = '(Transformation|GetActorLocation (Game|GetPlayerPawn 0))'
DP = '(Math|Vector|Distance2D(Vector) (Variables|Z-Estado|GetTravEnd) %s)' % PL
TS = lambda x: '(Utilities|String|ToString(Float) %s)' % x
AP = lambda a, b: '(Utilities|String|Append %s %s)' % (a, b)
parts = ['"V6 VIAJE fin t="', TS(G('TravT')), '" pawn vmax="', TS(G('MPV')), '" amax="', TS(G('MPA')), '" alma vmax="', TS(G('MSV')), '" amax="', TS(G('MSA'))]
msg = parts[-1]
for p_ in reversed(parts[:-1]):
    msg = AP(p_, msg)
D['V6TravTick'] = '''(fn V6TravTick ()
  (bind _dt %(dt)s)
  (Variables|Z-Estado|SetTravT (+ (Variables|Z-Estado|GetTravT) _dt))
  (if (>= (Variables|Z-Estado|GetTravT) (Variables|C-Partitura|GetFinalSigueRetardo))
    (Variables|Z-Estado|SetPawnV %(law)s)
    (Transformation|SetActorLocation (Game|GetPlayerPawn 0) (Math|Vector|vector+vector %(pl)s (Math|Vector|vector*vector (Variables|Z-Estado|GetTravDir) (Math|Float|Min(Float) (* (Variables|Z-Estado|GetPawnV) _dt) %(dp)s))) false true))
  (if (and (not (Variables|Z-Estado|GetTravDone)) (or (< %(dp)s 0.5) (>= (Variables|Z-Estado|GetTravT) (Variables|C-Partitura|GetFinalViaje))))
    (Variables|Z-Estado|SetTravDone true)
    (Development|PrintString %(msg)s :bPrintToScreen false))
  (CallFunction|V6TravLead)
  (CallFunction|V6TravMeas))
''' % dict(dt=DT, law=LAW % ('(Variables|Z-Estado|GetPawnV)', '_dt', DP), pl=PL, dp=DP, msg=msg)
LE = '(Math|Vector|vector+vector (Math|Vector|vector+vector (Variables|Z-Estado|GetTravEnd) (Math|Vector|vector*vector (Variables|Z-Estado|GetTravDir) (Variables|A-Autor|GetTravAhead))) (Math|Vector|MakeVector 0.0 0.0 (Variables|A-Autor|GetTravUp)))'
LL = '(Transformation|GetActorLocation (Variables|Z-Estado|GetLeadA))'
DL = '(Math|Vector|Distance(Vector) %s %s)' % (LE, LL)
D['V6TravLead'] = '''(fn V6TravLead ()
  (bind _dt %(dt)s)
  (Utilities|IsValid (Variables|Z-Estado|GetLeadA)
    (:"Is Valid"
      (Variables|Z-Estado|SetLeadV %(law)s)
      (Transformation|SetActorLocation (Variables|Z-Estado|GetLeadA) (Math|Vector|vector+vector %(ll)s (Math|Vector|vector*vector (Math|Vector|Normalize (Math|Vector|vector-vector %(le)s %(ll)s)) (Math|Float|Min(Float) (* (Variables|Z-Estado|GetLeadV) _dt) %(dl)s))) false true))))
''' % dict(dt=DT, law=LAW % ('(Variables|Z-Estado|GetLeadV)', '_dt', DL), ll=LL, le=LE, dl=DL)
SL = '(Transformation|GetActorLocation (Variables|Z-Estado|GetSoul))'
D['V6TravMeas'] = '''(fn V6TravMeas ()
  (bind _dt %(dt)s)
  (bind _pv (+ (Variables|Z-Estado|GetPPV) (* (- (/ (Math|Vector|Distance(Vector) %(pl)s (Variables|Z-Estado|GetPPL)) _dt) (Variables|Z-Estado|GetPPV)) (Math|Float|Clamp(Float) (/ _dt 0.1) 0.0 1.0))))
  (Variables|Z-Estado|SetMPV (Math|Float|Max(Float) (Variables|Z-Estado|GetMPV) _pv))
  (Variables|Z-Estado|SetMPA (Math|Float|Max(Float) (Variables|Z-Estado|GetMPA) (/ (Math|Float|Absolute(Float) (- _pv (Variables|Z-Estado|GetPPV))) _dt)))
  (Variables|Z-Estado|SetPPV _pv)
  (Variables|Z-Estado|SetPPL %(pl)s)
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (bind _sv (+ (Variables|Z-Estado|GetPSV) (* (- (/ (Math|Vector|Distance(Vector) %(sl)s (Variables|Z-Estado|GetPSL)) _dt) (Variables|Z-Estado|GetPSV)) (Math|Float|Clamp(Float) (/ _dt 0.1) 0.0 1.0))))
      (Variables|Z-Estado|SetMSV (Math|Float|Max(Float) (Variables|Z-Estado|GetMSV) _sv))
      (if (> (/ (Math|Float|Absolute(Float) (- _sv (Variables|Z-Estado|GetPSV))) _dt) 150.0)
        (Development|PrintString (Utilities|String|Append "V6 VIAJE alma tiron: t=" (Utilities|String|Append (Utilities|String|ToString(Float) (Variables|Z-Estado|GetTravT)) (Utilities|String|Append " v=" (Utilities|String|Append (Utilities|String|ToString(Float) _sv) (Utilities|String|Append " v0=" (Utilities|String|Append (Utilities|String|ToString(Float) (Variables|Z-Estado|GetPSV)) (Utilities|String|Append " dt=" (Utilities|String|ToString(Float) _dt)))))))) :bPrintToScreen false))
      (Variables|Z-Estado|SetMSA (Math|Float|Max(Float) (Variables|Z-Estado|GetMSA) (/ (Math|Float|Absolute(Float) (- _sv (Variables|Z-Estado|GetPSV))) _dt)))
      (Variables|Z-Estado|SetPSV _sv)
      (Variables|Z-Estado|SetPSL %(sl)s))))
''' % dict(dt=DT, pl=PL, sl=SL)
D['V6F11'] = '''(fn V6F11 ()
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6HideCell)
    (Variables|Z-Estado|SetKeepLS (Variables|Z-Estado|GetCurLS))
    (Variables|Z-Estado|SetNextIdx 0)
    (CallFunction|V6CellLoad)
    (Variables|Z-Estado|SetBuildStep 0)
    (CallFunction|V6ResPush)
    (CallFunction|V6TravPrep)
    (Development|PrintString "V6: viaje - el alma sola adelante; bajo el velo se carga el Hall" :bPrintToScreen false))
  (CallFunction|V6ResBuildTick)
  (if (and (not %(try)s) (Variables|Z-Estado|GetCellVis))
    (CallFunction|V6TravStart))
  (if %(on)s
    (CallFunction|V6TravTick))
  (if (or (and (Variables|Z-Estado|GetResBuilt) (or %(done)s (and %(try)s (not %(on)s)))) (>= (Variables|Z-Estado|GetPT) (+ (Variables|C-Partitura|GetFinalViaje) (Variables|C-Partitura|GetTransCargaTope))))
    (Variables|Z-Estado|SetFaseNext 12)
    (CallFunction|V6GoFase)))
''' % dict(try_=None, on=G('TravOn'), done=G('TravDone'), **{'try': G('TravTry')})

if __name__ == '__main__':
    run = json.load(open(os.path.join(HERE, '..', 'b2u', 'dsl_robot_dir.json'), encoding='utf-8'))['bps'][0]['codes']['V6Run']
    a0 = '  (CallFunction|V6DustTick :Dt (Variables|Z-Estado|GetDtS))\n'
    assert a0 in run
    D['V6Run'] = run.replace(a0, '')
    boot = [b for b in json.load(open(os.path.join(HERE, '..', 't14', 'obrav6_dsl.json'), encoding='utf-8'))['bps'] if 'V6Boot' in b.get('codes', {})][0]['codes']['V6Boot']
    a = '  (Transformation|SetAbsolute (Variables|Default|GetTitle) true true true)\n'
    assert a in boot
    boot = boot.replace(a, a + '  (Transformation|SetWorldScale3D (Variables|Default|GetVeil) (Math|Vector|MakeVector 100.0 100.0 100.0))\n'
                        '  (Variables|Z-Estado|SetVeilLoc (Math|Vector|vector+vector (Transformation|GetActorLocation (Game|GetPlayerPawn 0)) (Math|Vector|MakeVector 0.0 0.0 120.0)))\n'
                        '  (Variables|Z-Estado|SetTravOn false)\n')
    b = '  (CallFunction|V6LoadPartitura)\n'
    assert b in boot
    D['V6Boot'] = boot.replace(b, b + '  (CallFunction|V6LoadPartFinal)\n')
    D.update({k: v.replace('(Math|Vector|vector+vector ', '(+ ').replace('(Math|Vector|vector-vector ', '(- ').replace('(Math|Vector|vector*vector ', '(* ') for k, v in D.items()})
    for k, c in D.items():
        assert c.count('(') == c.count(')'), (k, c.count('('), c.count(')'))
        assert '|Getb' not in c and '|Setb' not in c and 'vector+vector' not in c, k
    json.dump(spec, open(os.path.join(HERE, 'spec_corr1.json'), 'w', encoding='utf-8'), indent=1)
    json.dump({'bps': [{'bp': DIR, 'order': list(D.keys()), 'codes': D}]}, open(os.path.join(HERE, 'dsl_corr1_dir.json'), 'w', encoding='utf-8'), indent=1)
    D.update({k: v.replace('(Math|Vector|vector+vector ', '(+ ').replace('(Math|Vector|vector-vector ', '(- ').replace('(Math|Vector|vector*vector ', '(* ') for k, v in D.items()})
    print('ok', len(D), sum(len(c) for c in D.values()))
