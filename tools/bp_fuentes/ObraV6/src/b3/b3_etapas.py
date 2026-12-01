# b3_etapas.py (2026-11-21, B3, prioridades 3 y 4) - T21b Entering, T22b Recognizing, T25b Surrounding y T20b Hall COMPLETOS.
#   python b3_etapas.py -> spec_b3e.json (variables y funciones nuevas) + b3e_dsl.json + dsl/<BP>/*.dsl
# Cada guion amplia su minimo de b1: REEMPLAZA las funciones de b1 nombradas en REPL (grafo vaciado y reescrito) y agrega las
# nuevas. Requiere el parche de b1 (parches_b1: claves STRING TitleS/LineS y PanelClose(GiveOut)) y la API real del panel
# (T13: PanelOpen, PanelLine, PanelDemo(Demo), SetLive(R), PanelStepOk, PanelClose(GiveOut), GiveTarget) y del alma (T12:
# Born(Chosen), Blink(Cav), GoHud). Maquetas: 1 y 4 en panel_b3.py; 3 y 7 ya construidas (T13).
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SRC, 't14'))
sys.path.insert(0, os.path.join(SRC, 'b1'))
sys.path.insert(0, os.path.join(SRC, 'b2'))
import spec_obrav6 as T14
import spec_b1 as B1
import spec_b2 as B2

F, I, B, S, N = 'float', 'int', 'bool', 'string', 'name'
SND, ACT = T14.SND, 'obj:/Script/Engine.Actor'
VO = T14.VO
v = T14.v
DN = T14.DN
PANEL = 'Class|BPInstrPanelV6SC|'
C_PACER = B1.C_PACER
C_BLOB = B1.C_BLOB
C_SCAPE = '/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartScape_SC.BP_HeartScape_SC_C'
C_RIG = '/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC_C'


def PV(rows):
    return [v(DN(r), F, 'C-Partitura', False, T14.PDEF[r][1] != 'f') for r in rows]


def PC(rows):
    return {DN(r): T14.PDEF[r][2] for r in rows}


SPEC = {
 'BP_StageEntering_V6_SC': dict(
   rows=['Entering_Explora', 'Entering_Ciclos', 'Entering_CuentaAntes', 'Instr_AyudaA'],
   vars=([v('Line2S', S, 'A-Autor', True), v('DemoId', I, 'A-Autor', True), v('Breaths', I, 'A-Autor', True)]
         + [v(n, F, 'A-Autor', True) for n in 'ZoneHold FinIn FinHold FinEx FinEmpty SighIn SighEx VoLead LiveBase LiveAmp'.split()]
         + [v(n, SND, 'A-Autor', True) for n in 'Vo11h Vo12 Vo13 Vo14 Vo15a Vo15b Vo16a Vo16b Vo16c Vo16d Vo16e Vo16f Vo16g Vo16h Vo16i'.split()]
         + [v('Step', I, 'Z-Estado'), v('BreathN', I, 'Z-Estado'), v('LastPh', I, 'Z-Estado'), v('ZoneT', F, 'Z-Estado'), v('BeginT', F, 'Z-Estado'),
            v('Pacer', 'obj:' + C_PACER, 'Z-Estado'), v('GiveActor', ACT, 'Z-Estado')]
         + [v(n, B, 'Z-Estado') for n in 'bLow bHelped bSetF1 bSetF2 bSaidNat bSaid14 bSaid15a bSaid15b'.split()]),
   cdo=dict(Line2S='l_breathe', DemoId=3, Breaths=2, ZoneHold=1.5, FinIn=5.0, FinHold=3.0, FinEx=10.0, FinEmpty=5.0, SighIn=5.0, SighEx=6.0,
            VoLead=0.8, LiveBase=0.22, LiveAmp=0.1, bGiveOut=True, Steps=2,
            **{('Vo' + k): VO('V6_' + k) for k in '11h 12 13 14 15a 15b 16a 16b 16c 16d 16e 16f 16g 16h 16i'.split()}),
   funcs=['SEnLoadP', 'SEnTut', 'SEnBreathCount', 'SEnCue', 'SEnCueSay', 'SEnVoices']),
 'BP_StageRecognizing_V6_SC': dict(
   rows=['Recog_Poema1A', 'Recog_Poema2Min', 'Instr_AyudaA'],
   vars=([v('DemoId', I, 'A-Autor', True), v('HeartPulses', I, 'A-Autor', True)]
         + [v(n, F, 'A-Autor', True) for n in 'RiseWait LiveBase LiveAmp'.split()]
         + [v(n, SND, 'A-Autor', True) for n in 'Vo21h Vo22 Vo23 Vo24'.split()]
         + [v(n, F, 'Z-Estado') for n in 'RiseAt BeginT Said23At'.split()]
         + [v(n, B, 'Z-Estado') for n in 'bHelped bRisen bSaid22 bSaid23 bSaid24 bBeatHi'.split()] + [v('Scape', ACT, 'Z-Estado'), v('LocalBeats', I, 'Z-Estado')]),
   cdo=dict(DemoId=4, HeartPulses=3, RiseWait=2.9, LiveBase=0.26, LiveAmp=0.12, bGiveOut=True,
            Vo21h=VO('V6_21h'), Vo22=VO('V6_22'), Vo23=VO('V6_23'), Vo24=VO('V6_24')),
   funcs=['SReLoadP', 'SReVoices', 'SReInstr']),
 'BP_StageSurrounding_V6_SC': dict(
   rows=['Surr_Tut', 'Surr_AyudaA', 'Surr_Poema1A', 'Surr_Poema2A', 'Surr_AvisoAntes', 'Etapa_Tope'],
   vars=([v('DemoId', I, 'A-Autor', True), v('LineChoose', S, 'A-Autor', True), v('LineDraw', S, 'A-Autor', True), v('PoemWaitMax', F, 'A-Autor', True)]
         + [v(n, SND, 'A-Autor', True) for n in 'Vo52 Vo53 Vo54 Vo55 Vo55h Vo56 Vo57 Vo58 Vo59'.split()]
         + [v('Step', I, 'Z-Estado')] + [v(n, F, 'Z-Estado') for n in 'DrawT0 BeginT Poem1Ask Poem2Ask'.split()]
         + [v(n, B, 'Z-Estado') for n in 'bHelped bSaid55 bSaid56 bSaid57 bSaid58 bEndAsked'.split()]),
   cdo=dict(DemoId=7, LineChoose='l_choose', LineDraw='l_draw', PoemWaitMax=4.0, VoInstr=VO('V6_51'), LineS='l_palette',
            **{('Vo' + k): VO('V6_' + k) for k in '52 53 54 55 55h 56 57 58 59'.split()}),
   funcs=['SSuLoadP', 'SSuTut', 'SSuDraw', 'SSuAskEnd']),
 'BP_StageHall_V6_SC': dict(
   rows=['Hall_AyudaA'],
   vars=([v(n, S, 'A-Autor', True) for n in 'TitleHand LineHand TitleSoul LineSoul'.split()]
         + [v(n, SND, 'A-Autor', True) for n in 'Vo04h Vo05h SfxHand'.split()] + [v(n, I, 'A-Autor', True) for n in 'Demo1 Demo2 BlinkFrom BlinkAll'.split()]
         + [v(n, F, 'Z-Estado') for n in 'P1At P2At PulseAt'.split()] + [v('BlinkK', I, 'Z-Estado'), v('Rig', 'obj:' + C_RIG, 'Z-Estado')]
         + [v(n, B, 'Z-Estado') for n in 'bP1 bP2 bHelp1 bHelp2'.split()]),
   cdo=dict(TitleHand='t_hand', LineHand='l_hand', TitleSoul='t_soul', LineSoul='l_soul', Vo04h=VO('V6_04h'), Vo05h=VO('V6_05h'),
            SfxHand=T14.R(T14.V6 + 'Audio/SFX/SFX_V6_HandChosen.SFX_V6_HandChosen'), Demo1=1, Demo2=2, BlinkFrom=17, BlinkAll=22),
   funcs=['SHaLoadP', 'SHaPanel1', 'SHaPanel2', 'SHaPanelOk', 'SHaPulse', 'SHaBlink']),
}
for bp, d in SPEC.items():
    d['vars'] = PV(d['rows']) + d['vars']
    d['cdo'].update(PC(d['rows']))

