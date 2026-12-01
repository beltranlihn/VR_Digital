;; BP_AlmaLab_SC (2026-11-21) - fuente de los grafos. Macros (las expande build_almalab.py):
;;   (G x) lee la variable x · (S x v) la escribe · (AR x i) elemento i · (WR x i v) escribe el elemento i
;;   (SS a b x) smoothstep · (FOL cur tgt a r dt) seguidor de audio.js · (FEAT i t k) rasgo k del clip i en el tiempo t
;;   (MLC r g b a) LinearColor · (SETC comp "Param" lc) parametro float4 del material del componente
;; Regla del DSL que se esquiva asi: los literales numericos pasados a funciones PROPIAS se pierden (dsl.md trampa 4):
;; ninguna funcion propia recibe un literal; las curvas van en linea.

;;@ EventGraph
(event EventBeginPlay
  (CallFunction|LabBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|LabTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))

;;@ UserConstructionScript
(fn ConstructionScript ()
  (CallFunction|LabPushStatic)
  (Transformation|SetRelativeLocation (G Body) (AR points 0))
  (Transformation|SetRelativeScale3D (G Body) (Math|Vector|MakeVector (G size) (G size) (G size)))
  (Transformation|SetRelativeLocation (G Motes) (AR points 0))
  (Transformation|SetRelativeScale3D (G Motes) (Math|Vector|MakeVector (G size) (G size) (G size))))

;;@ LabBoot
(fn LabBoot ()
  (CallFunction|LabCmdLine)
  (S VoIdx -1)
  (S SfxIdx -1)
  (S LastOnset -99.0)
  (S VoFade 1.0)
  (S VoFadeRate 0.0)
  (S PointIdx 0)
  (S Pos (AR points 0))
  (S PScale (AR pointScales 0))
  (S Present (G StartPresent))
  (S Task 0)
  (S NextTask 0)
  (S SDir (Math|Vector|MakeVector 0.0 0.0 1.0))
  (S LDir (Math|Vector|MakeVector 0.0 0.0 1.0))
  (S Prev (Math|Transform|TransformLocation (Transformation|GetActorTransform) (AR points 0)))
  (CallFunction|LabPushStatic)
  (Utilities|Array|Clear (G RipAge))
  (Utilities|Array|Clear (G RipStr))
  (Utilities|Array|Clear (G RipOx))
  (Utilities|Array|Clear (G RipOy))
  (Utilities|Array|Clear (G RipAmp))
  (for i (range 8)
    (Utilities|Array|Add (G RipAge) 99.0)
    (Utilities|Array|Add (G RipStr) 0.0)
    (Utilities|Array|Add (G RipOx) 0.0)
    (Utilities|Array|Add (G RipOy) 0.0)
    (Utilities|Array|Add (G RipAmp) 0.0)))

;;@ LabPushStatic
;; Perillas -> material (cada cuadro, asi un cambio en el panel de detalles se ve en PIE). Nombres del preset TestAlma.
(fn LabPushStatic ()
  (bind b (G Body))
  (bind m (G Motes))
  (bind ce (Math|Trig|Cos(Degrees) (G lightEl)))
  (SETC b "Shape" (MLC (G shapeAmp) (G shapeFreq) (G detail) (G warp)))
  (SETC m "Shape" (MLC (G shapeAmp) (G shapeFreq) (G detail) (G warp)))
  (SETC b "ShapeB" (MLC (G seed) 0.0 0.0 0.0))
  (SETC m "ShapeB" (MLC (G seed) 0.0 0.0 0.0))
  (SETC b "VA" (MLC (G rippleAmp) (/ 1.0 (Math|Float|Max(Float) (G rippleWidth) 0.02)) (G frontBulge) (G bodySwell)))
  (SETC m "VA" (MLC (G rippleAmp) (/ 1.0 (Math|Float|Max(Float) (G rippleWidth) 0.02)) (G frontBulge) (G bodySwell)))
  (SETC b "VA2" (MLC (G shiver) (G shiverFreq) (G normalSoft) 0.0))
  (SETC m "VA2" (MLC (G shiver) (G shiverFreq) (G normalSoft) 0.0))
  (SETC b "LightDir" (MLC (* (neg (Math|Trig|Cos(Degrees) (G lightAz))) ce) (* (Math|Trig|Sin(Degrees) (G lightAz)) ce) (Math|Trig|Sin(Degrees) (G lightEl)) (G wrap)))
  (SETC b "Ramp" (MLC (G midPos) (G termPos) (G termWidth) (G termStr)))
  (SETC b "Surf" (MLC (G cavity) (G rimPow) (G rimStr) (G ambAmt)))
  (SETC b "Surf2" (MLC (G sheen) (G dither) (G voiceTint) (G voiceRim)))
  (SETC b "cLight" (G cLight))
  (SETC b "cMid" (G cMid))
  (SETC b "cShadow" (G cShadow))
  (SETC b "cTerm" (G cTerm))
  (SETC b "cRim" (G cRim))
  (SETC b "cAmbTop" (G cAmbTop))
  (SETC b "cAmbBot" (G cAmbBot))
  (SETC b "cVoice" (G cVoice))
  (SETC m "Mote" (MLC (G moteSize) (G moteAlpha) (G moteVoice) (G moteSpread)))
  (SETC m "cMote" (G cMote))
  (SETC m "cMote2" (G cMote2)))

