# b1_dsl.py (2026-11-21, pista paralela de la noche V6) - los grafos de los seis guiones minimos de la Fase B1 (T20a-T25a).
#   python spec_b1.py && python b1_dsl.py  ->  dsl/<BP>/<Funcion>.dsl + b1_dsl.json  (lo lee ../t14/build_obrav6.py, modo grafos)
# Forma comun del guion minimo (PLAN, Fase B1): StagePrepare (mano, valores, ocultar) · StageIntro (abre el panel con el titulo
# y UNA linea, dice la voz de instruccion) · bInstrReady · StageBegin (arranca la mecanica por su contrato) · StageRequestEnd ·
# bStageDone (el de la mecanica, con cerrojo) · StageOutro.
# DESVIO DEL PLAN, a proposito: el plan dice "a los 8 s pone bInstrReady". Aca bInstrReady se pone al TERMINAR la voz de
# instruccion (VoInstr): 8 s seria un tiempo narrativo escrito como numero (regla 12); la voz es lo unico que marca su duracion.
# El director ademas corta en Instr_Tope[K].
# Nombres de las funciones de las mecanicas: sacados de fuentes que compilaron (Demo2/flow_dsl.py, InnerCanvas/ic_flow2_dsl.py,
# MindVersions/mind_src.dsl, AttractWorlds/aw_src.dsl) y de los trackers; lo que no se pudo confirmar va con ;; VERIFICAR.
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spec_b1 as SP

CAT = {}
for b in SP.BPS:
    for n, t, c, ed, arr in b['vars']:
        CAT[(b['name'], n[1:] if (n.startswith('b') and n[1:2].isupper()) else n)] = c

CAM = '(Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))'
ZERO = '(Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0)'
APP = lambda a, b: '(Utilities|String|Append %s %s)' % (a, b)


def mk(bp):
    def G(n):
        k = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
        c = CAT.get((bp, k))
        if c is None:
            raise SystemExit('variable desconocida: %s (%s)' % (n, bp))
        return '(Variables|%s|Get%s)' % (c, k)

    def S(n, val):
        k = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
        c = CAT.get((bp, k))
        if c is None:
            raise SystemExit('variable desconocida: %s (%s)' % (n, bp))
        return '(Variables|%s|Set%s %s)' % (c, k, val)
    tag = bp.replace('BP_', '').replace('_V6_SC', '')
    P = lambda s: '(Development|PrintString "V6 %s: %s" :bPrintToScreen false)' % (tag, s)
    return G, S, P


def valid(x, body, bad=None):
    s = '(Utilities|IsValid %s\n    (:"Is Valid"\n      %s)' % (x, body.replace('\n', '\n      '))
    if bad:
        s += '\n    (:"Is Not Valid"\n      %s)' % bad.replace('\n', '\n      ')
    return s + ')'