CAT = {}
PARCHE = json.load(open(os.path.join(SRC, 'parches_b1', 'spec_parche_b1.json'), encoding='utf-8'))['bps']
for lst in (B1.BPS, B2.BPS, PARCHE, [dict(name=k, vars=d['vars']) for k, d in SPEC.items()]):
    for b in lst:
        for n, t, c, ed, arr in b['vars']:
            CAT[(b['name'], n[1:] if (n.startswith('b') and n[1:2].isupper()) else n)] = c


def expand(code, bp):
    def var(n):
        if (bp, n) not in CAT: raise SystemExit('variable desconocida %s en %s' % (n, bp))
        return '(Variables|%s|Get%s)' % (CAT[(bp, n)], n)

    def setter(m):
        if (bp, m.group(1)) not in CAT: raise SystemExit('variable desconocida %s en %s' % (m.group(1), bp))
        return '(Variables|%s|Set%s ' % (CAT[(bp, m.group(1))], m.group(1))
    code = re.sub(r'\(AR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|Get(acopy) ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(G ([A-Za-z0-9]+)\)', lambda m: var(m.group(1)), code)
    code = re.sub(r'\(S ([A-Za-z0-9]+) ', setter, code)
    assert not re.search(r'\((G|S|AR) ', code)
    return code


def valid(x, body, bad=None):
    s = '(Utilities|IsValid %s\n    (:"Is Valid"\n      %s)' % (x, body.replace('\n', '\n      '))
    if bad:
        s += '\n    (:"Is Not Valid"\n      %s)' % bad.replace('\n', '\n      ')
    return s + ')'


def loadp(p, rows):
    return '(fn %sLoadP ()\n  %s)\n' % (p, valid('(G Partitura)', '\n'.join('(S %s (Class|BPPartituraV6SC|Get%s (G Partitura)))' % (DN(r), DN(r)) for r in rows)))


FREE = '(>= (G T) (G VoEndT))'
SAYF = lambda p, clip: '(CallFunction|%sSay :Clip (G %s))' % (p, clip)
PR = lambda tag, s: '(Development|PrintString "V6 %s: %s" :bPrintToScreen false)' % (tag, s)
TICK = lambda p: '''(fn %sTick (Dt)
  ;; (B3, reemplaza el comun de b1) bInstrReady lo pone el gesto del usuario (o el tutorial), no el fin de la voz
  (S T (+ (G T) Dt))
  (S PT (+ (G PT) Dt))
  (CallFunction|%sMech))
''' % (p, p)


def panel_up(p, title='TitleS', line='LineS', demo='DemoId', steps='(G Steps)', give=None):
    body = '(%(P)sPanelOpen :self (G Panel) :TitleKey (G %(t)s) :Steps %(st)s)\n(%(P)sPanelLine :self (G Panel) :LineKey (G %(l)s))\n(%(P)sPanelDemo :self (G Panel) :Demo (G %(d)s))' % dict(
        P=PANEL, t=title, l=line, d=demo, st=steps)
    if give:
        body += '\n(%sSetGiveTarget :self (G Panel) :GiveTarget (G %s))' % (PANEL, give)
    return '''(S Panel (Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  %s''' % (B1.C_PANEL, valid('(G Panel)', body))


CODES = {k: {} for k in SPEC}
REPL = {}