;;@ LabTick
(fn LabTick (Dt)
  (CallFunction|LabAnchor)
  (CallFunction|LabAudio :Dt Dt)
  (CallFunction|LabAnim :Dt Dt)
  (CallFunction|LabMotion :Dt Dt)
  (CallFunction|LabPlace)
  (CallFunction|LabPushStatic)
  (CallFunction|LabRipples :Dt Dt)
  (CallFunction|LabRipA)
  (CallFunction|LabPerf :Dt Dt))

;;@ LabAnchor
;; El origen del actor = el CENTRO de la cabeza una sola vez (0,6 s despues de arrancar): los puntos del web son relativos al
;; asiento. Despues Alma no sigue a la cabeza.
(fn LabAnchor ()
  (if (and (G AnchorToHead) (and (not (G Anchored)) (> (Utilities|Time|GetGameTimeinSeconds) 0.6)))
    (Transformation|SetActorLocation :NewLocation (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)))
    (S Anchored true)
    (S Prev (Math|Transform|TransformLocation (Transformation|GetActorTransform) (G Pos)))))

;;@ LabAudio
;; audio.js: curva 1-e^(-gain*sqrt(rms)), seguidores attack/release, silabas con dos seguidores (rapido 8/60 ms, lento 160/300 ms)
(fn LabAudio (Dt)
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (S VoT (+ (G VoT) Dt))
  (S SfxT (+ (G SfxT) Dt))
  (S VoFade (Math|Float|Max(Float) 0.0 (- (G VoFade) (* Dt (G VoFadeRate)))))
  (S TmpRms (* (FEAT (G VoIdx) (G VoT) 0) (G VoFade)))
  (S TmpTgt (- 1.0 (Math|Float|Exp (neg (* (G gain) (Math|Float|Sqrt (G TmpRms)))))))
  (S Env (FOL (G Env) (G TmpTgt) (G attack) (G release) Dt))
  (S Fast (FOL (G Fast) (G TmpTgt) 0.008 0.06 Dt))
  (S Slow (FOL (G Slow) (G TmpTgt) 0.16 0.3 Dt))
  (S TmpHb (* (* (FEAT (G VoIdx) (G VoT) 3) (G highGain)) (select (> (G TmpRms) 0.0001) 1.0 0.0)))
  (S High (FOL (G High) (G TmpHb) 0.02 0.15 Dt))
  (S TmpRms (* (FEAT (G SfxIdx) (G SfxT) 0) (G SfxGain)))
  (S SfxEnv (FOL (G SfxEnv) (- 1.0 (Math|Float|Exp (* -3.0 (Math|Float|Sqrt (G TmpRms))))) 0.03 0.25 Dt))
  (S ShapeT (+ (G ShapeT) (+ (* (* Dt (G shapeSpeed)) (+ 1.0 (* (G speedBoost) (* (G Env) (G react))))) (* (* Dt (G SfxEnv)) (G sfxDrive)))))
  (S PtT (+ (G PtT) (* (* Dt (G moteSpeed)) (+ 1.0 (* (* (* (G Env) (G react)) (G moteVoice)) 0.6)))))
  (S FloatT (+ (G FloatT) Dt))
  (S Clock (select (> (G Clock) 3600.0) (- (G Clock) 3600.0) (+ (G Clock) Dt)))
  (S TmpRise (- (G Fast) (G Slow)))
  (if (and (> (G TmpRise) (G onsetThresh)) (and (> (- now (G LastOnset)) (G onsetGap)) (> (G Fast) 0.12)))
    (S LastOnset now)
    (CallFunction|LabSpawn :Str (Math|Float|Min(Float) 1.0 (+ 0.35 (* (G TmpRise) 3.0)))))
  (CallFunction|LabClipEnd))