def common(b):
    bp, p = b['name'], b['prefix']
    G, S, P = mk(bp)
    C = {}
    C['StagePrepare'] = '''(fn StagePrepare (bRight bAuto)
  ;; recien cargada la celda y bajo el velo: mano, modo automatico, referencias y lo que la mecanica necesita antes de verse
  %s
  %s
  %s
  %s
  %s
  %s
  %s
  %s
  %s
  (CallFunction|%sFind)
  (CallFunction|%sPrep)
  %s)
''' % (S('bRightUse', 'bRight'), S('bAutoSim', 'bAuto'), S('bInstrReady', 'false'), S('bStageDone', 'false'), S('Ph', '0'),
       S('PT', '0.0'), S('T', '0.0'), S('bSaid', 'false'), S('bHandsOn', 'false'), p, p, P('StagePrepare'))
    C['StageIntro'] = '''(fn StageIntro ()
  ;; instrucciones: el panel con el titulo y una linea, la voz de instruccion; bInstrReady al terminar la voz (StageTick)
  %s
  %s
  (CallFunction|%sPanelUp)
  (CallFunction|%sSay :Clip %s)
  (CallFunction|%sIntroMech)
  %s)
''' % (S('Ph', '1'), S('PT', '0.0'), p, p, G('VoInstr'), p, P('StageIntro'))
    C['StageBegin'] = '''(fn StageBegin ()
  ;; practica: se va el panel y arranca la mecanica por su contrato
  %s
  %s
  %s
  (CallFunction|%sPanelDown)
  (CallFunction|%sBeginMech)
  %s)
''' % (S('Ph', '2'), S('PT', '0.0'), S('bInstrReady', 'true'), p, p, P('StageBegin'))
    C['StageRequestEnd'] = '''(fn StageRequestEnd ()
  ;; le pide a la mecanica que cierre por su camino (siempre termina en bStageDone: lo garantiza cada mecanica; el director
  ;; ademas tiene el tope Corte_Espera)
  (if (< %s 3)
    %s)
  (CallFunction|%sEndMech)
  %s)
''' % (G('Ph'), S('Ph', '3'), p, P('StageRequestEnd'))
    C['StageOutro'] = '''(fn StageOutro ()
  ;; las herramientas dejan las manos (los Res* para los resultados: Fase B3 / T27)
  %s
  (CallFunction|%sOutroMech)
  (CallFunction|%sHandsBack)
  %s)
''' % (S('Ph', '5'), p, p, P('StageOutro'))
    C[p + 'Tick'] = '''(fn %(p)sTick (Dt)
  %(t)s
  %(pt)s
  (if (and (== %(ph)s 1) (and %(said)s (and (not %(ir)s) (>= %(T)s %(ve)s))))
    %(ir1)s
    %(pr)s)
  (CallFunction|%(p)sMech))
''' % dict(p=p, t=S('T', '(+ %s Dt)' % G('T')), pt=S('PT', '(+ %s Dt)' % G('PT')), ph=G('Ph'), said=G('bSaid'), ir=G('bInstrReady'),
           T=G('T'), ve=G('VoEndT'), ir1=S('bInstrReady', 'true'), pr=P('bInstrReady (termino la voz de instruccion)'))
    C[p + 'Say'] = '''(fn %(p)sSay (Clip)
  ;; voz de instruccion o intermedia, por Alma (SayClip). VoEndT = T + duracion del clip.
  %(e0)s
  %(s1)s
  %(v)s)
''' % dict(p=p, e0=S('VoEndT', G('T')), s1=S('bSaid', 'true'),
           v=valid('Clip', '%s\n(CallFunction|%sSayAlma :Clip Clip)' % (S('VoEndT', '(+ %s (Class|SoundBase|GetDuration Clip))' % G('T')), p),
                   P('ATENCION - voz vacia')))
    C[p + 'SayAlma'] = '''(fn %s (Clip)
  %s)
''' % (p + 'SayAlma', valid(G('Alma'), '(Class|BPAlmaSC|SayClip :self %s :Clip Clip)' % G('Alma'), '(Audio|PlaySound2D Clip)'))
    C[p + 'PanelUp'] = '''(fn %(p)sPanelUp ()
  ;; el panel se SPAWNEA al abrir (PLAN §1.6: evita los componentes vacios de una instancia colocada) y se orienta solo con el
  ;; yaw de v6_start. VERIFICAR: API de BP_InstrPanel_V6_SC (T13, todavia sin construir): PanelOpen(TitleKey, Steps) y
  ;; PanelLine(LineKey); tipos de TitleKey/LineKey (Name aca) y de Steps (int). Las claves llegan CABLEADAS desde variables
  ;; de instancia (un literal a una funcion de BP se pierde, dsl.md §4).
  %(sp)s
  %(v)s)
''' % dict(p=p, sp=S('Panel', '(Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform :Location %s) "AlwaysSpawn")' % (SP.C_PANEL, CAM)),
           v=valid(G('Panel'), '(Class|BPInstrPanelV6SC|PanelOpen :self %s :TitleKey %s :Steps %s)\n(Class|BPInstrPanelV6SC|PanelLine :self %s :LineKey %s)'
                   % (G('Panel'), G('TitleKey'), G('Steps'), G('Panel'), G('LineKey'))))
    C[p + 'PanelDown'] = '''(fn %(p)sPanelDown ()
  ;; VERIFICAR: PanelClose(bGiveOut) tiene que destruir el actor al terminar su salida (SetLifeSpan en el panel, T13);
  ;; si no lo hace, agregar aca un DestroyActor diferido.
  %(v)s)
''' % dict(p=p, v=valid(G('Panel'), '(Class|BPInstrPanelV6SC|PanelClose :self %s :GiveOut %s)' % (G('Panel'), G('bGiveOut'))))
    C[p + 'HandsBack'] = '''(fn %(p)sHandsBack ()
  ;; vuelven las manos del pawn (HandsBack de Demo2/flow_dsl.py)
  (if (not %(ho)s)
    %(ho1)s
    %(v)s))
''' % dict(p=p, ho=G('bHandsOn'), ho1=S('bHandsOn', 'true'),
           v=valid('(Game|GetPlayerPawn 0)', '(for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")\n  (Rendering|SetVisibility _c true true)\n  (Development|SetHiddeninGame _c false true))\n' + P('vuelven las manos')))
    return C, G, S, P