# ================================================================================================= T21b · Entering
E, p, tag = CODES['BP_StageEntering_V6_SC'], 'SEn', 'StageEntering'
E['SEnLoadP'] = loadp(p, SPEC['BP_StageEntering_V6_SC']['rows'])
E['SEnFind'] = '''(fn SEnFind ()
  (S Alma (Actor|GetActorOfClass "/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"))
  (S Tool (Actor|GetActorOfClass "/Game/SoulCharger/Shared/UserTool/BP_UserTool_SC.BP_UserTool_SC_C"))
  (S BS (Actor|GetActorOfClass "%s"))
  (S BRig (Actor|GetActorOfClass "%s"))
  (S Pacer (Actor|GetActorOfClass "%s"))
  (S GiveActor (Actor|GetActorOfClass "%s")))
''' % (B1.C_BSTAGE, B1.C_BRIG, C_PACER, C_BLOB)
E['SEnPrep'] = ''';; (T21b) bajo el velo: metaball y pacer ocultos, la vida del valle, la mano del rig, Entering_Explora -> ExploreTime y
;; Entering_Ciclos -> Cycles del pacer. VERIFICAR: los setters SetExploreTime (BP_BreathStage_SC, perilla ExploreTime) y
;; SetCycles (BP_Pacer_SC, Cycles int: por eso el Truncate).
(fn SEnPrep ()
  (CallFunction|SEnLoadP)
  (S Step 0)
  (S BreathN 0)
  (S LastPh -1)
  (S ZoneT 0.0)
  (S Low false)
  (S Helped false)
  (S SetF1 false)
  (S SetF2 false)
  (S SaidNat false)
  (S Said14 false)
  (S Said15a false)
  (S Said15b false)
  (CallFunction|SEnHideMech)
  %s)
''' % valid('(G BS)', '''(Class|BPBreathStageSC|StageEnv (G BS))
(Class|BPBreathStageSC|SetExploreTime :self (G BS) :ExploreTime (G EnteringExplora))
%s''' % valid('(G BRig)', '''(Class|BPBreathRigSC|SetHandedness :self (G BRig) :bRightSide (G RightUse))
(Class|BPBreathRigSC|SetFakeBreath :self (G BRig) :bFakeBreath (G AutoSim))
%s''' % valid('(G Pacer)', '(Class|BPPacerSC|SetCycles :self (G Pacer) :Cycles (Math|Float|Truncate (G EnteringCiclos)))')))
E['StageIntro'] = ''';; (T21b) panel de 2 pasos (maqueta 3), V6_11, el rig se activa (se lee la zona y la respiracion desde ya)
(fn StageIntro ()
  (S Ph 1)
  (S PT 0.0)
  (S Step 1)
  (CallFunction|SEnPanelUp)
  (CallFunction|SEnSay :Clip (G VoInstr))
  (CallFunction|SEnIntroMech)
  %s)
''' % PR(tag, 'StageIntro')
E['SEnPanelUp'] = '''(fn SEnPanelUp ()
  ;; maqueta 3 (torso + sensor bajo las costillas); al cerrar, el aro sale hacia la esfera (GiveTarget = el metaball, GiveOut)
  %s)
''' % panel_up(p, give='GiveActor')
E['SEnIntroMech'] = '''(fn SEnIntroMech ()
  %s
  %s)
''' % (valid('(G Tool)', '(Class|BPUserToolSC|ShowMando :self (G Tool) :Right (G RightUse))\n(Class|BPUserToolSC|ToSensor :self (G Tool) :Color (G SensorColor))'),
       '(CallFunction|SEnRig)' if False else '')
E['SEnIntroMech'] = '''(fn SEnIntroMech ()
  ;; el sensor en la mano y el rig activo (BreathTick de la demo, fase 2)
  %s)
''' % valid('(G BRig)', '(Class|BPBreathRigSC|SetRigActive :self (G BRig) :bOn true)\n' + valid('(G Tool)', '(Class|BPUserToolSC|ShowMando :self (G Tool) :Right (G RightUse))\n(Class|BPUserToolSC|ToSensor :self (G Tool) :Color (G SensorColor))'))
E['SEnBreathCount'] = '''(fn SEnBreathCount ()
  ;; BreathCount de la demo: una respiracion = bajar de -0,3 y volver a pasar 0,4 (BreathSigned del rig)
  %s)
''' % valid('(G BRig)', '''(bind s (Class|BPBreathRigSC|GetBreathSigned (G BRig)))
(if (< s -0.3)
  (S Low true))
(if (and (G Low) (> s 0.4))
  (S Low false)
  (S BreathN (+ (G BreathN) 1)))
(Utilities|IsValid (G Panel)
  (:"Is Valid"
    (%sSetLive :self (G Panel) :R (+ (G LiveBase) (* (G LiveAmp) s)))))''' % PANEL)
E['SEnTut'] = ''';; GUION §5 E2-E4. Paso 1: sensor apoyado ZoneHold s (zona del rig) -> ok, segunda linea, V6_12 (ayuda V6_11h a
;; Instr_AyudaA[0] sin zona). Paso 2: Breaths respiraciones -> ok y bInstrReady (el aro respira con el usuario: SetLive).
(fn SEnTut ()
  %s)
''' % valid('(G BRig)', '''(if (== (G Step) 1)
  (S ZoneT (select (or (Class|BPBreathRigSC|GetZone (G BRig)) (G AutoSim)) (+ (G ZoneT) (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05)) 0.0))
  (if (and (not (G Helped)) (and (== (G ZoneT) 0.0) (and (>= (G PT) (AR InstrAyudaA 0)) %(free)s)))
    (S Helped true)
    %(s11h)s)
  (if (>= (G ZoneT) (G ZoneHold))
    (S Step 2)
    (S BreathN 0)
    (S Low false)
    (CallFunction|SEnStepOk)
    %(s12)s))
(if (== (G Step) 2)
  (CallFunction|SEnBreathCount)
  (if (>= (G BreathN) (G Breaths))
    (S Step 3)
    (S InstrReady true)
    (CallFunction|SEnStepOk)
    %(pr)s))''' % dict(free=FREE, s11h=SAYF(p, 'Vo11h'), s12=SAYF(p, 'Vo12'), pr=PR(tag, 'dos respiraciones: bInstrReady')))
