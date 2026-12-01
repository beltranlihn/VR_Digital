# patch_drift_1120.py (2026-11-20) - La corriente (Mode 0), pedido de Beltran tras probarla:
#  - cada amebita lleva su palabra; aparece solo dentro del rango seleccionable (SelDist);
#  - punto de mira delante de los ojos para apuntar (Reticle);
#  - al seleccionar, la palabra se va de la amebita y reaparece FIJA bajo la ameba (se van sumando);
#  - mientras llegan particulas la ameba crece un poco, sube su ruido y se ilumina (Recv); vibracion continua de los mandos;
#  - crecimiento suave: sin escalones de 1/24 ni de 1/48, latido con subida suave (PulseS).
# Aplica sobre mind_src.dsl (respaldo: mind_src_pre_1120.dsl) y build_mind.py (respaldo: build_mind_pre_1120.py).
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('mind_src.dsl', encoding='utf-8').read()
if 'MdCollect' in s:
    raise SystemExit('ya aplicado')


def rep(a, b):
    global s
    assert s.count(a) == 1, ('NO', a[:120])
    s = s.replace(a, b)


WP = ('(Math|Rotator|CombineRotators (Math|Rotator|MakeRotator :Roll 90.0 :Pitch 0.0 :Yaw 90.0) '
      '(Math|Rotator|MakeRotfromX (- %s (G EyeL))))')


def plane(v, sc, ind='    '):
    lines = [
        '(bind %s (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))' % v,
        '(Transformation|SetMobility %s "Movable")' % v,
        '(Transformation|SetAbsolute %s true true true)' % v,
        '(Components|StaticMesh|SetStaticMesh %s (G WordMesh))' % v,
        '(Collision|SetCollisionEnabled %s "NoCollision")' % v,
        '(Rendering|SetCastShadow %s false)' % v,
        '(Rendering|SetTranslucentSortPriority %s 110)' % v,
        '(Transformation|SetWorldScale3D %s (Math|Vector|MakeVector :X (* 4.0 (G %s)) :Y (G %s) :Z 1.0))' % (v, sc, sc),
        '(Rendering|SetVisibility %s false false)' % v]
    return ''.join(ind + l + '\n' for l in lines)


# --- MdBoot: palabra por amebita + punto de mira
rep('''    (Rendering|SetVisibility c false false)
    (Utilities|Array|Add (G MComp) c))''',
    '''    (Rendering|SetVisibility c false false)
    (Utilities|Array|Add (G MComp) c)
''' + plane('wc', 'MoteWordScale') + '''    (Rendering|Material|SetMaterial wc 0 (AR WordMats 0))
    (Utilities|Array|Add (G MWComp) wc)
    (Utilities|Array|Add (G MWord) 0)
    (Utilities|Array|Add (G MWTaken) -1.0)
    (Utilities|Array|Add (G MWVis) 0.0))''')
rep('''  (S WordComp w)
  (S WordAt -1.0)''', '''  (S WordComp w)
  (bind rt (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
  (Transformation|SetMobility rt "Movable")
  (Transformation|SetAbsolute rt true true true)
  (Components|StaticMesh|SetStaticMesh rt (G MoteMesh))
  (Rendering|Material|SetMaterial rt 0 (G MoteMat))
  (Collision|SetCollisionEnabled rt "NoCollision")
  (Rendering|SetCastShadow rt false)
  (Rendering|Material|SetScalarParameterValueonMaterials rt "Wob" 0.0)
  (Rendering|Material|SetVectorParameterValueonMaterials rt "Body" (Math|Conversions|ToVector(LinearColor) (G GlowCol)))
  (Rendering|Material|SetVectorParameterValueonMaterials rt "Rim" (Math|Conversions|ToVector(LinearColor) (G GlowCol)))
  (Rendering|Material|SetVectorParameterValueonMaterials rt "Glow" (Math|Conversions|ToVector(LinearColor) (G GlowCol)))
  (Rendering|SetVisibility rt false false)
  (S Reticle rt)
  (S Recv 0.0)
  (S PulseS 0.0)
  (S HapLast 0.0)
  (S HapNext 0.0)
  (S WordNext 0)
  (S WordAt -1.0)''')
# --- MdStep: Dt guardado + recoleccion (solo la corriente)
rep('''(fn MdStep (Dt)
  (S Clock (+ (G Clock) Dt))''', '''(fn MdStep (Dt)
  (S LastDt Dt)
  (S Clock (+ (G Clock) Dt))''')