def find_body(G, S, extra):
    return '\n  '.join([S('Alma', '(Actor|GetActorOfClass "%s")' % SP.C_ALMA), S('Tool', '(Actor|GetActorOfClass "%s")' % SP.C_TOOL)] + extra)


def build():
    allc = {}
    for b in SP.BPS:
        bp, p = b['name'], b['prefix']
        C, G, S, P = common(b)
        tool_on = valid(G('Tool'), '(Class|BPUserToolSC|ShowMando :self %s :Right %s)\n(Class|BPUserToolSC|ToSensor :self %s :Color %s)'
                        % (G('Tool'), G('bRightUse'), G('Tool'), G('SensorColor'))) if (bp, 'SensorColor') in CAT else ''
        noop = lambda n, why: '(fn %s ()\n  ;; %s\n  %s)\n' % (n, why, P(n + ' (nada en el minimo)'))

        if p == 'SHa':
            # ---------------------------------------------------------------- T20a · Hall minimo
            C['SHaFind'] = '(fn SHaFind ()\n  %s)\n' % find_body(G, S, [S('HD', '(Actor|GetActorOfClass "%s")' % SP.C_HALL),
                                                                     S('Soul', '(Actor|GetActorOfClass "%s")' % SP.C_SOUL)])
            C['SHaPrep'] = '''(fn SHaPrep ()
  ;; el guion del Hall OBSERVA al BP_HallDirector_SC de la celda (no lo modifica). El director V6 maneja HallIntro/bHallDone.
  ;; Las voces V6 del Hall se cambian en la INSTANCIA del director del Hall (T20b), no aca.
  %s
  %s
  %s
  %s)
''' % (S('bHandDone', 'false'), S('bBornDone', 'false'), S('bHudDone', 'false'), P('observa el Hall'))
            C['SHaIntroMech'] = noop('SHaIntroMech', 'el Hall no usa StageIntro (sin paneles en el minimo; panel 1 y 2 en T20b)')
            C['SHaBeginMech'] = noop('SHaBeginMech', 'el Hall no usa StageBegin')
            C['SHaEndMech'] = noop('SHaEndMech', 'el Hall no usa StageRequestEnd')
            C['SHaOutroMech'] = noop('SHaOutroMech', 'el Hall no usa StageOutro')
            C['SHaMech'] = '''(fn SHaMech ()
  ;; mano elegida (paso >= 13 del modo 1: el sensor ya se tomo, VERIFICAR el numero de paso) -> SHaHand; alma elegida
  ;; (ChosenSoul >= 0) -> SHaBorn; nace el HUD (bHudBorn) -> SHaGoHud. Cada uno una vez.
  %s)
''' % valid(G('HD'), '''(bind _m (Class|BPHallDirectorSC|GetMode %(hd)s))
(bind _st (Class|BPHallDirectorSC|GetStep %(hd)s))
(if (and (== _m 1) (and (>= _st 13) (not %(hdn)s)))
  %(hdn1)s
  (CallFunction|SHaHand))
(if (and (>= (Class|BPHallDirectorSC|GetChosenSoul %(hd)s) 0) (not %(bd)s))
  %(bd1)s
  (CallFunction|SHaBorn))
(if (and (Class|BPHallDirectorSC|GetHudBorn %(hd)s) (not %(hu)s))
  %(hu1)s
  (CallFunction|SHaGoHud))''' % dict(hd=G('HD'), hdn=G('bHandDone'), hdn1=S('bHandDone', 'true'), bd=G('bBornDone'), bd1=S('bBornDone', 'true'),
                                    hu=G('bHudDone'), hu1=S('bHudDone', 'true')))
            C['SHaHand'] = '''(fn SHaHand ()
  ;; la mano elegida: el mando de esa mano pasa a ser el sensor (UserTool.ShowMando + ToSensor, como Grab de la demo) y se
  ;; oculta el sensor del Hall que quedo en la mano (tag hall_sensor, como HandsTick de la Obra). T20b agrega SeqRig.Pulse
  ;; 0,12 s despues y SFX_V6_HandChosen.
  %(r)s
  (for _a (Actor|GetAllActorswithTag %(tag)s)
    (Rendering|SetActorHiddenInGame _a true))
  %(v)s)
''' % dict(r=S('bRightUse', '(Class|BPHallDirectorSC|GetRightHanded %s)' % G('HD')), tag=G('SensorTag'),
           v=valid(G('Tool'), '(Class|BPUserToolSC|ShowMando :self %s :Right %s)\n(Class|BPUserToolSC|ToSensor :self %s :Color %s)\n%s'
                   % (G('Tool'), G('bRightUse'), G('Tool'), G('SensorColor'), P('mano elegida: el mando es el sensor'))))
            C['SHaBorn'] = '''(fn SHaBorn ()
  ;; el alma elegida -> Soul.Born(elegida). VERIFICAR: firma de BP_SoulV6_SC.Born (T12; plan §1.5 Born(Chosen)) y el getter
  ;; GetSouls del director del Hall (lo usa ApplySoulLook de la Obra, cosechado).
  (bind _ss (Class|BPHallDirectorSC|GetSouls %(hd)s))
  (bind _i (Class|BPHallDirectorSC|GetChosenSoul %(hd)s))
  (if (< _i (Utilities|Array|Length _ss))
    %(v)s))
''' % dict(hd=G('HD'), v=valid(G('Soul'), '(Class|BPSoulV6SC|Born :self %s :Chosen (Utilities|Array|Get(acopy) _ss _i))\n%s' % (G('Soul'), P('nace el alma')),
                              P('ATENCION - sin BP_SoulV6_SC: el alma no nace')).replace('\n', '\n  '))
            C['SHaGoHud'] = '''(fn SHaGoHud ()
  ;; nace el HUD -> el alma vuela a su lugar en el HUD (Soul.GoHud). VERIFICAR la firma (T12).
  %s)
''' % valid(G('Soul'), '(Class|BPSoulV6SC|GoHud %s)\n%s' % (G('Soul'), P('el alma va al HUD')))

        elif p == 'SEn':
            # ---------------------------------------------------------------- T21a · Entering minimo (BP_BreathStage_SC)
            C['SEnFind'] = '(fn SEnFind ()\n  %s)\n' % find_body(G, S, [S('BS', '(Actor|GetActorOfClass "%s")' % SP.C_BSTAGE),
                                                                     S('BRig', '(Actor|GetActorOfClass "%s")' % SP.C_BRIG)])
            C['SEnPrep'] = '''(fn SEnPrep ()
  ;; bajo el velo: metaball y pacer ocultos hasta la practica (FBoot de la demo), la vida del valle (StageEnv) y la mano del
  ;; rig. bAuto: VERIFICAR que BP_BreathRig_SC tenga bFakeBreath (respiracion falsa); si no, quitar esa linea: el pacer de la
  ;; etapa corre y cierra solo aunque nadie respire.
  (CallFunction|SEnHideMech)
  %s)
''' % valid(G('BS'), '(Class|BPBreathStageSC|StageEnv %s)\n%s' % (G('BS'), valid(G('BRig'), '(Class|BPBreathRigSC|SetHandedness :self %s :bRightSide %s)\n(Class|BPBreathRigSC|SetFakeBreath :self %s :bFakeBreath %s)'
                                                                                  % (G('BRig'), G('bRightUse'), G('BRig'), G('bAutoSim')))))
            C['SEnHideMech'] = '''(fn SEnHideMech ()
  (bind _b (Actor|GetActorOfClass "%(blob)s"))
  (bind _p (Actor|GetActorOfClass "%(pacer)s"))
  %(v)s)
''' % dict(blob=SP.C_BLOB, pacer=SP.C_PACER, v=valid('_b', '(Rendering|SetActorHiddenInGame _b true)\n' + valid('_p', '(Rendering|SetActorHiddenInGame _p true)')))
            C['SEnShowMech'] = C['SEnHideMech'].replace('SEnHideMech', 'SEnShowMech').replace(' true)', ' false)')
            C['SEnIntroMech'] = '''(fn SEnIntroMech ()
  ;; el mando de la mano elegida es el sensor (ya lo es desde el Hall: idempotente)
  %s)
''' % tool_on
            C['SEnBeginMech'] = '''(fn SEnBeginMech ()
  ;; la esfera y el pacer aparecen; StageIntro (metaball + ToSensor) y StageBegin (rig activo, exploracion, cuenta, pacer)
  ;; seguidos: el ">= 10" de StageTool cubre el Begin temprano (tracker de BP_BreathStage_SC, 2026-09-30).
  ;; VERIFICAR: las voces internas de la etapa (ClipInstr/Explore/Help/Ready, CountSound, HoldSound/ExhaleSound, bCycleVO) en
  ;; la instancia de V6_Entering (copia de L_Demo_Breath): si son las VO_* de la Obra, suenan encima de V6_11.
  (CallFunction|SEnShowMech)
  %s)
''' % valid(G('BS'), '(Class|BPBreathStageSC|StageIntro %s)\n(Class|BPBreathStageSC|StageBegin %s)' % (G('BS'), G('BS')))
            C['SEnEndMech'] = '(fn SEnEndMech ()\n  %s)\n' % valid(G('BS'), '(Class|BPBreathStageSC|StageRequestEnd %s)' % G('BS'))
            C['SEnOutroMech'] = '''(fn SEnOutroMech ()
  ;; la etapa cierra su metaball; el sensor deja la mano (Release, como la demo)
  ;; (dos IsValid seguidos no se pueden: el segundo va en las dos ramas del primero)
  %s)
''' % valid(G('BS'), '(Class|BPBreathStageSC|StageOutro %s)\n%s' % (G('BS'), valid(G('Tool'), '(Class|BPUserToolSC|Release %s)' % G('Tool'))),
            valid(G('Tool'), '(Class|BPUserToolSC|Release %s)' % G('Tool')))
            C['SEnMech'] = '''(fn SEnMech ()
  %s)
''' % valid(G('BS'), '(if (and (>= %s 2) (Class|BPBreathStageSC|GetStageDone %s))\n  %s)' % (G('Ph'), G('BS'), S('bStageDone', 'true')))

        elif p == 'SRe':
            # ---------------------------------------------------------------- T22a · Recognizing minimo (BP_HeartManager_SC)
            C['SReFind'] = '(fn SReFind ()\n  %s)\n' % find_body(G, S, [S('HM', '(Actor|GetActorOfClass "%s")' % SP.C_HM)])
            C['SRePrep'] = '''(fn SRePrep ()
  ;; mano fija (SetAutoHand false + SetRightHand), latido dormido y esfera bajo el agua hasta la practica (HeartTick de la
  ;; demo, fase 0). bAuto: VERIFICAR los nombres bFakeBeat y bForceZone del manager (tracker: E-Prueba y respaldo).
  ;; Sin bAuto el latido de respaldo entra solo a los BackupAfter (30 s) sin mano en el pecho.
  %s)
''' % valid(G('HM'), '''(Class|BPHeartManagerSC|SetAutoHand :self %(hm)s :bAutoHand false)
(Class|BPHeartManagerSC|SetRightHand :self %(hm)s :bRightHand %(r)s)
(Class|BPHeartManagerSC|TourSleep %(hm)s)
(Class|BPHeartManagerSC|ScapeGo :self %(hm)s :D 0.0)
(if %(a)s
  (Class|BPHeartManagerSC|SetFakeBeat :self %(hm)s :bFakeBeat true)
  (Class|BPHeartManagerSC|SetForceZone :self %(hm)s :bForceZone true))''' % dict(hm=G('HM'), r=G('bRightUse'), a=G('bAutoSim')))
            C['SReIntroMech'] = '(fn SReIntroMech ()\n  ;; el mando de la mano elegida es el sensor, rojizo\n  %s)\n' % tool_on
            C['SReBeginMech'] = '''(fn SReBeginMech ()
  ;; StageIntro (la esfera brota: ScapeGo(1) + SensorTint) y StageBegin (TourWake: el latido arranca con la mano en el pecho)
  %s)
''' % valid(G('HM'), '(Class|BPHeartManagerSC|StageIntro %s)\n(Class|BPHeartManagerSC|StageBegin %s)' % (G('HM'), G('HM')))
            C['SReEndMech'] = '(fn SReEndMech ()\n  %s)\n' % valid(G('HM'), '(Class|BPHeartManagerSC|StageRequestEnd %s)' % G('HM'))
            C['SReOutroMech'] = '''(fn SReOutroMech ()
  ;; StageOutro del manager: TourSleep, la esfera se hunde y SensorRelease (UserTool.Release)
  %s)
''' % valid(G('HM'), '(Class|BPHeartManagerSC|StageOutro %s)' % G('HM'))
            C['SReMech'] = '(fn SReMech ()\n  %s)\n' % valid(G('HM'), '(if (and (>= %s 2) (Class|BPHeartManagerSC|GetStageDone %s))\n  %s)'
                                                           % (G('Ph'), G('HM'), S('bStageDone', 'true')))

        elif p == 'SLo':
            # ---------------------------------------------------------------- T23a · Loving minimo (BP_MindDirector_SC, Mode 1)
            C['SLoFind'] = '(fn SLoFind ()\n  %s)\n' % find_body(G, S, [S('MD', '(Actor|GetActorOfClass "%s")' % SP.C_MD)])
            C['SLoPrep'] = '''(fn SLoPrep ()
  ;; BP_MindDirector_SC Mode 1 de la copia, sin tocar su grafo. El plan dice "arranca solo al cargar": aca, si todavia esta en
  ;; su fase 0 (espera StartDelay, 2 s), se lo RETIENE con StartDelay = HoldDelay y StageBegin lo suelta. Si ya arranco, sigue
  ;; como el plan. (Valor de instancia de runtime, no del asset: el nivel no cambia.) bAuto: EEGIn 1 = calma forzada
  ;; (la entrada para el sensor; bDebugAuto no sirve: se lee antes del Play, gotcha 628).
  %s)
''' % valid(G('MD'), '''(if (== (Class|BPMindDirectorSC|GetPhase %(md)s) 0)
  (Class|BPMindDirectorSC|SetStartDelay :self %(md)s :StartDelay %(hold)s))
(if %(a)s
  (Class|BPMindDirectorSC|SetEEGIn :self %(md)s :EEGIn 1.0))''' % dict(md=G('MD'), hold=G('HoldDelay'), a=G('bAutoSim')))
            C['SLoIntroMech'] = noop('SLoIntroMech', 'panel solo narrativo')
            C['SLoBeginMech'] = '''(fn SLoBeginMech ()
  ;; suelta la retencion: la etapa arranca en el cuadro siguiente (Clock >= StartDelay)
  %s)
''' % valid(G('MD'), '(if (== (Class|BPMindDirectorSC|GetPhase %(md)s) 0)\n  (Class|BPMindDirectorSC|SetStartDelay :self %(md)s :StartDelay (Class|BPMindDirectorSC|GetClock %(md)s)))' % dict(md=G('MD')))
            C['SLoEndMech'] = '''(fn SLoEndMech ()
  ;; el pedido de cierre: fase 1 -> StageTime = PhaseT (pasa a su cierre, EndHold, bStageDone); fase 0 -> arranca y cierra ya
  %s)
''' % valid(G('MD'), '''(if (== (Class|BPMindDirectorSC|GetPhase %(md)s) 1)
  (Class|BPMindDirectorSC|SetStageTime :self %(md)s :StageTime (Class|BPMindDirectorSC|GetPhaseT %(md)s))
  (elif (== (Class|BPMindDirectorSC|GetPhase %(md)s) 0)
    (Class|BPMindDirectorSC|SetStartDelay :self %(md)s :StartDelay (Class|BPMindDirectorSC|GetClock %(md)s))
    (Class|BPMindDirectorSC|SetStageTime :self %(md)s :StageTime 0.0)))''' % dict(md=G('MD')))
            C['SLoOutroMech'] = noop('SLoOutroMech', 'nada que soltar (las manos vuelven en HandsBack)')
            C['SLoMech'] = '(fn SLoMech ()\n  %s)\n' % valid(G('MD'), '(if (and (>= %s 2) (Class|BPMindDirectorSC|GetStageDone %s))\n  %s)'
                                                           % (G('Ph'), G('MD'), S('bStageDone', 'true')))

        elif p == 'SAt':
            # ---------------------------------------------------------------- T24a · Attracting minimo (BP_AttractWorld_SC)
            C['SAtFind'] = '(fn SAtFind ()\n  %s\n  %s)\n' % (find_body(G, S, [S('AW', '(Actor|GetActorOfClass "%s")' % SP.C_AW)]),
                                                           valid(G('AW'), S('Hang', '(Class|BPAttractWorldSC|GetHarp %s)' % G('AW'))))
            C['SAtPrep'] = '''(fn SAtPrep ()
  ;; el hang nace oculto y SIN TICK hasta las instrucciones (si tickea, monta los mandos y esconde las manos). PrimaryActorTick
  ;; no se escribe por MCP (gotcha 635): lo hace SAtHold cada cuadro mientras bHangHold. StartDelay ya esta en 99999 en la
  ;; instancia de V6_Attracting (T10).
  %s
  %s)
''' % (S('bHangHold', 'true'), S('bPrereq', 'false'))
            C['SAtHold'] = '''(fn SAtHold ()
  %s)
''' % valid(G('Hang'), '''(if (not %(pq)s)
  %(pq1)s
  (Actor|Tick|AddTickPrerequisiteActor :self %(h)s :PrerequisiteActor self))
(Actor|Tick|SetActorTickEnabled :self %(h)s :bEnabled false)
(Rendering|SetActorHiddenInGame %(h)s true)''' % dict(pq=G('bPrereq'), pq1=S('bPrereq', 'true'), h=G('Hang')))
            C['SAtIntroMech'] = '''(fn SAtIntroMech ()
  ;; el hang aparece y tickea (monta los dos mandos: MountQCtrl/CtrlTick de BP_Harp_SC). La subida desde -90 cm y las 3 notas
  ;; para bInstrReady son de T24b.
  %(h0)s
  %(v)s)
''' % dict(h0=S('bHangHold', 'false'), v=valid(G('Hang'), '(Rendering|SetActorHiddenInGame %s false)\n(Actor|Tick|SetActorTickEnabled :self %s :bEnabled true)' % (G('Hang'), G('Hang'))))
            C['SAtBeginMech'] = '''(fn SAtBeginMech ()
  ;; StartDelay 0: AwPhase pasa a la fase 1 (entra el bordon). bAuto: bDebugNotes (el mundo toca notas solo).
  %s)
''' % valid(G('AW'), '(Class|BPAttractWorldSC|SetStartDelay :self %(aw)s :StartDelay 0.0)\n(if %(a)s\n  (Class|BPAttractWorldSC|SetDebugNotes :self %(aw)s :bDebugNotes true))' % dict(aw=G('AW'), a=G('bAutoSim')))
            C['SAtEndMech'] = '''(fn SAtEndMech ()
  ;; el pedido: fase 1 -> StageTime = PhaseT (entra la coda de EndHold 36 s <= Corte_Espera 45); fase 0 -> arranca y cierra ya
  %s)
''' % valid(G('AW'), '''(if (== (Class|BPAttractWorldSC|GetPhase %(aw)s) 1)
  (Class|BPAttractWorldSC|SetStageTime :self %(aw)s :StageTime (Class|BPAttractWorldSC|GetPhaseT %(aw)s))
  (elif (== (Class|BPAttractWorldSC|GetPhase %(aw)s) 0)
    (Class|BPAttractWorldSC|SetStartDelay :self %(aw)s :StartDelay 0.0)
    (Class|BPAttractWorldSC|SetStageTime :self %(aw)s :StageTime 0.0)))''' % dict(aw=G('AW')))
            C['SAtOutroMech'] = '''(fn SAtOutroMech ()
  ;; sin BP_Harp_SC.Release todavia (T24b): el hang deja de tickear y se oculta, y se ocultan los mandos montados
  (CallFunction|SAtHideCtrls)
  %s)
''' % valid(G('Hang'), '(Actor|Tick|SetActorTickEnabled :self %s :bEnabled false)\n(Rendering|SetActorHiddenInGame %s true)' % (G('Hang'), G('Hang')))
            C['SAtHideCtrls'] = '''(fn SAtHideCtrls ()
  ;; los BP_QuestCtrl_SC que el hang monto en los grips quedan colgados del pawn (spawneados: sobreviven a la celda).
  ;; Provisorio hasta Release (T24b): se OCULTAN (no se destruyen) los que cuelgan del pawn.
  ;; VERIFICAR NODO: Actor|GetAttachParentActor no aparece en las fuentes que compilaron (GetAttachParent si, para
  ;; componentes). Si no existe, comparar (Transformation|GetAttachParent (raiz del mando)) con los grips del pawn, o esperar
  ;; a Release.
  (for _q (Actor|GetAllActorsOfClass "%s")
    (if (== (Actor|GetAttachParentActor _q) (Game|GetPlayerPawn 0))
      (Rendering|SetActorHiddenInGame _q true)))
  %s)
''' % (SP.C_QCTRL, P('se ocultan los mandos del hang'))
            C['SAtMech'] = '''(fn SAtMech ()
  (if %(hh)s
    (CallFunction|SAtHold))
  %(v)s)
''' % dict(hh=G('bHangHold'), v=valid(G('AW'), '(if (and (>= %s 2) (Class|BPAttractWorldSC|GetStageDone %s))\n  %s)' % (G('Ph'), G('AW'), S('bStageDone', 'true'))))

        elif p == 'SSu':
            # ---------------------------------------------------------------- T25a · Surrounding minimo (BP_TBDirector_NC)
            C['SSuFind'] = '(fn SSuFind ()\n  %s)\n' % find_body(G, S, [S('TB', '(Actor|GetActorOfClass "%s")' % SP.C_TB)])
            C['SSuPrep'] = '''(fn SSuPrep ()
  ;; la mano elegida dibuja: SetHandedness(LeftHanded = no derecha). HoldTime 9 ya esta en la instancia (T10).
  %(w0)s
  %(v)s)
''' % dict(w0=S('bWaitTB', 'false'), v=valid(G('TB'), '(Class|BPTBDirectorNC|SetHandedness :self %s :LeftHanded (not %s))' % (G('TB'), G('bRightUse'))))
            C['SSuIntroMech'] = noop('SSuIntroMech', 'tutorial con panel 7 en T25b')
            C['SSuBeginMech'] = '''(fn SSuBeginMech ()
  ;; StageIntro del dibujo (la paleta y el pincel aparecen en las manos); StageBegin cuando el director del dibujo quedo listo
  ;; (SSuMech, por estado). En la demo se llamaba 1,5 s despues del StageIntro.
  %(w1)s
  %(v)s)
''' % dict(w1=S('bWaitTB', 'true'), v=valid(G('TB'), '(Class|BPTBDirectorNC|StageIntro %s)' % G('TB')))
            C['SSuStart'] = '''(fn SSuStart ()
  ;; el dibujo arranca: StageBegin (instala el input si bReady), tinta en cero; bAuto: trazo sintetico (DbgSynth, el de la demo)
  %(w0)s
  %(v)s)
''' % dict(w0=S('bWaitTB', 'false'), v=valid(G('TB'), '(Class|BPTBDirectorNC|StageBegin %(tb)s)\n(Class|BPTBDirectorNC|SetInkUsed :self %(tb)s :InkUsed 0.0)\n(if %(a)s\n  (Class|BPTBDirectorNC|DbgSynth %(tb)s))\n%(p)s'
                                                       % dict(tb=G('TB'), a=G('bAutoSim'), p=P('a dibujar'))))
            C['SSuEndMech'] = '''(fn SSuEndMech ()
  ;; TimeUp: guarda y presenta (sin dibujo, bStageDone directo). Si el pedido llega antes de arrancar, arranca primero.
  (if %(w)s
    (CallFunction|SSuStart))
  %(v)s)
''' % dict(w=G('bWaitTB'), v=valid(G('TB'), '(Class|BPTBDirectorNC|StageRequestEnd %s)' % G('TB')))
            C['SSuOutroMech'] = '''(fn SSuOutroMech ()
  ;; la paleta y el pincel se van; el dibujo QUEDA visible (T01-7: ContractDone no lo oculta)
  %s)
''' % valid(G('TB'), '(Class|BPTBDirectorNC|StageOutro %s)\n(Class|BPTBDirectorNC|SetHidePawnHands :self %s :bHidePawnHands false)' % (G('TB'), G('TB')))
            C['SSuMech'] = '''(fn SSuMech ()
  ;; VERIFICAR: bIntroPending (lo pone StageIntro, cosecha tb_stageintro.dsl) y bReady del director del dibujo. Si GetIntroPending
  ;; no existe, quedarse con GetReady solo.
  %s)
''' % valid(G('TB'), '''(if (and %(w)s (and (Class|BPTBDirectorNC|GetReady %(tb)s) (not (Class|BPTBDirectorNC|GetIntroPending %(tb)s))))
  (CallFunction|SSuStart))
(if (and (>= %(ph)s 2) (Class|BPTBDirectorNC|GetStageDone %(tb)s))
  %(sd)s)''' % dict(w=G('bWaitTB'), tb=G('TB'), ph=G('Ph'), sd=S('bStageDone', 'true')))

        allc[bp] = C
    return allc