E['SEnStepOk'] = None   # se agrega al spec abajo
E['SEnBeginMech'] = ''';; (T21b) la esfera y el pacer aparecen; StageIntro + StageBegin de la etapa (exploracion, cuenta, pacer); V6_13
(fn SEnBeginMech ()
  (S BeginT (G T))
  (CallFunction|SEnShowMech)
  (CallFunction|SEnSay :Clip (G Vo13))
  %s)
''' % valid('(G BS)', '(Class|BPBreathStageSC|StageIntro (G BS))\n(Class|BPBreathStageSC|StageBegin (G BS))')
E['SEnVoices'] = ''';; GUION §5 E6: V6_14 a Entering_Explora - (duracion + VoLead); V6_15a al entrar la etapa en su cuenta (fase 12, como la demo);
;; V6_15b al arrancar el pacer; despues las voces de cada fase del pacer (SEnCue).
;; VERIFICAR: las voces internas de BP_BreathStage_SC en la instancia de V6_Entering (ClipInstr/Explore/Help/Ready,
;; CountSound, HoldSound/ExhaleSound, bCycleVO): tienen que estar en silencio (SND_Demo_Silence) o apagadas.
(fn SEnVoices ()
  (if (and (not (G Said14)) (and %(free)s (>= (G T) (- (+ (G BeginT) (G EnteringExplora)) (+ (Class|SoundBase|GetDuration (G Vo14)) (G VoLead))))))
    (S Said14 true)
    %(s14)s)
  %(rest)s)
''' % dict(free=FREE, s14=SAYF(p, 'Vo14'), rest=valid('(G BS)', '''(if (and (not (G Said15a)) (== (Class|BPBreathStageSC|GetPhase (G BS)) 12))
  (S Said15a true)
  %s)
%s''' % (SAYF(p, 'Vo15a'), valid('(G Pacer)', '''(if (and (not (G Said15b)) (Class|BPPacerSC|GetRunning (G Pacer)))
  (S Said15b true)
  %s)
(if (G Said15b)
  (CallFunction|SEnCue))''' % SAYF(p, 'Vo15b')))))
E['SEnCue'] = ''';; BreathCue de la demo (flow_dsl.py) con las voces V6: en los dos ultimos ciclos cambia los tiempos del pacer (ciclo largo
;; FinIn/FinHold/FinEx/FinEmpty; suspiro SighIn/SighEx); cada cambio de fase dice su voz (SEnCueSay); al terminar, V6_16i.
(fn SEnCue ()
  %s)
''' % valid('(G Pacer)', '''(if (Class|BPPacerSC|GetRunning (G Pacer))
  (bind ci (Class|BPPacerSC|GetCycleIndex (G Pacer)))
  (bind n (Class|BPPacerSC|GetCycles (G Pacer)))
  (if (and (== ci (- n 2)) (not (G SetF1)))
    (S SetF1 true)
    (Class|BPPacerSC|PacerSetTimes :self (G Pacer) :In (G FinIn) :H1 (G FinHold) :Ex (G FinEx) :H2 (G FinEmpty)))
  (if (and (== ci (- n 1)) (not (G SetF2)))
    (S SetF2 true)
    (Class|BPPacerSC|PacerSetTimes :self (G Pacer) :In (G SighIn) :H1 0.0 :Ex (G SighEx) :H2 0.0))
  (if (!= (Class|BPPacerSC|GetCurPhase (G Pacer)) (G LastPh))
    (S LastPh (Class|BPPacerSC|GetCurPhase (G Pacer)))
    (CallFunction|SEnCueSay))
  (else
    (if (and (G SetF2) (not (G SaidNat)))
      (S SaidNat true)
      %s)))''' % SAYF(p, 'Vo16i'))
E['SEnCueSay'] = ''';; BreathSay de la demo con las voces V6 (GUION §5 E7-E9): 0 inhala · 1 sostiene · 2 exhala · 3 sostiene vacio; una
;; retencion de 0 s no habla. El primer inhalar lo dice V6_15b.
(fn SEnCueSay ()
  (bind ci (Class|BPPacerSC|GetCycleIndex (G Pacer)))
  (bind n (Class|BPPacerSC|GetCycles (G Pacer)))
  (bind ph (G LastPh))
  (if (== ph 0)
    (if (== ci (- n 2))
      %(d)s
      (elif (== ci (- n 1))
        %(g)s
        (elif (>= ci 1)
          %(a)s)))
    (elif (== ph 2)
      (if (== ci (- n 2))
        %(e)s
        (elif (== ci (- n 1))
          %(h)s
          (else
            %(c)s)))
      (elif (and (== ph 1) (> (Class|BPPacerSC|GetHold1Time (G Pacer)) 0.05))
        %(b)s
        (elif (and (== ph 3) (> (Class|BPPacerSC|GetHold2Time (G Pacer)) 0.05))
          (if (== ci (- n 2))
            %(f)s
            (else
              %(b)s)))))))
''' % {k: SAYF(p, 'Vo16' + k) for k in 'abcdefgh'}
REPL['BP_StageEntering_V6_SC'] = ['StageIntro', 'SEnTick', 'SEnFind', 'SEnPrep', 'SEnPanelUp', 'SEnIntroMech', 'SEnBeginMech', 'SEnMech']
E['SEnTick'] = TICK(p)
E['SEnMech'] = '''(fn SEnMech ()
  (if (== (G Ph) 1)
    (CallFunction|SEnTut))
  (if (>= (G Ph) 2)
    (CallFunction|SEnVoices))
  %s)
''' % valid('(G BS)', '(if (and (>= (G Ph) 2) (Class|BPBreathStageSC|GetStageDone (G BS)))\n  (S StageDone true))')