rep('''  (CallFunction|MdWord)
  (Utilities|IsValid (G Fluid)''', '''  (CallFunction|MdWord)
  (if (== (G Mode) 0)
    (CallFunction|MdCollect :Dt Dt))
  (Utilities|IsValid (G Fluid)''')
# --- MdGaze: solo dentro del rango seleccionable
rep('''(and (>= d (Math|Trig|Cos(Degrees) (select (== i (G Target)) (G GazeOut) (G GazeDeg)))) (> d (G GBestDot)))))''',
    '''(and (and (>= d (Math|Trig|Cos(Degrees) (select (== i (G Target)) (G GazeOut) (G GazeDeg)))) (> d (G GBestDot))) (< (Math|Vector|Distance(Vector) (AR MPos i) (G EyeL)) (G SelDist)))))''')
# --- MdSpawn: su palabra
rep('''  (WR MLaunched I 0)
  (WR MLit I 0.0))''', '''  (WR MLaunched I 0)
  (WR MLit I 0.0)
  (bind pw (CallFunction|MdPick))
  (WR MWord I pw)
  (WR MWTaken I -1.0)
  (WR MWVis I 0.0)
  (Rendering|Material|SetMaterial (AR MWComp I) 0 (AR WordMats (AR MWord I))))''')
# --- MdDeliver: al primer paquete, la palabra se va a la ameba
rep('''    (WR MLaunched I (+ (AR MLaunched I) 1))
    (CallFunction|MdLaunch :I I))''', '''    (WR MLaunched I (+ (AR MLaunched I) 1))
    (CallFunction|MdLaunch :I I)
    (if (and (== (G Mode) 0) (< (AR MWTaken I) 0.0))
      (CallFunction|MdTake :I I)))''')
# --- MdDone: la palabra unica vieja solo fuera de la corriente
rep('''  (if (and (G Words) (> (Utilities|Array|Length (G WordMats)) 0))''',
    '''  (if (and (and (G Words) (not (== (G Mode) 0))) (> (Utilities|Array|Length (G WordMats)) 0))''')
# --- MdMote: posicion una vez + palabra
rep('''  (Rendering|SetVisibility c (and (> st 0) (> sz 0.0005)) false)
  (if (> st 0)
    (bind sd (* 6.2831853 (AR MSeed I)))
    (Transformation|SetWorldLocation c (+ (AR MPos I) (Math|Vector|MakeVector :X 0.0 :Y (* (G SwayAmp) (Math|Trig|Sin(Radians) (+ (* 0.37 (G Clock)) sd))) :Z (* (* 0.6 (G SwayAmp)) (Math|Trig|Sin(Radians) (+ (* 0.29 (G Clock)) (* 1.7 sd)))))))''',
    '''  (Rendering|SetVisibility c (and (> st 0) (> sz 0.0005)) false)
  (bind sd (* 6.2831853 (AR MSeed I)))
  (bind ml (+ (AR MPos I) (Math|Vector|MakeVector :X 0.0 :Y (* (G SwayAmp) (Math|Trig|Sin(Radians) (+ (* 0.37 (G Clock)) sd))) :Z (* (* 0.6 (G SwayAmp)) (Math|Trig|Sin(Radians) (+ (* 0.29 (G Clock)) (* 1.7 sd)))))))
  (if (== (G Mode) 0)
    (CallFunction|MdMoteWord :I I :P ml :Sz sz))
  (if (> st 0)
    (Transformation|SetWorldLocation c ml)''')
# --- MdPackets: cuenta lo que vuela; el toque por paquete solo fuera de la corriente (alli vibra continuo)
rep('''(fn MdPackets (Dt)
  (bind mc (Transformation|GetActorLocation :self (G Main)))''', '''(fn MdPackets (Dt)
  (S InFlight 0)
  (bind mc (Transformation|GetActorLocation :self (G Main)))''')
rep('''    (if (== st 1)
      (bind t (Math|Float|Clamp(Float) (/ (- (G Clock) (AR PAt j)) (Math|Float|Max(Float) (G FlyTime) 0.1))))''',
    '''    (if (== st 1)
      (S InFlight (+ (G InFlight) 1))
      (bind t (Math|Float|Clamp(Float) (/ (- (G Clock) (AR PAt j)) (Math|Float|Max(Float) (G FlyTime) 0.1))))''')
rep('''        (bind pc (Game|GetPlayerController 0))
        (Utilities|IsValid pc
          (:"Is Valid"
            (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (G HapticEffect) :Hand "Left" :Scale (G HapticScale))
            (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (G HapticEffect) :Hand "Right" :Scale (G HapticScale)))))''',
    '''        (if (not (== (G Mode) 0))
          (CallFunction|MdPulseHaptic)))''')