;;@ LabClipEnd
(fn LabClipEnd ()
  (if (>= (G VoIdx) 0)
    (if (>= (* (G VoT) 60.0) (Math|Conversions|ToFloat(Integer) (AR featFrames (G VoIdx))))
      (S VoIdx -1)))
  (if (>= (G SfxIdx) 0)
    (if (>= (* (G SfxT) 60.0) (Math|Conversions|ToFloat(Integer) (AR featFrames (G SfxIdx))))
      (S SfxIdx -1))))

;;@ LabSpawn
;; Cada silaba suelta un anillo desde un punto al azar cerca de la cara que te mira (main.js). Hasta 8 a la vez (el mas viejo se pisa).
(fn LabSpawn (Str)
  (S TmpA (* (Math|Random|RandomFloat) 6.2831853))
  (S TmpR (+ 0.12 (* (Math|Random|RandomFloat) 0.3)))
  (WR RipAge (G RipHead) 0.0)
  (WR RipStr (G RipHead) Str)
  (WR RipOx (G RipHead) (* (Math|Trig|Cos(Radians) (G TmpA)) (G TmpR)))
  (WR RipOy (G RipHead) (* (* (Math|Trig|Sin(Radians) (G TmpA)) (G TmpR)) 0.7))
  (S RipHead (Math|Integer|%(Integer) (+ (G RipHead) 1) 8)))

;;@ LabAnim
;; anim.js: Bloom (entrada), Exhale (salida), Glide (viaje). x = t / duracion.
;; inStyle "exhale_rev" (Beltran, visor 11-21): la entrada es el Exhale al reves: las curvas de salida con x de 1 a 0, en outDur.
;; TmpXe = la x que leen las curvas de salida (1 - x en esa entrada); bOutCurve = usa las curvas de salida (salida o entrada al reves).
(fn LabAnim (Dt)
  (S TaskT (+ (G TaskT) Dt))
  (S InRev (Utilities|String|EqualExactly(String) (G inStyle) "exhale_rev"))
  (S TmpX (Math|Float|Clamp(Float) (/ (G TaskT) (Math|Float|Max(Float) (select (== (G Task) 1) (select (G InRev) (G outDur) (G inDur)) (select (== (G Task) 2) (G outDur) (G moveDur))) 0.01))))
  (S OutCurve (or (== (G Task) 2) (and (== (G Task) 1) (G InRev))))
  (S TmpXe (select (and (== (G Task) 1) (G InRev)) (- 1.0 (G TmpX)) (G TmpX)))
  (bind x (G TmpX))
  (bind xi (- 1.0 (G TmpX)))
  (bind xe (G TmpXe))
  (bind xo (/ (- (G TmpXe) 0.24) 0.76))
  (bind e (select (< x 0.5) (* 4.0 (* x (* x x))) (- 1.0 (/ (* (- 2.0 (* 2.0 x)) (* (- 2.0 (* 2.0 x)) (- 2.0 (* 2.0 x)))) 2.0))))
  (if (== (G Task) 3)
    (S Pos (Math|Vector|Lerp(Vector) (G From) (G To) e))
    (S PScale (+ (G S0) (* (- (G S1) (G S0)) e))))
  (bind wd (* 10.5 (Math|Float|Sqrt (- 1.0 (* 0.36 0.36)))))
  (bind spr (- 1.0 (* (Math|Float|Exp (* (neg (* 0.36 10.5)) x)) (+ (Math|Trig|Cos(Radians) (* wd x)) (* (/ (* 0.36 10.5) wd) (Math|Trig|Sin(Radians) (* wd x)))))))
  (bind scIn (Math|Float|Max(Float) 0.0 (select (<= x 0.0) 0.0 spr)))
  (bind scOut (select (< xe 0.24) (+ 1.0 (* 0.12 (Math|Trig|Sin(Radians) (* (/ xe 0.24) 1.5707963)))) (* 1.12 (- 1.0 (* xo (* xo xo))))))
  (bind pres (select (G Present) 1.0 0.0))
  (S Scale (* (G PScale) (select (G OutCurve) scOut (select (== (G Task) 1) scIn pres))))
  (S Excite (* (G exciteAmt) (select (G OutCurve) (* 0.9 xe) (select (== (G Task) 1) (* 2.4 (* xi xi)) 0.0))))
  (S Lift (select (G OutCurve) (* 0.5 (* xe xe)) (select (== (G Task) 1) (* 0.55 (* xi (* xi xi))) 0.0)))
  (S Presence (select (G OutCurve) (- 1.0 (SS 0.35 1.0 xe)) (select (== (G Task) 1) (SS 0.0 0.55 x) pres)))
  (if (and (!= (G Task) 0) (>= (G TmpX) 1.0))
    (CallFunction|LabFinish)))