# ================================================================================================= T22b · Recognizing
Rr, p, tag = CODES['BP_StageRecognizing_V6_SC'], 'SRe', 'StageRecognizing'
Rr['SReLoadP'] = loadp(p, SPEC['BP_StageRecognizing_V6_SC']['rows'])
Rr['SReFind'] = '''(fn SReFind ()
  (S Alma (Actor|GetActorOfClass "/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"))
  (S Tool (Actor|GetActorOfClass "/Game/SoulCharger/Shared/UserTool/BP_UserTool_SC.BP_UserTool_SC_C"))
  (S HM (Actor|GetActorOfClass "%s"))
  (S Scape (Actor|GetActorOfClass "%s")))
''' % (B1.C_HM, C_SCAPE)
Rr['SRePrep'] = B1.__dict__.get('_', None) or None
Rr['SRePrep'] = ''';; (T22b) como el minimo + tiempos; el latido dormido y la esfera bajo el agua
(fn SRePrep ()
  (CallFunction|SReLoadP)
  (S Helped false)
  (S Risen false)
  (S RiseAt -1.0)
  (S Said22 false)
  (S Said23 false)
  (S Said24 false)
  %s)
''' % valid('(G HM)', '''(Class|BPHeartManagerSC|SetAutoHand :self (G HM) :bAutoHand false)
(Class|BPHeartManagerSC|SetRightHand :self (G HM) :bRightHand (G RightUse))
(Class|BPHeartManagerSC|TourSleep (G HM))
(Class|BPHeartManagerSC|ScapeGo :self (G HM) :D 0.0)
(if (G AutoSim)
  (Class|BPHeartManagerSC|SetFakeBeat :self (G HM) :bFakeBeat true)
  (Class|BPHeartManagerSC|SetForceZone :self (G HM) :bForceZone true))''')
Rr['SRePanelUp'] = '''(fn SRePanelUp ()
  ;; maqueta 4 (torso + sensor en el corazon, aro que late); al cerrar, el aro sale hacia el mar (GiveTarget = BP_HeartScape_SC)
  %s)
''' % panel_up(p, give='Scape')
Rr['SReIntroMech'] = ''';; (T22b) GUION §6 R2-R3: el sensor rojizo y el latido YA corre en la instruccion (como en BDW: StageBegin + esfera abajo)
(fn SReIntroMech ()
  %s
  %s)
''' % (valid('(G Tool)', '(Class|BPUserToolSC|ShowMando :self (G Tool) :Right (G RightUse))\n(Class|BPUserToolSC|ToSensor :self (G Tool) :Color (G SensorColor))'), '')
Rr['SReIntroMech'] = '''(fn SReIntroMech ()
  ;; (T22b) GUION §6 R2-R3: el sensor rojizo y el latido YA corre en la instruccion (como en BDW: StageBegin + esfera abajo)
  %s)
''' % valid('(G HM)', '(Class|BPHeartManagerSC|StageBegin (G HM))\n(Class|BPHeartManagerSC|ScapeGo :self (G HM) :D 0.0)\n' + valid('(G Tool)', '(Class|BPUserToolSC|ShowMando :self (G Tool) :Right (G RightUse))\n(Class|BPUserToolSC|ToSensor :self (G Tool) :Color (G SensorColor))'))
Rr['SReInstr'] = ''';; el aro de la maqueta late con el latido real (SetLive con BeatEnv); ayuda V6_21h a Instr_AyudaA[1] sin zona; HeartPulses
;; pulsos -> ok y bInstrReady
(fn SReInstr ()
  %s)
''' % valid('(G HM)', '''(if (and (not (G Helped)) (and (not (Class|BPHeartManagerSC|GetHeartZone (G HM))) (and (>= (G PT) (AR InstrAyudaA 1)) %(free)s)))
  (S Helped true)
  %(s21h)s)
(bind be (Class|BPHeartManagerSC|GetBeatEnv (G HM)))
(if (and (not (G BeatHi)) (> be 0.6))
  (S BeatHi true)
  (S LocalBeats (+ (G LocalBeats) 1)))
(if (< be 0.3)
  (S BeatHi false))
(if (and (not (G InstrReady)) (>= (Math|Integer|Max(Integer) (Class|BPHeartManagerSC|GetBeatCount (G HM)) (G LocalBeats)) (G HeartPulses)))
  (S InstrReady true)
  (CallFunction|SReStepOk)
  %(pr)s)
(Utilities|IsValid (G Panel)
  (:"Is Valid"
    (%(P)sSetLive :self (G Panel) :R (+ (G LiveBase) (* (G LiveAmp) (Class|BPHeartManagerSC|GetBeatEnv (G HM)))))))''' % dict(P=PANEL, free=FREE, s21h=SAYF(p, 'Vo21h'), pr=PR(tag, 'tres pulsos: bInstrReady')))
Rr['SReBeginMech'] = ''';; (T22b) GUION §6 R4: se va el panel (el aro al mar) y el latido se pausa; StageIntro del manager (la esfera sube en su
;; EntryTime); RiseWait despues, StageBegin otra vez (vuelve el latido, BeatCount 0). Como HeartTick de la demo (fases 4-5).
(fn SReBeginMech ()
  (S RiseAt (G T))
  (S BeginT (G T))
  %s)
''' % valid('(G HM)', '(Class|BPHeartManagerSC|StageIntro (G HM))')
Rr['SReVoices'] = ''';; GUION §6 R5-R7: V6_22 con el primer pulso de la practica; V6_23 a Recog_Poema1A; V6_24 en la vuelta (OrbitAtBeat) y al menos
;; Recog_Poema2Min despues de V6_23
(fn SReVoices ()
  %s)
''' % valid('(G HM)', '''(bind bc (Class|BPHeartManagerSC|GetBeatCount (G HM)))
(if (and (not (G Said22)) (and (>= bc 1) %(free)s))
  (S Said22 true)
  %(s22)s)
(if (and (not (G Said23)) (and (>= (G T) (+ (G BeginT) (G RecogPoema1A))) %(free)s))
  (S Said23 true)
  (S Said23At (G T))
  %(s23)s)
(if (and (G Said23) (and (not (G Said24)) (and (>= bc (Class|BPHeartManagerSC|GetOrbitatBeat (G HM))) (and (>= (G T) (+ (G Said23At) (G RecogPoema2Min))) %(free)s))))
  (S Said24 true)
  %(s24)s)''' % dict(free=FREE, s22=SAYF(p, 'Vo22'), s23=SAYF(p, 'Vo23'), s24=SAYF(p, 'Vo24')))