# --- MdMain: recibir (crece, ruido y luz mientras llegan), latido con subida suave, sin escalones visibles
rep('''      (S Pulse (* (G Pulse) (Math|Float|Clamp(Float) (- 1.0 (/ Dt (Math|Float|Max(Float) (G PulseDecay) 0.05))))))
      (bind e0 (G Charge))''', '''      (S Pulse (* (G Pulse) (Math|Float|Clamp(Float) (- 1.0 (/ Dt (Math|Float|Max(Float) (G PulseDecay) 0.05))))))
      (S PulseS (Math|Interpolation|FInterpTo :Current (G PulseS) :Target (G Pulse) :DeltaTime Dt :InterpSpeed 9.0))
      (bind ron (or (> (G InFlight) 0) (and (>= (G Target) 0) (== (G Phase) 1))))
      (S Recv (Math|Float|Clamp(Float) (+ (G Recv) (* Dt (select ron (G RecvRise) (- 0.0 (G RecvFall)))))))
      (bind rs (CallFunction|MdSS :A 0.0 :B 1.0 :X (G Recv)))
      (bind e0 (G Charge))''')
rep('''      (bind ps (G Pulse))''', '''      (bind ps (G PulseS))''')
rep('''      (bind sc (* rb (* (Math|Float|Lerp (G MainScaleLo) (G MainScaleHi) e) (+ 1.0 (* (G PulseScale) ps)))))
      (bind ns (Math|Float|Max(Float) (G LifeSteps) 1.0))
      (bind qe (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* e ns))) ns))
      (bind ml (+ 1.0 (* (- (G AwakeLife) 1.0) qe)))
      (bind mk (+ 1.0 (* (- (G AwakeCurl) 1.0) qe)))''',
    '''      (bind sc (* rb (* (Math|Float|Lerp (G MainScaleLo) (G MainScaleHi) e) (+ (+ 1.0 (* (G PulseScale) ps)) (* (G RecvScale) rs)))))
      (bind ns (Math|Float|Max(Float) (G LifeSteps) 1.0))
      (bind ml (+ 1.0 (* (- (G AwakeLife) 1.0) e)))
      (bind mk (+ 1.0 (* (- (G AwakeCurl) 1.0) e)))''')
rep('''      (Class|BPLovingCellSC|SetNoiseAmount :self c :NoiseAmount (Math|Float|Min(Float) (* lN ml) 2.0))
      (Class|BPLovingCellSC|SetStrandCurl :self c :StrandCurl (Math|Float|Min(Float) (* lK mk) 2.0))
      (Class|BPLovingCellSC|SetOrganicMotion :self c :OrganicMotion (* lM ml))''',
    '''      (Class|BPLovingCellSC|SetNoiseAmount :self c :NoiseAmount (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* ns (Math|Float|Min(Float) (* (* lN ml) (+ 1.0 (* (G RecvNoise) rs))) 2.0)))) ns))
      (Class|BPLovingCellSC|SetStrandCurl :self c :StrandCurl (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* ns (Math|Float|Min(Float) (* lK mk) 2.0)))) ns))
      (Class|BPLovingCellSC|SetOrganicMotion :self c :OrganicMotion (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* ns (* (* lM ml) (+ 1.0 (* (* 0.5 (G RecvNoise)) rs)))))) ns))''')
rep('''      (bind L (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* 48.0 (+ e (* (G PulseLight) ps))))) 48.0))
      (if (> (Math|Float|Absolute(Float) (- L (G LightP))) 0.004)''',
    '''      (bind L (+ (+ e (* (G PulseLight) ps)) (* (G RecvLight) rs)))
      (if (> (Math|Float|Absolute(Float) (- L (G LightP))) (G LightTol))''')