;;@ LabFinish
(fn LabFinish ()
  (if (== (G Task) 2)
    (S Present false))
  (if (== (G Task) 3)
    (S Pos (G To))
    (S PScale (G S1)))
  (S Task 0)
  (S TmpK (G NextTask))
  (S NextTask 0)
  (CallFunction|LabQueued))

;;@ LabQueued
(fn LabQueued ()
  (if (== (G TmpK) 1)
    (CallFunction|GoAppear))
  (if (== (G TmpK) 2)
    (CallFunction|GoDisappear))
  (if (== (G TmpK) 3)
    (CallFunction|GoMove)))

;;@ LabMotion
;; Movimiento secundario (anim.js): resorte del estiramiento (volumen constante) y de la gota, desde la velocidad.
(fn LabMotion (Dt)
  (bind pw (Math|Transform|TransformLocation (Transformation|GetActorTransform) (G Pos)))
  (S TmpSp (/ (Math|Vector|VectorLength (- pw (G Prev))) (* Dt 100.0)))
  (if (> (G TmpSp) 0.05)
    (S SDir (Math|Vector|Normalize (- pw (G Prev))))
    (S LDir (Math|Vector|Normalize (- pw (G Prev)))))
  (S Prev pw)
  (bind w (* 6.2831853 (G springFreq)))
  (bind z (G springDamp))
  (S KV (+ (G KV) (* (- (* (* w w) (- (Math|Float|Min(Float) (G stretchMax) (* (G TmpSp) (G stretchGain))) (G K))) (* (* 2.0 z) (* w (G KV)))) Dt)))
  (S K (+ (G K) (* (G KV) Dt)))
  (S LagV (+ (G LagV) (* (- (* (* (* w w) 0.5) (- (Math|Float|Min(Float) 0.5 (* (G TmpSp) (G lagAmt))) (G LagA))) (* (* (* 2.0 z) w) (* 0.7 (G LagV)))) Dt)))
  (S LagA (+ (G LagA) (* (G LagV) Dt)))
  ;; quieta, los resortes se apagan del todo: k = 0 y lag = 0 hacen que el shader saltee place() (ramas uniformes)
  (if (and (< (Math|Float|Absolute(Float) (G K)) 0.0001) (< (Math|Float|Absolute(Float) (G KV)) 0.001))
    (S K 0.0)
    (S KV 0.0))
  (if (and (< (Math|Float|Absolute(Float) (G LagA)) 0.0001) (< (Math|Float|Absolute(Float) (G LagV)) 0.001))
    (S LagA 0.0)
    (S LagV 0.0)))