Rr['SReTick'] = TICK(p)
Rr['SReMech'] = '''(fn SReMech ()
  (if (== (G Ph) 1)
    (CallFunction|SReInstr))
  (if (and (>= (G Ph) 2) (G Risen))
    (CallFunction|SReVoices))
  %s)
''' % valid('(G HM)', '''(if (and (>= (G Ph) 2) (and (not (G Risen)) (and (>= (G RiseAt) 0.0) (>= (G T) (+ (G RiseAt) (G RiseWait))))))
  (S Risen true)
  (S BeginT (G T))
  (Class|BPHeartManagerSC|StageBegin (G HM))
  %s)
(if (and (>= (G Ph) 2) (Class|BPHeartManagerSC|GetStageDone (G HM)))
  (S StageDone true))''' % PR(tag, 'la esfera arriba: vuelve el latido'))
REPL['BP_StageRecognizing_V6_SC'] = ['SReTick', 'SReFind', 'SRePrep', 'SRePanelUp', 'SReIntroMech', 'SReBeginMech', 'SReMech']

# ================================================================================================= T25b · Surrounding
Su, p, tag = CODES['BP_StageSurrounding_V6_SC'], 'SSu', 'StageSurrounding'
Su['SSuLoadP'] = loadp(p, SPEC['BP_StageSurrounding_V6_SC']['rows'])
Su['SSuPrep'] = ''';; (T25b) la mano elegida dibuja; tiempos del tutorial y del dibujo
(fn SSuPrep ()
  (CallFunction|SSuLoadP)
  (S WaitTB false)
  (S Step 0)
  (S DrawT0 -1.0)
  (S Poem1Ask -1.0)
  (S Poem2Ask -1.0)
  (S Helped false)
  (S Said55 false)
  (S Said56 false)
  (S Said57 false)
  (S Said58 false)
  (S EndAsked false)
  %s)
''' % valid('(G TB)', '(Class|BPTBDirectorNC|SetHandedness :self (G TB) :LeftHanded (not (G RightUse)))')
Su['StageIntro'] = ''';; (T25b) el tutorial de Inner Canvas en el panel (maqueta 7), con la tabla Surr_Tut (SSuTut)
(fn StageIntro ()
  (S Ph 1)
  (S PT 0.0)
  (S Step 0)
  (CallFunction|SSuPanelUp)
  %s)
''' % PR(tag, 'StageIntro (tutorial)')
Su['SSuPanelUp'] = '''(fn SSuPanelUp ()
  %s)
''' % panel_up(p)
Su['SSuTut'] = ''';; GUION §9 S2-S6: Surr_Tut[0] V6_51 · [1] V6_52 y la linea "Touch the palette to choose" · [2] V6_53 · [3] V6_54 y "Hold the
;; trigger and draw" · [4] bInstrReady (el director llama StageBegin: el panel se va y aparecen la paleta y el pincel)
(fn SSuTut ()
  (if (and (== (G Step) 0) (>= (G PT) (AR SurrTut 0)))
    (S Step 1)
    %(s51)s)
  (if (and (== (G Step) 1) (>= (G PT) (AR SurrTut 1)))
    (S Step 2)
    %(s52)s
    %(l1)s)
  (if (and (== (G Step) 2) (>= (G PT) (AR SurrTut 2)))
    (S Step 3)
    %(s53)s)
  (if (and (== (G Step) 3) (>= (G PT) (AR SurrTut 3)))
    (S Step 4)
    %(s54)s
    %(l2)s)
  (if (and (== (G Step) 4) (>= (G PT) (AR SurrTut 4)))
    (S Step 5)
    (S InstrReady true)
    %(pr)s))
''' % dict(s51=SAYF(p, 'VoInstr'), s52=SAYF(p, 'Vo52'), s53=SAYF(p, 'Vo53'), s54=SAYF(p, 'Vo54'),
           l1=valid('(G Panel)', '(%sPanelLine :self (G Panel) :LineKey (G LineChoose))' % PANEL).replace('\n', '\n    '),
           l2=valid('(G Panel)', '(%sPanelLine :self (G Panel) :LineKey (G LineDraw))' % PANEL).replace('\n', '\n    '),
           pr=PR(tag, 'fin del tutorial: bInstrReady'))