# --- funciones nuevas
s += '''
;;@ MdPick
;; La palabra de una amebita nueva: la siguiente de WordMats (en orden) que todavia no se recogio; si ya estan todas, la siguiente.
(fn MdPick ()
  (bind nw (Math|Integer|Max(Integer) (Utilities|Array|Length (G WordMats)) 1))
  (S PickW -1)
  (for k (range nw)
    (bind w0 (+ (G WordNext) k))
    (bind w (select (>= w0 nw) (- w0 nw) w0))
    (if (and (< (G PickW) 0) (not (Utilities|Array|ContainsItem (G CollW) w)))
      (S PickW w)))
  (if (< (G PickW) 0)
    (S PickW (G WordNext)))
  (S WordNext (select (>= (+ (G PickW) 1) nw) 0 (+ (G PickW) 1)))
  (return (G PickW)))

;;@ MdTake
;; La corriente: al seleccionar la amebita I (su primer paquete), su palabra se apaga (MdMoteWord) y, si no estaba, se suma a
;; las palabras fijas bajo la ameba: grilla de CollPerRow por fila (centro, izquierda, derecha), CollDown cm bajo el centro
;; de la ameba, filas cada CollRowH cm. Aparece cuando llega el primer paquete (FlyTime).
(fn MdTake (I)
  (WR MWTaken I (G Clock))
  (bind w (AR MWord I))
  (if (not (Utilities|Array|ContainsItem (G CollW) w))
    (bind kf (Math|Conversions|ToFloat(Integer) (Utilities|Array|Length (G CollW))))
    (bind npf (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G CollPerRow) 1)))
    (bind rowf (- (/ kf npf) (Math|Float|Fraction (/ kf npf))))
    (bind col (- kf (* rowf npf)))
    (bind off (select (< col 0.5) 0.0 (select (< col 1.5) -1.0 1.0)))
    (bind rt (Math|Vector|GetRightVector (Math|Rotator|MakeRotfromX (Math|Vector|Normalize (- (G MainHome) (G EyePos))))))
    (bind p (+ (+ (G MainHome) (* rt (* off (G CollColW)))) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (- 0.0 (+ (G CollDown) (* rowf (G CollRowH)))))))
''' + plane('c', 'CollScale') + '''    (Rendering|Material|SetMaterial c 0 (AR WordMats w))
    (Transformation|SetWorldLocation c p)
    (Utilities|Array|Add (G CollPos) p)
    (Utilities|Array|Add (G CollComp) c)
    (Utilities|Array|Add (G CollAt) (+ (G Clock) (G FlyTime)))
    (Utilities|Array|Add (G CollW) w)))

;;@ MdMoteWord
;; La corriente: la palabra de la amebita I, sobre ella (MoteWordUp cm encima de su borde), mirando a los ojos. Aparece solo
;; dentro del rango seleccionable (SelDist, ya aparecida, sin tomar) con el barrido en WordIn s; se borra al salir del rango;
;; al tomarla se disuelve en 0,6 s (y reaparece fija bajo la ameba: MdTake/MdCollect).
(fn MdMoteWord (I P Sz)
  (bind c (AR MWComp I))
  (bind tk (AR MWTaken I))
  (bind inr (and (and (== (AR MState I) 1) (< tk 0.0)) (and (>= (- (G Clock) (AR MBorn I)) (G AppearTime)) (< (Math|Vector|Distance(Vector) (AR MPos I) (G EyeL)) (G SelDist)))))
  (WR MWVis I (Math|Float|Clamp(Float) (+ (AR MWVis I) (* (/ (G LastDt) (Math|Float|Max(Float) (G WordIn) 0.1)) (select inr 1.0 -1.5)))))
  (bind vis (AR MWVis I))
  (bind out (select (< tk 0.0) 0.0 (Math|Float|Clamp(Float) (/ (- (G Clock) tk) 0.6))))
  (bind on (and (> vis 0.01) (< out 0.999)))
  (Rendering|SetVisibility c on false)
  (if on
    (bind wl (+ P (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (+ (* Sz 50.0) (G MoteWordUp)))))
    (Transformation|SetWorldLocationAndRotation c wl ''' + (WP % 'wl') + ''')
    (Rendering|Material|SetScalarParameterValueonMaterials c "Reveal" vis)
    (Rendering|Material|SetScalarParameterValueonMaterials c "Out" out)
    (Rendering|Material|SetScalarParameterValueonMaterials c "LT" (- (G Clock) (AR MBorn I)))))

;;@ MdCollect
;; La corriente, cada cuadro: las palabras fijas bajo la ameba (aparecen con el barrido), el punto de mira (ReticleDist cm
;; delante de los ojos, crece y brilla con una amebita apuntada; solo durante la etapa; bShowReticle) y la vibracion continua
;; mientras la ameba recibe (HapAmp x Recv, reenviada cada 0,08 s: en OpenXR un valor de vibracion dura poco).
(fn MdCollect (Dt)
  (for k (range (Utilities|Array|Length (G CollComp)))
    (bind c (AR CollComp k))
    (bind t (- (G Clock) (AR CollAt k)))
    (Rendering|SetVisibility c (>= t 0.0) false)
    (if (>= t 0.0)
      (bind p (AR CollPos k))
      (Transformation|SetWorldLocationAndRotation c p ''' + (WP % 'p') + ''')
      (Rendering|Material|SetScalarParameterValueonMaterials c "Reveal" (Math|Float|Clamp(Float) (/ t (Math|Float|Max(Float) (G WordIn) 0.1))))
      (Rendering|Material|SetScalarParameterValueonMaterials c "Out" 0.0)
      (Rendering|Material|SetScalarParameterValueonMaterials c "LT" t)))
  (bind rt (G Reticle))
  (S RetLit (Math|Interpolation|FInterpTo :Current (G RetLit) :Target (select (>= (G Target) 0) 1.0 0.0) :DeltaTime Dt :InterpSpeed 8.0))
  (Rendering|SetVisibility rt (and (G ShowReticle) (== (G Phase) 1)) false)
  (Transformation|SetWorldLocation rt (+ (G EyeL) (* (G EyeF) (G ReticleDist))))
  (Transformation|SetWorldScale3D rt (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (* (G ReticleSize) (+ 1.0 (* 0.5 (G RetLit))))))
  (Rendering|Material|SetScalarParameterValueonMaterials rt "Lit" (+ 0.5 (* 0.5 (G RetLit))))
  (bind a0 (* (G HapAmp) (CallFunction|MdSS :A 0.0 :B 1.0 :X (G Recv))))
  (bind a2 (select (< a0 0.02) 0.0 a0))
  (if (or (and (> a2 0.0) (>= (G Clock) (G HapNext))) (and (<= a2 0.0) (> (G HapLast) 0.0)))
    (S HapLast a2)
    (S HapNext (+ (G Clock) 0.08))
    (CallFunction|MdHaptic :A a2)))

;;@ MdHaptic
;; Vibracion continua de los dos mandos con amplitud A (0 la apaga). Funcion aparte por el IsValid (ver MdCam).
(fn MdHaptic (A)
  (bind pc (Game|GetPlayerController 0))
  (Utilities|IsValid pc
    (:"Is Valid"
      (Game|Feedback|SetHapticsbyValue pc (G HapFreq) A)
      (Game|Feedback|SetHapticsbyValue pc (G HapFreq) A "Right"))))

;;@ MdPulseHaptic
;; El toque por paquete de Aguas quietas y La linterna (como antes). Funcion aparte por el IsValid.
(fn MdPulseHaptic ()
  (bind pc (Game|GetPlayerController 0))
  (Utilities|IsValid pc
    (:"Is Valid"
      (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (G HapticEffect) :Hand "Left" :Scale (G HapticScale))
      (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (G HapticEffect) :Hand "Right" :Scale (G HapticScale)))))
'''
open('mind_src.dsl', 'w', encoding='utf-8').write(s)