;;@ LabPlace
;; Flotar y balanceo (formula de M_Alma, igual que main.js) en el ACTOR (no en el WPO): asi los bounds y la direccion a la
;; cabeza son exactos. Empuja los parametros dinamicos del cuerpo y de las motas. La cara que te mira = centro de la cabeza.
(fn LabPlace ()
  (bind T (G FloatT))
  (bind A (G floatAmt))
  (bind FS (G floatSpeed))
  (bind RS (G rotSpeed))
  (bind RA (G rotAmt))
  (bind sd (G seed))
  (bind off (Math|Vector|MakeVector (* (* A 0.99) (Math|Trig|Sin(Radians) (+ (* T FS) sd))) (* (* A 0.94) (Math|Trig|Sin(Radians) (+ (* (* T FS) 1.37) (* sd 2.1)))) (* (* A 1.08) (Math|Trig|Sin(Radians) (+ (* (* T FS) 0.73) (* sd 3.7))))))
  (bind ax (Math|Vector|MakeVector (neg (* (* RA 0.83) (Math|Trig|Sin(Radians) (+ (* (* T RS) 0.61) (* sd 2.4))))) (* (* RA 1.33) (Math|Trig|Sin(Radians) (+ (* (* T RS) 0.83) sd))) (* (* RA 0.83) (Math|Trig|Sin(Radians) (+ (* (* T RS) 1.19) (* sd 1.6))))))
  (bind rot (Math|Vector|RotatorfromAxisandAngle (Math|Vector|Normalize ax) (Math|Vector|VectorLength ax)))
  (bind pw (+ (Math|Transform|TransformLocation (Transformation|GetActorTransform) (G Pos)) off))
  (bind b (G Body))
  (bind m (G Motes))
  (S TmpS (* (G size) (Math|Float|Max(Float) (G Scale) 0.0005)))
  (Transformation|SetWorldLocationAndRotation b pw rot)
  (Transformation|SetWorldScale3D b (Math|Vector|MakeVector (G TmpS) (G TmpS) (G TmpS)))
  (Rendering|SetVisibility b (> (G Scale) 0.001))
  (S TmpMs (* (G size) (Math|Float|Max(Float) (G PScale) 0.01)))
  (Transformation|SetWorldLocationAndRotation m pw rot)
  (Transformation|SetWorldScale3D m (Math|Vector|MakeVector (G TmpMs) (G TmpMs) (G TmpMs)))
  (Rendering|SetVisibility m (> (G Presence) 0.001))
  (bind cm (Game|GetPlayerCameraManager 0))
  (S VdirW (Math|Vector|Normalize (- (Camera|GetCameraLocation cm) pw)))
  (bind bt (Transformation|GetWorldTransform b))
  (bind vl (Math|Transform|InverseTransformDirection bt (G VdirW)))
  (bind sl (Math|Transform|InverseTransformDirection bt (G SDir)))
  (bind ll (Math|Transform|InverseTransformDirection bt (G LDir)))
  (bind au (MLC (Math|Float|Min(Float) 1.6 (* (G Env) (G react))) (G velvet) 0.0 (Math|Float|Min(Float) 1.5 (* (G High) (G react)))))
  (SETC b "Vdir" (MLC (.x vl) (.y vl) (.z vl) (G grainScale)))
  (SETC m "Vdir" (MLC (.x vl) (.y vl) (.z vl) (G grainScale)))
  (SETC b "Stretch" (MLC (.x sl) (.y sl) (.z sl) (G K)))
  (SETC m "Stretch" (MLC (.x sl) (.y sl) (.z sl) (G K)))
  (SETC b "Lag" (MLC (.x ll) (.y ll) (.z ll) (Math|Float|Max(Float) 0.0 (G LagA))))
  (SETC m "Lag" (MLC (.x ll) (.y ll) (.z ll) (Math|Float|Max(Float) 0.0 (G LagA))))
  (SETC b "DynA" (MLC (G ShapeT) (G Clock) (+ (G Excite) (* (* (G SfxEnv) (G sfxDrive)) 0.8)) 1.0))
  (SETC m "DynA" (MLC (G ShapeT) (G Clock) (+ (G Excite) (* (* (G SfxEnv) (G sfxDrive)) 0.8)) 1.0))
  (SETC b "DynB" (MLC (G Lift) (G rough) (G shadowLift) (G grain)))
  (SETC b "Audio" au)
  (SETC m "Audio" au)
  (SETC m "MoteB" (MLC (G PtT) (G Clock) (G Presence) (G moteCount)))
  (bind mt (Transformation|GetWorldTransform m))
  (bind crot (Camera|GetCameraRotation cm))
  (bind br (* (Math|Transform|InverseTransformDirection mt (Math|Vector|GetRightVector crot)) (/ 100.0 (G TmpMs))))
  (bind bu (* (Math|Transform|InverseTransformDirection mt (Math|Vector|GetUpVector crot)) (/ 100.0 (G TmpMs))))
  (SETC m "BillR" (MLC (.x br) (.y br) (.z br) 0.0))
  (SETC m "BillU" (MLC (.x bu) (.y bu) (.z bu) 0.0)))