Su['SSuBeginMech'] = ''';; (T25b) como el minimo (StageIntro del dibujo; StageBegin cuando esta listo, SSuMech) + V6_55
(fn SSuBeginMech ()
  (S WaitTB true)
  (S BeginT (G T))
  (CallFunction|SSuSay :Clip (G Vo55))
  %s)
''' % valid('(G TB)', '(Class|BPTBDirectorNC|StageIntro (G TB))')
Su['SSuDraw'] = ''';; GUION §9 S6-S10: el reloj del dibujo arranca con el primer trazo (tinta > 0); V6_55h a Surr_AyudaA sin trazo; V6_56 a
;; Surr_Poema1A y V6_57 a Surr_Poema2A, sin hablarle encima a un trazo (espera hasta PoemWaitMax a que suelte el gatillo);
;; V6_58 Surr_AvisoAntes antes de Etapa_Tope[4]; a Etapa_Tope[4] desde el primer trazo, el guion pide el cierre (el director
;; pide igual a Etapa_Tope[4] desde StageBegin: gana el primero).
(fn SSuDraw ()
  %s)
''' % valid('(G TB)', '''(bind ink (Class|BPTBDirectorNC|GetInkUsed (G TB)))
(bind drw (Class|BPCTBToolNC|GetDrawing (Class|BPTBDirectorNC|GetTBTool (G TB))))
(if (and (< (G DrawT0) 0.0) (> ink 0.0))
  (S DrawT0 (G T)))
(if (and (not (G Helped)) (and (< (G DrawT0) 0.0) (and (>= (G T) (+ (G BeginT) (G SurrAyudaA))) %(free)s)))
  (S Helped true)
  %(s55h)s)
(if (>= (G DrawT0) 0.0)
  (bind t (- (G T) (G DrawT0)))
  (if (and (not (G Said56)) (>= t (G SurrPoema1A)))
    (if (< (G Poem1Ask) 0.0)
      (S Poem1Ask (G T)))
    (if (and %(free)s (or (not drw) (>= (G T) (+ (G Poem1Ask) (G PoemWaitMax)))))
      (S Said56 true)
      %(s56)s))
  (if (and (not (G Said57)) (>= t (G SurrPoema2A)))
    (if (< (G Poem2Ask) 0.0)
      (S Poem2Ask (G T)))
    (if (and %(free)s (or (not drw) (>= (G T) (+ (G Poem2Ask) (G PoemWaitMax)))))
      (S Said57 true)
      %(s57)s))
  (if (and (not (G Said58)) (and %(free)s (>= t (- (AR EtapaTope 4) (G SurrAvisoAntes)))))
    (S Said58 true)
    %(s58)s)
  (if (and (not (G EndAsked)) (>= t (AR EtapaTope 4)))
    (CallFunction|SSuAskEnd)))''' % dict(free=FREE, s55h=SAYF(p, 'Vo55h'), s56=SAYF(p, 'Vo56'), s57=SAYF(p, 'Vo57'), s58=SAYF(p, 'Vo58')))
Su['SSuAskEnd'] = ''';; GUION §9 S11: V6_59 y el dibujo se junta (TimeUp: guarda y presenta). Una sola vez (lo llaman el guion y el director)
(fn SSuAskEnd ()
  (if (not (G EndAsked))
    (S EndAsked true)
    %s
    %s))
''' % (SAYF(p, 'Vo59'), valid('(G TB)', '(if (G WaitTB)\n  (CallFunction|SSuStart))\n(Class|BPTBDirectorNC|StageRequestEnd (G TB))').replace('\n', '\n    '))
Su['SSuEndMech'] = '(fn SSuEndMech ()\n  ;; (T25b) el pedido del director pasa por SSuAskEnd (V6_59 + TimeUp, una vez)\n  (CallFunction|SSuAskEnd))\n'
Su['SSuTick'] = TICK(p)
Su['SSuMech'] = '''(fn SSuMech ()
  (if (== (G Ph) 1)
    (CallFunction|SSuTut))
  (if (and (>= (G Ph) 2) (not (G WaitTB)))
    (CallFunction|SSuDraw))
  %s)
''' % valid('(G TB)', '''(if (and (G WaitTB) (and (Class|BPTBDirectorNC|GetReady (G TB)) (not (Class|BPTBDirectorNC|GetIntroPending (G TB)))))
  (CallFunction|SSuStart))
(if (and (>= (G Ph) 2) (Class|BPTBDirectorNC|GetStageDone (G TB)))
  (S StageDone true))''')
REPL['BP_StageSurrounding_V6_SC'] = ['StageIntro', 'SSuTick', 'SSuPrep', 'SSuPanelUp', 'SSuBeginMech', 'SSuEndMech', 'SSuMech']