EVG = '''(event EventTick (DeltaSeconds)
  (CallFunction|%sTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
'''


def strip_comments(code):
    return '\n'.join(l for l in code.splitlines() if not l.strip().startswith(';;')) + '\n'


if __name__ == '__main__':
    allc = build()
    out = []
    for b in SP.BPS:
        bp = b['name']; C = allc[bp]
        fn = [f[0] for f in b['funcs']]
        falta = [f for f in fn if f not in C]; sobra = [f for f in C if f not in fn]
        if falta or sobra:
            raise SystemExit('%s: funciones sin codigo %s / codigo sin funcion %s' % (bp, falta, sobra))
        for k, v in C.items():
            body = strip_comments(v)
            if body.count('(') != body.count(')'):
                raise SystemExit('parentesis desparejos en %s.%s: %d vs %d' % (bp, k, body.count('('), body.count(')')))
            if not body.startswith('(fn %s ' % k):
                raise SystemExit('%s.%s no empieza con (fn %s' % (bp, k, k))
        d = os.path.join(HERE, 'dsl', bp)
        os.makedirs(d, exist_ok=True)
        for k, v in C.items():
            open(os.path.join(d, k + '.dsl'), 'w', encoding='utf-8').write(v)
        evg = EVG % b['prefix']
        open(os.path.join(d, 'EventGraph.dsl'), 'w', encoding='utf-8').write(evg)
        out.append({'bp': b['path'] + '.' + bp, 'order': fn, 'codes': {k: strip_comments(C[k]) for k in fn}, 'evg': evg})
    json.dump({'bps': out}, open(os.path.join(HERE, 'b1_dsl.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('b1_dsl.json:', ', '.join('%s %d' % (o['bp'].split('.')[-1], len(o['order'])) for o in out))