;;@ LabRipples
;; Lo constante por anillo se calcula aca, no 10.000 veces en la GPU: origen (local), frente y amplitud.
(fn LabRipples (Dt)
  (bind V (G VdirW))
  (bind ur (Math|Vector|Normalize (Math|Vector|CrossProduct (Math|Vector|MakeVector 0.0 0.0 1.0) V)))
  (bind uu (Math|Vector|CrossProduct V ur))
  (bind b (G Body))
  (bind m (G Motes))
  (bind bt (Transformation|GetWorldTransform b))
  (for i (range 8)
    (WR RipAge i (+ (AR RipAge i) Dt))
    (WR RipAmp i (select (< (AR RipAge i) 5.0) (* (* (* (AR RipStr i) (G react)) (Math|Float|Exp (neg (* (AR RipAge i) (G rippleDecay))))) (- 1.0 (SS 2.3 3.14159265 (* (AR RipAge i) (G rippleSpeed))))) 0.0))
    (bind ol (Math|Transform|InverseTransformDirection bt (Math|Vector|Normalize (+ V (+ (* ur (AR RipOx i)) (* uu (AR RipOy i)))))))
    (Rendering|Material|SetColorParameterValueonMaterials b (Utilities|String|StringToName (Utilities|String|Append "RipO" (Utilities|String|ToString(Integer) i))) (MLC (.x ol) (.y ol) (.z ol) (* (AR RipAge i) (G rippleSpeed))))
    (Rendering|Material|SetColorParameterValueonMaterials m (Utilities|String|StringToName (Utilities|String|Append "RipO" (Utilities|String|ToString(Integer) i))) (MLC (.x ol) (.y ol) (.z ol) (* (AR RipAge i) (G rippleSpeed))))))

;;@ LabRipA
(fn LabRipA ()
  (bind b (G Body))
  (bind m (G Motes))
  (SETC b "RipA0" (MLC (AR RipAmp 0) (AR RipAmp 1) (AR RipAmp 2) (AR RipAmp 3)))
  (SETC b "RipA1" (MLC (AR RipAmp 4) (AR RipAmp 5) (AR RipAmp 6) (AR RipAmp 7)))
  (SETC m "RipA0" (MLC (AR RipAmp 0) (AR RipAmp 1) (AR RipAmp 2) (AR RipAmp 3)))
  (SETC m "RipA1" (MLC (AR RipAmp 4) (AR RipAmp 5) (AR RipAmp 6) (AR RipAmp 7))))

;;@ LabPlaySfx
(fn LabPlaySfx (Snd Vol)
  (Audio|PlaySound2D :Sound Snd :VolumeMultiplier (* Vol (* (G sfxVol) (G master))))
  (S SfxIdx (Utilities|Array|FindItem (G featSounds) Snd))
  (S SfxT 0.0)
  (S SfxGain (* Vol (G sfxVol))))

;;@ GoAppear
(fn GoAppear ()
  (if (G Present)
    (S NextTask 1)
    (CallFunction|GoDisappear)
    (else
      (S Task 1)
      (S TaskT 0.0)
      (S Present true)
      (S Pos (AR points (G PointIdx)))
      (S PScale (AR pointScales (G PointIdx)))
      (S Prev (Math|Transform|TransformLocation (Transformation|GetActorTransform) (AR points (G PointIdx))))
      (CallFunction|LabPlaySfx :Snd (select (Utilities|String|EqualExactly(String) (G inStyle) "exhale_rev") (G sfxInRev) (G sfxIn)) :Vol (select (Utilities|String|EqualExactly(String) (G inStyle) "exhale_rev") (G sfxInRevVol) (G sfxInVol))))))

;;@ GoDisappear
(fn GoDisappear ()
  (if (G Present)
    (S Task 2)
    (S TaskT 0.0)
    (CallFunction|LabPlaySfx :Snd (G sfxOut) :Vol (G sfxOutVol))))