b = open('build_mind.py', encoding='utf-8').read()
a = "        + z('WordComp', SMC, False) + z('bStageDone', 'bool', False))"
assert b.count(a) == 1
b = b.replace(a, """        + z('WordComp', SMC, False) + z('bStageDone', 'bool', False)
        # 2026-11-20, La corriente: palabras por amebita, punto de mira, palabras fijas, recibir, vibracion continua
        + k('E-Corriente', 'SelDist ReticleDist ReticleSize MoteWordScale MoteWordUp CollScale CollDown CollColW CollRowH '
                           'RecvRise RecvFall RecvScale RecvNoise RecvLight HapAmp HapFreq LightTol')
        + [('CollPerRow', 'int', 'E-Corriente', True, False), ('bShowReticle', 'bool', 'E-Corriente', True, False)]
        + z('MWComp CollComp', SMC, True) + z('MWord CollW', 'int', True) + z('MWTaken MWVis CollAt', F, True)
        + z('CollPos', 'Vector', True) + z('Reticle', SMC, False)
        + z('Recv PulseS HapLast HapNext RetLit LastDt', F, False) + z('InFlight WordNext PickW', 'int', False))""")
a = "    ('MdWord', []), ('MdSound', [('Snd', SND, True), ('Vol', F, True), ('Pitch', F, True)]),\n]"
assert b.count(a) == 1
b = b.replace(a, """    ('MdWord', []), ('MdSound', [('Snd', SND, True), ('Vol', F, True), ('Pitch', F, True)]),
    ('MdPick', [('ReturnValue', 'int', False)]), ('MdTake', [('I', 'int', True)]),
    ('MdMoteWord', [('I', 'int', True), ('P', 'Vector', True), ('Sz', F, True)]), ('MdCollect', [('Dt', F, True)]),
    ('MdHaptic', [('A', F, True)]), ('MdPulseHaptic', []),
]""")
open('build_mind.py', 'w', encoding='utf-8').write(b)
print('ok')