# ================================================================================================= T20b · Hall
H, p, tag = CODES['BP_StageHall_V6_SC'], 'SHa', 'StageHall'
H['SHaLoadP'] = loadp(p, SPEC['BP_StageHall_V6_SC']['rows'])
H['SHaPrep'] = ''';; (T20b) OBSERVA al BP_HallDirector_SC (no lo modifica); sus valores de instancia y voces van en niveles_b3.json
(fn SHaPrep ()
  (CallFunction|SHaLoadP)
  (S HandDone false)
  (S BornDone false)
  (S HudDone false)
  (S P1 false)
  (S P2 false)
  (S Help1 false)
  (S Help2 false)
  (S BlinkK -1)
  (S PulseAt -1.0)
  %s)
''' % PR(tag, 'observa el Hall')
H['SHaPanel1'] = '''(fn SHaPanel1 ()
  ;; GUION §4 H6: CHOOSE YOUR HAND, maqueta 1 (el mando toca la luz), "Touch the light with the hand you want to use"
  %s)
''' % panel_up(p, title='TitleHand', line='LineHand', demo='Demo1', steps='1')
H['SHaPanel2'] = '''(fn SHaPanel2 ()
  ;; GUION §4 H8: CHOOSE YOUR SOUL, maqueta 2 (apuntar y gatillar, con sus etiquetas Point / Pull the trigger)
  %s)
''' % panel_up(p, title='TitleSoul', line='LineSoul', demo='Demo2', steps='1')
H['SHaPanelOk'] = '''(fn SHaPanelOk ()
  ;; el gesto se hizo: borde y ok, y el panel se va (se destruye solo: bAutoDestroy del panel)
  %s)
''' % valid('(G Panel)', '(%sPanelStepOk (G Panel))\n(%sPanelClose :self (G Panel) :GiveOut false)' % (PANEL, PANEL))
H['SHaPulse'] = '''(fn SHaPulse ()
  ;; el pulso haptico de la mano que tomo la luz (SeqRig.Pulse, como Grab de la demo: un instante despues, para que el corte de
  ;; haptica del cuadro del agarre no se lo coma)
  (for r (Actor|GetAllActorsOfClass "%s")
    (if (== (Class|BPSeqRigSC|GetRightHanded r) (G RightUse))
      (S Rig r)))
  %s)
''' % (C_RIG, valid('(G Rig)', '(Class|BPSeqRigSC|Pulse :self (G Rig) :bRight (G RightUse))'))
H['SHaBlink'] = ''';; GUION §4 H10: en cada baldosa (pasos BlinkFrom..BlinkAll del director del Hall) parpadea su cavidad; en el ultimo, todas (5)
(fn SHaBlink ()
  %s)
''' % valid('(G Soul)', '(Class|BPSoulV6SC|Blink :self (G Soul) :Cav (select (>= (G BlinkK) (G BlinkAll)) 5 (- (G BlinkK) (G BlinkFrom))))')
H['SHaMech'] = ''';; (T20b) los pasos del director del Hall (modo 1). VERIFICAR los numeros con el tracker BP_HallDirector_SC: 12 sensor alcanzable
;; (panel 1) · >= 13 sensor tomado · 14 eleccion del alma (panel 2) · 16-22 baldosas (BlinkFrom 17 .. BlinkAll 22) · bHudBorn.
(fn SHaMech ()
  %s)
''' % valid('(G HD)', '''(bind m (Class|BPHallDirectorSC|GetMode (G HD)))
(bind st (Class|BPHallDirectorSC|GetStep (G HD)))
(if (and (== m 1) (and (>= st 12) (not (G P1))))
  (S P1 true)
  (S P1At (G T))
  (CallFunction|SHaPanel1))
(if (and (G P1) (and (not (G HandDone)) (and (not (G Help1)) (and (>= (G T) (+ (G P1At) (G HallAyudaA))) %(free)s))))
  (S Help1 true)
  %(s04h)s)
(if (and (== m 1) (and (>= st 13) (not (G HandDone))))
  (S HandDone true)
  (S PulseAt (G T))
  (CallFunction|SHaHand)
  (CallFunction|SHaPanelOk)
  (Audio|PlaySound2D (G SfxHand)))
(if (and (>= (G PulseAt) 0.0) (>= (G T) (+ (G PulseAt) 0.12)))
  (S PulseAt -1.0)
  (CallFunction|SHaPulse))
(if (and (== m 1) (and (>= st 14) (and (G HandDone) (not (G P2)))))
  (S P2 true)
  (S P2At (G T))
  (CallFunction|SHaPanel2))
(if (and (G P2) (and (not (G BornDone)) (and (not (G Help2)) (and (>= (G T) (+ (G P2At) (G HallAyudaA))) %(free)s))))
  (S Help2 true)
  %(s05h)s)
(if (and (>= (Class|BPHallDirectorSC|GetChosenSoul (G HD)) 0) (not (G BornDone)))
  (S BornDone true)
  (CallFunction|SHaBorn)
  (CallFunction|SHaPanelOk))
(if (and (== m 1) (and (>= st (G BlinkFrom)) (and (<= st (G BlinkAll)) (!= st (G BlinkK)))))
  (S BlinkK st)
  (CallFunction|SHaBlink))
(if (and (Class|BPHallDirectorSC|GetHudBorn (G HD)) (not (G HudDone)))
  (S HudDone true)
  (CallFunction|SHaGoHud))''' % dict(free=FREE, s04h=SAYF(p, 'Vo04h'), s05h=SAYF(p, 'Vo05h')))
REPL['BP_StageHall_V6_SC'] = ['SHaPrep', 'SHaMech']
# la pista "Touch the bell and hold" (h_bell, paso 6) queda pendiente: no es un panel (sin marco) y el panel de T13 no tiene un
# modo "solo pista".

# funciones chicas que faltaban (StepOk de Entering y Recognizing)
for bp, pp in (('BP_StageEntering_V6_SC', 'SEn'), ('BP_StageRecognizing_V6_SC', 'SRe')):
    CODES[bp][pp + 'StepOk'] = '(fn %sStepOk ()\n  %s)\n' % (pp, valid('(G Panel)', '(%sPanelStepOk (G Panel))' % PANEL))
    SPEC[bp]['funcs'].append(pp + 'StepOk')

if __name__ == '__main__':
    strip = lambda c: '\n'.join(l for l in c.splitlines() if not l.strip().startswith(';;')) + '\n'
    b1f = {b['name']: set(f[0] for f in b['funcs']) for b in B1.BPS}
    paths = {b['name']: b['path'] for b in B1.BPS}
    out, specs = [], []
    for bp, codes in CODES.items():
        codes = {k: expand(c, bp) for k, c in codes.items() if c}
        for k, c in codes.items():
            body = strip(c)
            assert body.count('(') == body.count(')'), '%s.%s parentesis' % (bp, k)
            assert body.startswith('(fn %s ' % k), '%s.%s' % (bp, k)
            assert k in b1f[bp] or k in SPEC[bp]['funcs'], '%s.%s sin estructura' % (bp, k)
        for r in REPL[bp]:
            assert r in codes and r in b1f[bp], '%s: reemplazo %s' % (bp, r)
        d = os.path.join(HERE, 'dsl', bp)
        os.makedirs(d, exist_ok=True)
        for k, c in codes.items():
            open(os.path.join(d, k + '.dsl'), 'w', encoding='utf-8').write(c)
        out.append({'bp': paths[bp] + '.' + bp, 'order': sorted(codes), 'codes': {k: strip(codes[k]) for k in sorted(codes)}})
        specs.append(dict(name=bp, path=paths[bp], create=False, vars=SPEC[bp]['vars'], funcs=[[f, []] for f in SPEC[bp]['funcs']], comps=[], cdo=SPEC[bp]['cdo']))
    json.dump({'bps': specs}, open(os.path.join(HERE, 'spec_b3e.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'bps': out}, open(os.path.join(HERE, 'b3e_dsl.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    rp = json.load(open(os.path.join(HERE, 'reemplazos_b1.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, 'reemplazos_b1.json')) else {'reemplaza_de_b1': {}}
    rp['reemplaza_de_b1'].update(REPL)
    json.dump(rp, open(os.path.join(HERE, 'reemplazos_b1.json'), 'w', encoding='utf-8'), indent=1)
    print('b3e:', ', '.join('%s %d' % (o['bp'].split('.')[-1], len(o['order'])) for o in out))
