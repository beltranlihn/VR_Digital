# b3_dsl.py (2026-11-21, pista paralela de la noche V6) - los grafos de la Fase B3, prioridades 1 y 2.
#   python spec_b3.py && python b3_dsl.py -> dsl/<BP>/<Funcion>.dsl + b3_dsl.json (lo lee ../t14/build_obrav6.py, modo grafos)
#   + planB_loving/ (el plan B de T23b, otra fuente para el guion de Loving minimo de b1)
# T23b BP_LovingFocus_V6_SC: los bloques de MindVersions/mind_src.dsl (fuente que compilo) que usa Aguas quietas, renombrados
#   Md* -> Lf* (MdSound -> LfPlay), con parches marcados (FOCO) en LfEye, LfStill y LfMain; y las funciones nuevas del foco.
# T23b/T24b guiones: REEMPLAZAN las funciones del minimo de b1 que se nombran en REPLACES (se escriben en grafos vaciados).
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(SRC, '..', '..', '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(SRC, 'b1'))
sys.path.insert(0, os.path.join(SRC, 'b2'))
import spec_b3 as SB
import spec_b1 as B1
import spec_b2 as B2

# ------------------------------------------------------------------ macros (las de gen_mind_dsl.py)
CAT = {}
PARCHE = json.load(open(os.path.join(SRC, 'parches_b1', 'spec_parche_b1.json'), encoding='utf-8'))['bps']   # TitleS / LineS
for lst in (B1.BPS, B2.BPS, SB.BPS, PARCHE):
    for b in lst:
        for n, t, c, ed, arr in b['vars']:
            CAT[(b['name'], n[1:] if (n.startswith('b') and n[1:2].isupper()) else n)] = c


def expand(code, bp):
    def var(n):
        if (bp, n) not in CAT:
            raise SystemExit('variable desconocida %s en %s' % (n, bp))
        return '(Variables|%s|Get%s)' % (CAT[(bp, n)], n)

    def setter(m):
        n = m.group(1)
        if (bp, n) not in CAT:
            raise SystemExit('variable desconocida %s en %s' % (n, bp))
        return '(Variables|%s|Set%s ' % (CAT[(bp, n)], n)
    code = re.sub(r'\(AR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|Get(acopy) ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(WR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|SetArrayElem ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(G ([A-Za-z0-9]+)\)', lambda m: var(m.group(1)), code)
    code = re.sub(r'\(S ([A-Za-z0-9]+) ', setter, code)
    for bad in ('(G ', '(S ', '(AR ', '(WR '):
        assert bad not in code, 'sin expandir ' + bad
    return code


def valid(x, body, bad=None):
    s = '(Utilities|IsValid %s\n    (:"Is Valid"\n      %s)' % (x, body.replace('\n', '\n      '))
    if bad:
        s += '\n    (:"Is Not Valid"\n      %s)' % bad.replace('\n', '\n      ')
    return s + ')'


OUT = {}
REPLACES = {}

# ================================================================================================= T23b · BP_LovingFocus_V6_SC
LF = 'BP_LovingFocus_V6_SC'
msrc = open(os.path.join(ROOT, 'tools', 'bp_fuentes', 'MindVersions', 'mind_src.dsl'), encoding='utf-8').read()
blocks, cur = {}, None
for line in msrc.splitlines():
    m = re.match(r';;@\s*(\S+)', line)
    if m:
        cur = m.group(1); blocks[cur] = []; continue
    if cur is not None:
        blocks[cur].append(line)


def ren(code):
    code = code.replace('MdSound', 'LfPlay')
    return re.sub(r'\bMd([A-Z])', r'Lf\1', code)


L = {}
for f in SB.KEEP:
    L[SB.RENAME(f)] = ren('\n'.join(blocks[f]).strip() + '\n')


def patch(fn, old, new):
    assert old in L[fn], 'parche que no aplica en %s: %s' % (fn, old[:80])
    L[fn] = L[fn].replace(old, new, 1)


# FOCO 1 · LfEye: solo la camara (sin los ojos simulados de La corriente / La linterna); la calma (quietud de cabeza y manos)
# como en Aguas quietas; al final, LfGaze (el cono hacia la ameba central).
L['LfEye'] = ''';; (FOCO) El ojo: la camara (LfCam); con bDebugAuto, al frente. Calm = quietud de la cabeza x quietud de las manos, igual que
;; MdEye en Aguas quietas (con la prueba de quietud de bDebugAuto). Despues LfGaze: si la mirada cae en el cono de la ameba.
(fn LfEye (Dt)
  (S EyeL (G EyePos))
  (S EyeF (Math|Vector|MakeVector :X 1.0 :Y 0.0 :Z 0.0))
  (if (not (G DebugAuto))
    (CallFunction|LfCam))
  (bind ang (/ (* 57.3 (Math|Vector|Distance(Vector) (G EyeF) (G EyeFP))) (Math|Float|Max(Float) Dt 0.001)))
  (bind q (* (- 1.0 (CallFunction|LfSS :A (G CalmLoDeg) :B (G CalmHiDeg) :X ang)) (- 1.0 (CallFunction|LfSS :A (G HandLo) :B (G HandHi) :X (G HandV)))))
  (bind q2 (select (G DebugAuto) (select (< (Math|Float|Fraction (/ (G Clock) 20.0)) 0.85) 1.0 0.0) q))
  (bind raw (select (>= (G EEGIn) 0.0) (Math|Float|Lerp q2 (G EEGIn) (G EEGWeight)) q2))
  (S Calm (Math|Interpolation|FInterpTo :Current (G Calm) :Target raw :DeltaTime Dt :InterpSpeed (select (< raw (G Calm)) (* 4.0 (G CalmSmooth)) (G CalmSmooth))))
  (S EyeFP (G EyeF))
  (CallFunction|LfGaze))
'''
# FOCO 2 · LfStill: la llegada de las amebitas depende del FOCO (no de la calma sola) y solo despues de StageBegin
patch('LfStill', '(bind cf (CallFunction|LfSS :A (- (G CalmNeed) 0.15) :B (+ (G CalmNeed) 0.15) :X (G Calm)))',
      '(bind cf (* (select (G Begun) 1.0 0.0) (CallFunction|LfSS :A (- (G FocusNeed) 0.15) :B (+ (G FocusNeed) 0.15) :X (G Focus))))')
patch('LfStill', ':X (G Calm))) :DeltaTime Dt :InterpSpeed 3.0))', ':X (G Focus))) :DeltaTime Dt :InterpSpeed 3.0))')
# FOCO 3 · LfMain: estado, agitacion, ruido y luz siguen al foco
patch('LfMain', ':GlobalState (* (G Calm) (G StateCalm)))', ':GlobalState (* (G Focus) (G StateCalm)))')
patch('LfMain', '(Math|Float|Lerp (G AgitActive) (G AgitCalm) (G Calm))', '(Math|Float|Lerp (G AgitActive) (G AgitCalm) (G Focus))')
patch('LfMain', '(* (* lN ml) (+ 1.0 (* (G RecvNoise) rs)))', '(* (* (* lN ml) (+ 1.0 (* (G RecvNoise) rs))) (+ 1.0 (* (G NoiseStir) (- 1.0 (G Focus)))))')
patch('LfMain', '(bind L (+ (+ e (* (G PulseLight) ps)) (* (G RecvLight) rs)))', '(bind L (+ (+ (+ e (* (G PulseLight) ps)) (* (G RecvLight) rs)) (* (G FocusLight) (G Focus))))')

L['LfGaze'] = ''';; (FOCO) bLooking: la direccion de la cabeza cae en el cono de la ameba central (GazeDeg para entrar, GazeOut para salir;
;; con bGrace, GraceDeg / GraceOut: la gracia de GUION §7.2 L5).
(fn LfGaze ()
  (Utilities|IsValid (G Main)
    (:"Is Valid"
      (bind d (Math|Vector|DotProduct (Math|Vector|Normalize (- (Transformation|GetActorLocation :self (G Main)) (G EyeL))) (G EyeF)))
      (bind deg (select (G Grace) (select (G Looking) (G GraceOut) (G GraceDeg)) (select (G Looking) (G GazeOut) (G GazeDeg))))
      (S Looking (>= d (Math|Trig|Cos(Degrees) deg))))))
'''
L['LfFocus'] = ''';; (FOCO) Focus 0-1 = mirar la ameba Y estar quieto (Calm). Sube a FocusRise, baja FocusFallMul veces mas rapido (GUION §7.1:
;; sube en 0,7 s, cae cuatro veces mas rapido). bAutoFocus (bAuto del guion): foco intermitente AutoOn de cada AutoCycle s.
;; Contadores para el guion: FocusHighT (seguidos sobre FocusHi), FocusLowT (seguidos bajo FocusLo), FocusGainN, FocusLostN,
;; y para los resultados FocusSec (en foco) / FocusTotal (de practica). Al recuperar el foco: FocusOnSound.
(fn LfFocus (Dt)
  (bind raw (select (G AutoFocus) (select (< (Math|Float|Fraction (/ (G Clock) (Math|Float|Max(Float) (G AutoCycle) 1.0))) (G AutoOn)) 1.0 0.0) (select (G Looking) (G Calm) 0.0)))
  (S Focus (Math|Interpolation|FInterpTo :Current (G Focus) :Target raw :DeltaTime Dt :InterpSpeed (select (< raw (G Focus)) (* (G FocusRise) (G FocusFallMul)) (G FocusRise))))
  (S FocusHighT (select (>= (G Focus) (G FocusHi)) (+ (G FocusHighT) Dt) 0.0))
  (S FocusLowT (select (< (G Focus) (G FocusLo)) (+ (G FocusLowT) Dt) 0.0))
  (if (and (>= (G Focus) (G FocusHi)) (< (G FocusP) (G FocusHi)))
    (S FocusGainN (+ (G FocusGainN) 1))
    (if (G Begun)
      (CallFunction|LfPlay :Snd (G FocusOnSound) :Vol (G SfxVol) :Pitch (Math|Float|Max(Float) 1.0 0.0))))
  (if (and (< (G Focus) (G FocusLo)) (>= (G FocusP) (G FocusLo)))
    (S FocusLostN (+ (G FocusLostN) 1)))
  (if (and (G Begun) (== (G Phase) 1))
    (S FocusTotal (+ (G FocusTotal) Dt))
    (if (>= (G Focus) 0.5)
      (S FocusSec (+ (G FocusSec) Dt))))
  (S FocusP (G Focus)))
'''
L['LfStep'] = ''';; (FOCO) Un cuadro. Fases: 0 espera StageIntro · 1 la etapa (las amebitas aparecen con StageIntro y llegan solo despues de
;; StageBegin y con foco) · 2 cierre (todas fundidas o StageRequestEnd: las que faltan llegan solas en 2 s; EndHold =
;; Loving_CierreQuieto, lo pone el guion) · 3 bStageDone. Despues: ojo, foco, quietud, amebitas, estelas, ameba, palabra,
;; punto guia, murmullo, vibracion (con foco: suave; sin foco: cortada) y fluido.
(fn LfStep (Dt)
  (S LastDt Dt)
  (S Clock (+ (G Clock) Dt))
  (S PhaseT (+ (G PhaseT) Dt))
  (if (and (== (G Phase) 1) (and (G Begun) (or (== (G StillLeft) 0) (G EndAsk))))
    (S Phase 2)
    (S PhaseT 0.0)
    (S ChargeT (Math|Float|Max(Float) (G ChargeT) (G FloorCharge)))
    (CallFunction|LfPlay :Snd (G FinaleSound) :Vol (G SfxVol) :Pitch (Math|Float|Max(Float) 1.0 0.0))
    (elif (and (== (G Phase) 2) (>= (G PhaseT) (G EndHold)))
      (S Phase 3)
      (S StageDone true)))
  (CallFunction|LfEye :Dt Dt)
  (CallFunction|LfFocus :Dt Dt)
  (CallFunction|LfStill :Dt Dt)
  (for i (range (Utilities|Array|Length (G MState)))
    (CallFunction|LfMote :I i))
  (CallFunction|LfPackets :Dt Dt)
  (CallFunction|LfMain :Dt Dt)
  (CallFunction|LfWord)
  (CallFunction|LfCount)
  (CallFunction|LfDot)
  (CallFunction|LfSound)
  (CallFunction|LfHaptic :A (* (G HapFocus) (select (and (G Begun) (== (G Phase) 1)) (G Focus) 0.0)))
  (CallFunction|LfFluid))
'''
L['LfCount'] = '''(fn LfCount ()
  (S Merged 0)
  (for i (range (Utilities|Array|Length (G MState)))
    (if (== (AR MState i) 2)
      (S Merged (+ (G Merged) 1)))))
'''
L['LfFluid'] = ''';; (FOCO) el fluido: velocidad de las manos (como MdStep) y su EEG = el foco (se aclara y se aquieta con foco)
(fn LfFluid ()
  (Utilities|IsValid (G Fluid)
    (:"Is Valid"
      (S HandV (Math|Float|Max(Float) (Math|Vector|Distance(Vector) (Class|BPFluidMediumSC|GetHandVL (G Fluid)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0)) (Math|Vector|Distance(Vector) (Class|BPFluidMediumSC|GetHandVR (G Fluid)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
      (Class|BPFluidMediumSC|SetEEG :self (G Fluid) :EEG (G Focus)))))
'''
L['LfDotBoot'] = ''';; (FOCO) el punto guia: una esfera chica con M_FocusDot_SC (VERIFICAR que el material exista; si no, M_MindMote_SC), oculta
(fn LfDotBoot ()
  (bind c (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
  (Transformation|SetMobility c "Movable")
  (Transformation|SetAbsolute c true true true)
  (Components|StaticMesh|SetStaticMesh c (G DotMesh))
  (Rendering|Material|SetMaterial c 0 (G DotMat))
  (Collision|SetCollisionEnabled c "NoCollision")
  (Rendering|SetCastShadow c false)
  (Transformation|SetWorldScale3D c (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (G DotSize)))
  (Rendering|SetVisibility c false false)
  (S DotComp c))
'''
L['LfDot'] = ''';; (FOCO) sin foco aparece un punto tenue donde apunta la cabeza (DotDist al frente); se desvanece al volver (Focus 0,5 -> 0).
;; El hilo hacia la ameba (GUION §7.1) queda pendiente.
(fn LfDot ()
  (Utilities|IsValid (G DotComp)
    (:"Is Valid"
      (bind k (Math|Float|Clamp(Float) (- 1.0 (* 2.0 (G Focus)))))
      (Transformation|SetWorldLocation (G DotComp) (+ (G EyeL) (* (G EyeF) (G DotDist))))
      (Rendering|Material|SetScalarParameterValueonMaterials (G DotComp) "Fade" k)
      (Rendering|SetVisibility (G DotComp) (and (and (G Begun) (== (G Phase) 1)) (> k 0.01)) false))))
'''
L['LfSound'] = ''';; (FOCO) el murmullo grave: volumen = StirVol x (1 - Focus) durante la practica.
;; VERIFICAR NODO: Class|AudioComponent|SetVolumeMultiplier (no aparece en las fuentes que compilaron; alternativa:
;; AdjustVolume o FadeIn/FadeOut por cirugia con declaring_class AudioComponent, como StageHushOne de BP_BreathStage_SC).
(fn LfSound ()
  (Utilities|IsValid (G StirComp)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (G StirComp) :VolumeMultiplier (Math|Float|Max(Float) (* (G StirVol) (* (- 1.0 (G Focus)) (select (and (G Begun) (== (G Phase) 1)) 1.0 0.0))) 0.001)))))
'''
L['StageIntro'] = ''';; (CONTRATO) las amebitas aparecen alrededor (la fase 0 -> 1 de MdStep en Aguas quietas); todavia no llegan (bBegun false)
(fn StageIntro ()
  (S StageDone false)
  (S Begun false)
  (S EndAsk false)
  (S Phase 1)
  (S PhaseT 0.0)
  (S MainRevealAt (G Clock))
  (CallFunction|LfHands)
  (for i (range (Utilities|Array|Length (G MState)))
    (WR MState i 1)
    (WR MBorn i (+ (G Clock) (+ 1.0 (* (Math|Conversions|ToFloat(Integer) i) 0.6))))))
'''
L['StageBegin'] = ''';; (CONTRATO) la practica: las amebitas empiezan a llegar con foco; el murmullo se crea una vez (en bucle, VERIFICAR que
;; SFX_V6_FocusStir este marcado como Looping)
(fn StageBegin ()
  (S Begun true)
  (S PhaseT 0.0)
  (S FocusSec 0.0)
  (S FocusTotal 0.0)
  (Utilities|IsValid (G StirComp)
    (:"Is Not Valid"
      (S StirComp (Audio|SpawnSound2D :Sound (G StirSound) :VolumeMultiplier 0.001 :PitchMultiplier 1.0 :bAutoDestroy false)))))
'''
L['StageRequestEnd'] = ''';; (CONTRATO) el pedido de cierre: si no habia empezado, empieza; las que faltan llegan solas (LfStill, fase 2). Siempre
;; termina en bStageDone.
(fn StageRequestEnd ()
  (S Begun true)
  (S EndAsk true))
'''
L['StageOutro'] = ''';; (CONTRATO) se apagan la vibracion, el punto y el murmullo
(fn StageOutro ()
  (S Begun false)
  (CallFunction|LfHaptic :A (Math|Float|Min(Float) 0.0 (G Focus)))
  (Utilities|IsValid (G StirComp)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (G StirComp) :VolumeMultiplier 0.001))))
'''
LF_EVG = '''(event EventBeginPlay
  (CallFunction|LfBoot)
  (CallFunction|LfDotBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|LfStep :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
'''
OUT[LF] = ({k: expand(v, LF) for k, v in L.items()}, LF_EVG)

# ================================================================================================= T23b · BP_StageLoving_V6_SC
GL = 'BP_StageLoving_V6_SC'
LFC = 'Class|BPLovingFocusV6SC|'
P = lambda s: '(Development|PrintString "V6 StageLoving: %s" :bPrintToScreen false)' % s
FREE = '(>= (G T) (G VoEndT))'
lov_p = '\n'.join('(S %s (Class|BPPartituraV6SC|Get%s (G Partitura)))' % (SB.T14.DN(r), SB.T14.DN(r)) for r in SB.LOV_PART)
G2 = {}
G2['SLoLoadP'] = ''';; los tiempos de Loving de DA_Partitura_V6 (sin DA quedan los de creacion, en el CDO)
(fn SLoLoadP ()
  %s)
''' % valid('(G Partitura)', lov_p)
G2['SLoFind'] = '''(fn SLoFind ()
  (S Alma (Actor|GetActorOfClass "/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"))
  (S Tool (Actor|GetActorOfClass "/Game/SoulCharger/Shared/UserTool/BP_UserTool_SC.BP_UserTool_SC_C"))
  (S LF (Actor|GetActorOfClass "%s")))
''' % SB.C_LF
G2['SLoPrep'] = ''';; (T23b) BP_LovingFocus_V6_SC de la celda (T23b lo coloca en lugar de BP_MindDirector_SC_C_0): su EndHold = Loving_CierreQuieto;
;; bAuto -> foco intermitente (bAutoFocus)
(fn SLoPrep ()
  (CallFunction|SLoLoadP)
  (S Step 0)
  (S HelpN 0)
  (S LfBegun false)
  (S Said34 false)
  (S Said36 false)
  (S Said37 false)
  (S Line2 false)
  %s)
''' % valid('(G LF)', '(%sSetEndHold :self (G LF) :EndHold (G LovingCierreQuieto))\n(%sSetAutoFocus :self (G LF) :bAutoFocus (G AutoSim))' % (LFC, LFC),
            P('ATENCION - no esta BP_LovingFocus_V6_SC en V6_Loving'))
G2['StageIntro'] = ''';; (T23b, reemplaza el comun de b1) panel SOLO NARRATIVO (GUION §7.2 L2): la voz no espera gesto. Las amebitas aparecen.
(fn StageIntro ()
  (S Ph 1)
  (S PT 0.0)
  (S Said false)
  (CallFunction|SLoPanelUp)
  (CallFunction|SLoIntroMech)
  %s)
''' % P('StageIntro')
G2['SLoIntroMech'] = '''(fn SLoIntroMech ()
  %s)
''' % valid('(G LF)', '(%sStageIntro (G LF))' % LFC)
G2['SLoPanelUp'] = ''';; el panel narrativo con la maqueta 5 (foco). VERIFICAR: API del panel (T13) y PanelDemo
(fn SLoPanelUp ()
  (S Panel (Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  %s)
''' % (B1.C_PANEL, valid('(G Panel)', '(Class|BPInstrPanelV6SC|PanelOpen :self (G Panel) :TitleKey (G TitleS) :Steps (G Steps))\n(Class|BPInstrPanelV6SC|PanelLine :self (G Panel) :LineKey (G LineS))\n(Class|BPInstrPanelV6SC|PanelDemo :self (G Panel) :Demo (G DemoId))'))
G2['SLoTut'] = ''';; la tabla Loving_Tut: a [0] V6_31 (VoInstr); a [1] la segunda linea ("If you drift away, just come back"); al terminar
;; V6_31, V6_32; al terminar V6_32, bInstrReady (el director pasa a StageBegin).
(fn SLoTut ()
  (if (and (== (G Step) 0) (>= (G PT) (AR LovingTut 0)))
    (S Step 1)
    (CallFunction|SLoSay :Clip (G VoInstr)))
  (if (and (== (G Step) 1) (and (not (G Line2)) (>= (G PT) (AR LovingTut 1))))
    (S Line2 true)
    (CallFunction|SLoLine2))
  (if (and (== (G Step) 1) %(free)s)
    (S Step 2)
    (CallFunction|SLoSay :Clip (G Vo32)))
  (if (and (== (G Step) 2) %(free)s)
    (S Step 3)
    (S InstrReady true)
    %(p)s))
''' % dict(free=FREE, p=P('bInstrReady (termino V6_32)'))
G2['SLoBeginMech'] = '''(fn SLoBeginMech ()
  ;; GUION §7.2 L3: el panel ya se fue (StageBegin comun); V6_33 "Rest your eyes on it..." (Alma se retira al terminar: fase 6
  ;; del director). La mecanica arranca con la primera mirada sostenida (SLoMech).
  (S BeginT (G T))
  (S LastHelpT (G T))
  (CallFunction|SLoSay :Clip (G Vo33)))
'''
G2['SLoEndMech'] = '(fn SLoEndMech ()\n  %s)\n' % valid('(G LF)', '(%sStageRequestEnd (G LF))' % LFC)
G2['SLoOutroMech'] = '(fn SLoOutroMech ()\n  %s)\n' % valid('(G LF)', '(%sStageOutro (G LF))' % LFC)
G2['SLoRes'] = '''(fn SLoRes ()
  ;; FOCUS: segundos en foco, segundos de practica y amebitas reunidas
  %s)
''' % valid('(G LF)', '(S ResFocusSec (%(c)sGetFocusSec (G LF)))\n(S ResFocusTotal (%(c)sGetFocusTotal (G LF)))\n(S ResMerged (%(c)sGetMerged (G LF)))' % dict(c=LFC))
G2['SLoMech'] = ''';; cada cuadro: el panel narrativo (fase 1); la primera mirada sostenida (FocusHighT >= FocusHold, PROPUESTA de fila de la
;; Partitura) o Loving_InicioTope -> la mecanica empieza y V6_34; las voces y la ayuda; la gracia; el cierre.
(fn SLoMech ()
  (if (== (G Ph) 1)
    (CallFunction|SLoTut))
  %s)
''' % valid('(G LF)', '''(if (and (>= (G Ph) 2) (and (not (G LfBegun)) (or (>= (%(c)sGetFocusHighT (G LF)) (G FocusHold)) (>= (G T) (+ (G BeginT) (G LovingInicioTope))))))
  (S LfBegun true)
  (S BeginT (G T))
  (%(c)sStageBegin (G LF))
  %(p)s)
(if (and (G LfBegun) (and (== (%(c)sGetMerged (G LF)) 0) (>= (G T) (+ (G BeginT) (G LovingGracia)))))
  (%(c)sSetGrace :self (G LF) :bGrace true))
(if (G LfBegun)
  (CallFunction|SLoVoices)
  (CallFunction|SLoHelp))
(if (and (>= (G Ph) 2) (%(c)sGetStageDone (G LF)))
  (S StageDone true))''' % dict(c=LFC, p=P('primera mirada: la ameba despierta')))
G2['SLoVoices'] = ''';; V6_34 apenas la voz quede libre; V6_36 en la segunda fusion (o Loving_Voz36A); V6_37 en la cuarta (o Loving_Voz37A)
(fn SLoVoices ()
  (bind m (%(c)sGetMerged (G LF)))
  (if (and (not (G Said34)) %(free)s)
    (S Said34 true)
    (CallFunction|SLoSay :Clip (G Vo34)))
  (if (and (G Said34) (and (not (G Said36)) (and %(free)s (or (>= m 2) (>= (G T) (+ (G BeginT) (G LovingVoz36A)))))))
    (S Said36 true)
    (CallFunction|SLoSay :Clip (G Vo36)))
  (if (and (G Said36) (and (not (G Said37)) (and %(free)s (or (>= m 4) (>= (G T) (+ (G BeginT) (G LovingVoz37A)))))))
    (S Said37 true)
    (CallFunction|SLoSay :Clip (G Vo37))))
''' % dict(c=LFC, free=FREE)
G2['SLoHelp'] = ''';; si se distrae Loving_DistraeA s (Focus bajo FocusLo): V6_35a y despues V6_35b; maximo 2, Loving_DistraeEntre entre una y otra
(fn SLoHelp ()
  (if (and (< (G HelpN) 2) (and (>= (%(c)sGetFocusLowT (G LF)) (G LovingDistraeA)) (and (>= (G T) (+ (G LastHelpT) (G LovingDistraeEntre))) %(free)s)))
    (S LastHelpT (G T))
    (CallFunction|SLoSay :Clip (select (== (G HelpN) 0) (G Vo35a) (G Vo35b)))
    (S HelpN (+ (G HelpN) 1))))
''' % dict(c=LFC, free=FREE)
G2['SLoTick'] = ''';; (T23b, reemplaza el comun de b1) sin el "bInstrReady al terminar la voz": en Loving lo pone SLoTut
(fn SLoTick (Dt)
  (S T (+ (G T) Dt))
  (S PT (+ (G PT) Dt))
  (CallFunction|SLoMech))
'''
G2['SLoLine2'] = '''(fn SLoLine2 ()
  ;; la segunda linea del panel narrativo (VERIFICAR: PanelLine, T13)
  %s)
''' % valid('(G Panel)', '(Class|BPInstrPanelV6SC|PanelLine :self (G Panel) :LineKey (G Line2S))')
REPLACES[GL] = ['StageIntro', 'SLoTick', 'SLoFind', 'SLoPrep', 'SLoPanelUp', 'SLoIntroMech', 'SLoBeginMech', 'SLoEndMech', 'SLoOutroMech',
                'SLoMech', 'SLoRes']

# ================================================================================================= T24b · BP_StageAttracting_V6_SC
GA = 'BP_StageAttracting_V6_SC'
AWC = 'Class|BPAttractWorldSC|'
PA = lambda s: '(Development|PrintString "V6 StageAttracting: %s" :bPrintToScreen false)' % s
att_p = '\n'.join('(S %s (Class|BPPartituraV6SC|Get%s (G Partitura)))' % (SB.T14.DN(r), SB.T14.DN(r)) for r in SB.ATT_PART)
G3 = {}
G3['SAtLoadP'] = '(fn SAtLoadP ()\n  %s)\n' % valid('(G Partitura)', att_p)
G3['SAtPrep'] = ''';; (T24b) como el minimo (hang oculto y sin tick hasta las instrucciones) + los tiempos y la altura de reposo del hang
(fn SAtPrep ()
  (CallFunction|SAtLoadP)
  (S HangHold true)
  (S Prereq false)
  (S Rising false)
  (S HangSeen false)
  (S NotesN 0)
  (S HelpN 0)
  (S Said44 false)
  (S Said45 false)
  (S DisOn false)
  (S WorldPlays false)
  (S InstrHelp false)
  (S CodaT 0.0)
  %s)
''' % valid('(G Hang)', '(S HangZ0 (.z (Transformation|GetActorLocation (G Hang))))')
G3['SAtIntroMech'] = ''';; (T24b) GUION §8 A1-A2: el hang SUBE desde HangDrop cm (Attr_HangSube) y empieza a tickear (monta los dos mandos)
(fn SAtIntroMech ()
  (CallFunction|SAtAutoNotes)
  (S HangHold false)
  (S Rising true)
  (S HangK 0.0)
  %s)
''' % valid('(G Hang)', '''(Transformation|SetActorLocation (G Hang) (+ (Transformation|GetActorLocation (G Hang)) (Math|Vector|MakeVector 0.0 0.0 (- (- (G HangZ0) (G HangDrop)) (.z (Transformation|GetActorLocation (G Hang)))))) false true)
(Rendering|SetActorHiddenInGame (G Hang) false)
(Actor|Tick|SetActorTickEnabled :self (G Hang) :bEnabled true)
(S SeenP (Class|BPHarpSC|GetLastPluck (G Hang)))
%s''' % PA('sube el hang'))
# (agente Unreal, fase C) con bAuto el mundo toca desde las instrucciones, para que las 3 notas del panel lleguen solas
# (antes la instruccion de Attracting siempre cerraba por Instr_Tope en las pruebas automaticas)
G3['SAtAutoNotes'] = '''(fn SAtAutoNotes ()
  (if (G AutoSim)
    %s))
''' % valid('(G AW)', '''(Class|BPAttractWorldSC|SetStartDelay :self (G AW) :StartDelay 0.0)
(S WorldPlays true)
(Class|BPAttractWorldSC|SetDebugNotes :self (G AW) :bDebugNotes true)''')
G3['SAtRise'] = '''(fn SAtRise (Dt)
  (if (G Rising)
    (S HangK (Math|Float|Min(Float) (+ (G HangK) (/ Dt (Math|Float|Max(Float) (G AttrHangSube) 0.1))) 1.0))
    (if (>= (G HangK) 1.0)
      (S Rising false))
    %s))
''' % valid('(G Hang)', '(bind z (- (G HangZ0) (* (G HangDrop) (- 1.0 (Math|Float|FInterpEaseinOut 0.0 1.0 (G HangK) 2.0)))))\n(Transformation|SetActorLocation (G Hang) (+ (Transformation|GetActorLocation (G Hang)) (Math|Vector|MakeVector 0.0 0.0 (- z (.z (Transformation|GetActorLocation (G Hang)))))) false true)')
G3['SAtNotes'] = ''';; cuenta las notas del USUARIO (LastPluck del hang que cambio; patron de AwSense). Una nota propia apaga la frase sola del mundo.
(fn SAtNotes ()
  %s)
''' % valid('(G Hang)', '''(bind lps (Class|BPHarpSC|GetLastPluck (G Hang)))
(for i (range (Math|Integer|Min(Integer) (Utilities|Array|Length lps) (Utilities|Array|Length (G SeenP))))
  (if (> (Utilities|Array|Get(acopy) lps i) (+ (AR SeenP i) 0.0001))
    (WR SeenP i (Utilities|Array|Get(acopy) lps i))
    (S NotesN (+ (G NotesN) 1))
    (S LastNoteT (G T))
    (if (and (G WorldPlays) (not (G AutoSim)))
      (S WorldPlays false)
      (CallFunction|SAtWorld))))''')
G3['SAtIdle'] = ''';; (T24b) GUION §8 A5-A6: V6_43 a Attr_AyudaInactivo sin tocar (HelpMax veces, una por intervalo); a Attr_FraseSola el
;; mundo toca su frase (bDebugNotes) hasta la proxima nota del usuario; V6_44 con PoemNotes notas despues de Attr_PoemaA (tope
;; Attr_PoemaTope).
(fn SAtIdle ()
  (bind idle (- (G T) (G LastNoteT)))
  (if (and (< (G HelpN) (G HelpMax)) (and (>= idle (* (G AttrAyudaInactivo) (Math|Conversions|ToFloat(Integer) (+ (G HelpN) 1)))) %(free)s))
    (S HelpN (+ (G HelpN) 1))
    (CallFunction|SAtSay :Clip (G Vo43)))
  (if (and (not (G WorldPlays)) (>= idle (G AttrFraseSola)))
    (S WorldPlays true)
    (CallFunction|SAtWorld)
    %(p)s)
  (if (and (not (G Said44)) (and %(free)s (or (and (>= (G PT) (G AttrPoemaA)) (>= (G NotesN) (G PoemNotes))) (>= (G PT) (G AttrPoemaTope)))))
    (S Said44 true)
    (CallFunction|SAtSay :Clip (G Vo44))))
''' % dict(free=FREE, p=PA('el lugar toca solo'))
G3['SAtCoda'] = ''';; (T24b) GUION §8 A7-A8: en la coda (AW.Phase 2) V6_45 a Attr_Voz45A; a EndHold - Attr_HangSeVa el hang se va: este guion
;; tickea DESPUES del hang (AddTickPrerequisiteActor), AwCodaHang una vez y AwDismantle(t) cada cuadro con reloj propio.
;; VERIFICAR: que en Mode 9 BP_AttractWorld_SC no desarme el hang por su cuenta (bDismantle de la instancia): si lo hace,
;; quitar las dos llamadas de aca para no hacerlo dos veces.
(fn SAtCoda (Dt)
  (if (== (%(aw)sGetPhase (G AW)) 2)
    (S CodaT (+ (G CodaT) Dt))
    (if (and (not (G Said45)) (>= (G CodaT) (G AttrVoz45A)))
      (S Said45 true)
      (CallFunction|SAtSay :Clip (G Vo45)))
    (if (and (not (G DisOn)) (>= (G CodaT) (- (%(aw)sGetEndHold (G AW)) (G AttrHangSeVa))))
      (S DisOn true)
      (S DisT 0.0)
      (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (G Hang))
      (%(aw)sAwCodaHang (G AW))
      %(p)s)
    (if (G DisOn)
      (S DisT (+ (G DisT) Dt))
      (%(aw)sAwDismantle :self (G AW) :Tc (G DisT)))))
''' % dict(aw=AWC, p=PA('el hang se va por sus rieles'))
G3['SAtMech'] = ''';; (T24b) cada cuadro: hang retenido / subiendo; notas; en las instrucciones, 3 notas -> bInstrReady (con la ayuda V6_41h a
;; Instr_AyudaA[3]); en la practica, inactividad, poema y coda; el cierre del mundo.
(fn SAtMech ()
  (bind Dt (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05))
  (if (G HangHold)
    (CallFunction|SAtHold))
  (CallFunction|SAtRise :Dt Dt)
  (if (>= (G Ph) 1)
    (CallFunction|SAtNotes))
  (if (and (== (G Ph) 1) (and (not (G InstrReady)) (>= (G NotesN) (G InstrNotes))))
    (S InstrReady true)
    (CallFunction|SAtStepOk)
    %(p)s)
  (if (and (== (G Ph) 1) (and (not (G InstrHelp)) (and (== (G NotesN) 0) (and (>= (G PT) (AR InstrAyudaA 3)) %(free)s))))
    (S InstrHelp true)
    (CallFunction|SAtSay :Clip (G Vo41h)))
  %(v)s)
''' % dict(p=PA('tres notas: bInstrReady'), free=FREE, v=valid('(G AW)', '''(if (and (>= (G Ph) 2) (== (%(aw)sGetPhase (G AW)) 1))
  (CallFunction|SAtIdle))
(if (>= (G Ph) 2)
  (CallFunction|SAtCoda :Dt Dt))
(if (and (>= (G Ph) 2) (%(aw)sGetStageDone (G AW)))
  (S StageDone true))''' % dict(aw=AWC)))
G3['SAtBeginMech'] = ''';; (T24b) StartDelay 0 (entra el bordon) y V6_42; bAuto: el mundo toca notas solo (bDebugNotes)
(fn SAtBeginMech ()
  (S LastNoteT (G T))
  (S HelpN 0)
  (CallFunction|SAtSay :Clip (G Vo42))
  %s)
''' % valid('(G AW)', '(%sSetStartDelay :self (G AW) :StartDelay 0.0)\n(if (G AutoSim)\n  (S WorldPlays true)\n  (%sSetDebugNotes :self (G AW) :bDebugNotes true))' % (AWC, AWC))
G3['SAtOutroMech'] = ''';; (T24b) BP_Harp_SC.Release(): los mandos se van, vuelven las manos y se quita el contexto de input; el hang oculto
(fn SAtOutroMech ()
  %s)
''' % valid('(G Hang)', '(Class|BPHarpSC|Release (G Hang))\n(Actor|Tick|SetActorTickEnabled :self (G Hang) :bEnabled false)\n(Rendering|SetActorHiddenInGame (G Hang) true)')
G3['SAtTick'] = ''';; (T24b, reemplaza el comun de b1) bInstrReady lo ponen las 3 notas (SAtMech), no el fin de la voz
(fn SAtTick (Dt)
  (S T (+ (G T) Dt))
  (S PT (+ (G PT) Dt))
  (CallFunction|SAtMech))
'''
G3['SAtPanelUp'] = ''';; el panel con la maqueta 6 (golpear el hang). VERIFICAR: API del panel (T13) y PanelDemo
(fn SAtPanelUp ()
  (S Panel (Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  %s)
''' % (B1.C_PANEL, valid('(G Panel)', '(Class|BPInstrPanelV6SC|PanelOpen :self (G Panel) :TitleKey (G TitleS) :Steps (G Steps))\n(Class|BPInstrPanelV6SC|PanelLine :self (G Panel) :LineKey (G LineS))\n(Class|BPInstrPanelV6SC|PanelDemo :self (G Panel) :Demo (G DemoId))'))
G3['SAtStepOk'] = '(fn SAtStepOk ()\n  ;; borde del panel 0,3 s + SFX_V6_StepOk (VERIFICAR: PanelStepOk, T13)\n  %s)\n' % valid('(G Panel)', '(Class|BPInstrPanelV6SC|PanelStepOk (G Panel))')
G3['SAtWorld'] = '(fn SAtWorld ()\n  ;; el mundo toca (o deja de tocar) su frase sola\n  %s)\n' % valid('(G AW)', '(%sSetDebugNotes :self (G AW) :bDebugNotes (G WorldPlays))' % AWC)
REPLACES[GA] = ['SAtTick', 'SAtPrep', 'SAtIntroMech', 'SAtBeginMech', 'SAtOutroMech', 'SAtMech', 'SAtPanelUp']

# ================================================================================================= T24b · BP_Harp_SC.Release
HARP_RELEASE = ''';; (T24b) Release(): deshace lo que hacen CtrlTick / MountQCtrl / ConcealHands / EnsureInput (cosecha src/harvest/harp_*.dsl):
;; deja de tickear (CtrlTick no vuelve a montar), quita IMC_Weapon R/L, muestra las manos y destruye los dos BP_QuestCtrl_SC.
;; FUNCION NUEVA: no toca ninguna de las existentes. Nadie mas la llama: el Hang de la Obra y de Test_Attract_* sigue igual.
;; VERIFICAR: la categoria de bHandsHidden (la lectura la muestra sin categoria: (|SetbHandsHidden ...)); confirmar con
;; find_node_types "SetHandsHidden". VERIFICAR NODO: Input|RemoveMappingContext (AddMappingContext si aparece en EnsureInput).
(fn Release ()
  (Actor|Tick|SetActorTickEnabled :self self :bEnabled false)
  (bind pc (Game|GetPlayerController 0))
  (bind sub (PlayerController|LocalPlayerSubsystems|GetEnhancedInputLocalPlayerSubsystem pc))
  (Input|RemoveMappingContext sub (Variables|3-Toque|GetIMCRight))
  (Input|RemoveMappingContext sub (Variables|3-Toque|GetIMCLeft))
  (Variables|Z-Estado|SetHandsHidden false)
  (for c (Components|GetChildrenComponents (Variables|Z-Estado|GetHandR) true)
    (Rendering|SetVisibility (Utilities|Casting|CastToSkeletalMeshComponent c) true true)
    (Development|SetHiddeninGame (Utilities|Casting|CastToSkeletalMeshComponent c) false true))
  (for c2 (Components|GetChildrenComponents (Variables|Z-Estado|GetHandL) true)
    (Rendering|SetVisibility (Utilities|Casting|CastToSkeletalMeshComponent c2) true true)
    (Development|SetHiddeninGame (Utilities|Casting|CastToSkeletalMeshComponent c2) false true))
  (Development|PrintString "HARP: Release (mandos fuera, manos de vuelta, input quitado)" :bPrintToScreen false)
  (Utilities|IsValid (Variables|Z-Estado|GetQCtrlR)
    (:"Is Valid"
      (Actor|DestroyActor (Variables|Z-Estado|GetQCtrlR))
      (Utilities|IsValid (Variables|Z-Estado|GetQCtrlL)
        (:"Is Valid"
          (Actor|DestroyActor (Variables|Z-Estado|GetQCtrlL)))))
    (:"Is Not Valid"
      (Utilities|IsValid (Variables|Z-Estado|GetQCtrlL)
        (:"Is Valid"
          (Actor|DestroyActor (Variables|Z-Estado|GetQCtrlL)))))))
'''


def strip_comments(code):
    return '\n'.join(l for l in code.splitlines() if not l.strip().startswith(';;')) + '\n'


def check(bp, codes):
    for k, v in codes.items():
        body = strip_comments(v)
        if body.count('(') != body.count(')'):
            raise SystemExit('parentesis desparejos en %s.%s: %d vs %d' % (bp, k, body.count('('), body.count(')')))
        if not body.startswith('(fn %s ' % k):
            raise SystemExit('%s.%s no empieza con (fn %s' % (bp, k, k))


PLANB = {
    'SLoPrep': ''';; PLAN B de T23b (si BP_LovingFocus_V6_SC no queda estable): el Loving minimo de b1 con BP_MindDirector_SC Mode 1 sin
;; modificar; el guion le escribe EEGIn = foco calculado aca (cono de mirada hacia la ameba). El propio MindDirector lo mezcla
;; con su quietud (EEGWeight 0,6 de la instancia): sigue cargando solo cuando se mira Y se esta quieto. Se pierden el punto
;; guia y la luz de foco. Reemplaza SLoPrep y SLoMech del guion de b1 (las variables ya estan en spec_b1).
(fn SLoPrep ()
  %s)
''' % valid('(G MD)', '''(if (== (Class|BPMindDirectorSC|GetPhase (G MD)) 0)
  (Class|BPMindDirectorSC|SetStartDelay :self (G MD) :StartDelay (G HoldDelay)))
(Class|BPMindDirectorSC|SetEEGIn :self (G MD) :EEGIn 0.0)'''),
    'SLoMech': '''(fn SLoMech ()
  %s)
''' % valid('(G MD)', '''(bind cm (Game|GetPlayerCameraManager 0))
(bind main (Class|BPMindDirectorSC|GetMain (G MD)))
(bind d (Math|Vector|DotProduct (Math|Vector|Normalize (- (Transformation|GetActorLocation main) (Camera|GetCameraLocation cm))) (Math|Vector|GetForwardVector (Camera|GetCameraRotation cm))))
(bind look (>= d (Math|Trig|Cos(Degrees) (Class|BPMindDirectorSC|GetGazeOut (G MD)))))
(Class|BPMindDirectorSC|SetEEGIn :self (G MD) :EEGIn (select (or look (G AutoSim)) 1.0 0.0))
(if (and (>= (G Ph) 2) (Class|BPMindDirectorSC|GetStageDone (G MD)))
  (S StageDone true))'''),
}


if __name__ == '__main__':
    targets = {LF: (OUT[LF][0], OUT[LF][1]),
               GL: ({k: expand(v, GL) for k, v in G2.items()}, None),
               GA: ({k: expand(v, GA) for k, v in G3.items()}, None),
               'BP_Harp_SC': ({'Release': HARP_RELEASE}, None)}
    funcs = {}
    for b in B1.BPS + B2.BPS + SB.BPS:
        funcs.setdefault(b['name'], set()).update(f[0] for f in b['funcs'])
    paths = {b['name']: b['path'] for b in B1.BPS + SB.BPS}
    out = []
    for bp, (codes, evg) in targets.items():
        check(bp, codes)
        miss = [k for k in codes if k not in funcs[bp]]
        assert not miss, '%s: funciones sin estructura %s' % (bp, miss)
        d = os.path.join(HERE, 'dsl', bp)
        os.makedirs(d, exist_ok=True)
        for k, v in codes.items():
            open(os.path.join(d, k + '.dsl'), 'w', encoding='utf-8').write(v)
        e = {'bp': paths[bp] + '.' + bp, 'order': sorted(codes), 'codes': {k: strip_comments(codes[k]) for k in sorted(codes)}}
        if evg:
            open(os.path.join(d, 'EventGraph.dsl'), 'w', encoding='utf-8').write(evg)
            e['evg'] = evg
        out.append(e)
    if LF in targets:
        lf_missing = [f for f in funcs[LF] if f not in OUT[LF][0]]
        assert not lf_missing, 'LovingFocus sin codigo: %s' % lf_missing
    json.dump({'bps': out}, open(os.path.join(HERE, 'b3_dsl.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    pb = {k: expand(v, GL) for k, v in PLANB.items()}
    check(GL, pb)
    os.makedirs(os.path.join(HERE, 'planB_loving'), exist_ok=True)
    for k, v in pb.items():
        open(os.path.join(HERE, 'planB_loving', k + '.dsl'), 'w', encoding='utf-8').write(v)
    json.dump({'bps': [{'bp': paths[GL] + '.' + GL, 'order': sorted(pb), 'codes': {k: strip_comments(pb[k]) for k in sorted(pb)}}]},
              open(os.path.join(HERE, 'planB_loving', 'planB_dsl.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'reemplaza_de_b1': REPLACES}, open(os.path.join(HERE, 'reemplazos_b1.json'), 'w', encoding='utf-8'), indent=1)
    print('b3_dsl.json:', ', '.join('%s %d' % (o['bp'].split('.')[-1], len(o['order'])) for o in out), '| plan B:', len(pb))