;;@ GoMove
(fn GoMove ()
  (S TmpN (Math|Integer|%(Integer) (+ (G PointIdx) 1) (Utilities|Array|Length (G points))))
  (if (G Present)
    (S From (G Pos))
    (S To (AR points (G TmpN)))
    (S S0 (G PScale))
    (S S1 (AR pointScales (G TmpN)))
    (S PointIdx (G TmpN))
    (S Task 3)
    (S TaskT 0.0)
    (CallFunction|LabPlaySfx :Snd (G sfxMove) :Vol (G sfxMoveVol))
    (else
      (S PointIdx (G TmpN))
      (CallFunction|GoAppear))))

;;@ Appear
(fn Appear ()
  (if (!= (G Task) 0)
    (S NextTask 1)
    (else
      (CallFunction|GoAppear))))

;;@ Disappear
(fn Disappear ()
  (if (!= (G Task) 0)
    (S NextTask 2)
    (else
      (CallFunction|GoDisappear))))

;;@ MoveNext
(fn MoveNext ()
  (if (!= (G Task) 0)
    (S NextTask 3)
    (else
      (CallFunction|GoMove))))

;;@ Speak
;; La voz (vo, por defecto V6_03): 2D, con sus rasgos precalculados. Una voz nueva funde a la anterior.
(fn Speak ()
  (CallFunction|StopVoice)
  (S VoComp (Audio|SpawnSound2D :Sound (G vo) :VolumeMultiplier (* (G voVol) (G master))))
  (S VoIdx (Utilities|Array|FindItem (G featSounds) (G vo)))
  (S VoT 0.0)
  (S VoFade 1.0)
  (S VoFadeRate 0.0))

;;@ StopVoice
(fn StopVoice ()
  (S VoFadeRate 4.0)
  (Utilities|IsValid (G VoComp)
    (:"Is Valid"
      (Development|PrintString "ALMALAB: la voz se va en fundido" :bPrintToScreen false))))
;; FadeOut: el DSL elige el de SynthComponent (gotcha 40); se inserta por cirugia (create_node con declaring_class AudioComponent)
;; entre "Is Valid" y el PrintString: FadeOutDuration 0,25, FadeVolumeLevel 0

;;@ LabCmdLine
;; Banderas de medicion del APK (UECommandLine.txt) o de -game: -AlmaSpeakLoop (V6_03 en bucle, con anillos), -AlmaMoveLoop
;; (Glide en bucle por los 6 puntos), -AlmaHidden (Alma y sus motas ocultas: la escena sin ella). Las mismas tres perillas
;; (H-Test) se pueden prender a mano en la instancia.
(fn LabCmdLine ()
  (bind _cmd (Utilities|GetCommandLine))
  (if (Utilities|ParseParam _cmd "AlmaSpeakLoop")
    (S PerfSpeak true))
  (if (Utilities|ParseParam _cmd "AlmaMoveLoop")
    (S PerfMove true))
  (if (Utilities|ParseParam _cmd "AlmaHidden")
    (S PerfHidden true))
  (if (G PerfHidden)
    (Rendering|SetActorHiddenInGame true))
  (Development|PrintString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "ALMA PERF config: speakLoop=" (Utilities|String|ToString(Boolean) (G PerfSpeak))) " moveLoop=") (Utilities|String|ToString(Boolean) (G PerfMove))) " hidden=") (Utilities|String|ToString(Boolean) (G PerfHidden))) :bPrintToScreen false))

;;@ LabPerf
;; Bucles de medicion + una linea por segundo: "ALMA PERF state=<idle|speak|move|hidden>"
(fn LabPerf (Dt)
  (S PerfT (+ (G PerfT) Dt))
  (if (G PerfSpeak)
    (if (and (< (G VoIdx) 0) (and (G Present) (== (G Task) 0)))
      (CallFunction|Speak)))
  (if (G PerfMove)
    (if (and (G Present) (== (G Task) 0))
      (CallFunction|MoveNext)))
  (if (>= (G PerfT) 1.0)
    (S PerfT 0.0)
    (Development|PrintString (Utilities|String|Append "ALMA PERF state=" (select (G PerfHidden) "hidden" (select (>= (G VoIdx) 0) "speak" (select (== (G Task) 3) "move" "idle")))) :bPrintToScreen false)))
