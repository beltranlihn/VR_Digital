;; BP_AttractWorld_SC (2026-11-16) - fuente de los grafos. (G X) (S X v) (AR X i) (WR X i v): ver gen_aw_dsl.py.
;; Las TRES versiones de Attracting (revision con Fable, 11-16): un mundo que se construye tocando. El director ESCUCHA al
;; instrumento (BP_Harp_SC, sin tocar sus grafos: LastPluck/Energy/Light), carga cada nota (Charge, saturante, + Flash), la
;; muestra con un resorte (Shown), guarda cada nota en un bucle de LoopLen s cuantizado a 1/Quant y el mundo la devuelve con
;; una segunda BP_Harp_SC oculta y sin Tick (Voice, gotcha 635) EchoLives vueltas. Bordon de 3 capas con el progreso. Final sin
;; boton: Progress 1 (o StageTime) -> el instrumento se va y el mundo toca solo tu melodia EndHold s -> bStageDone.
;;   Mode 0 CORDILLERA: cada cuerda levanta la cumbre de su azimut (3 planos de montanas, M_AttractRidge_SC).
;;   Mode 1 EL SOL: cada pad sostenido llena una banda de un sol que crece (M_AttractSun_SC).
;;   Mode 2 LA ESPIRAL: cada golpe deja una perla en una helice que gira y vuelve a tocarla.
;; Ojo: una rama que termina en Utilities|IsValid NO vuelve al flujo (gotcha 645): los IsValid van al final de su funcion.

;;@ EventGraph
(event EventBeginPlay
  (CallFunction|AwBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|AwStep :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
;; 11-18: el MSAA vuelve a 4x al DESCARGAR la etapa (EndPlay), no en StageDone: en la espera despues del cierre la escena
;; sigue visible y con 4x bajaba a 65-69 fps.
(event EventEndPlay (EndPlayReason)
  (if (== (G MsaaStage) 2)
    (Development|ExecuteConsoleCommand :Command "r.MSAACount 4")))

;;@ AwBoot
;; MsaaStage 2 (11-17, medido en el Quest: Contraluz V3 da 57-60 fps con MSAA 4x y 71-73 con 2x): la etapa baja el MSAA a 2x al
;; arrancar y lo devuelve a 4x al terminar (bStageDone).
;; Estado por voz y por nota guardada; los componentes del modo; la voz del eco sin Tick (tickea despues del director y se
;; apaga en cada cuadro en AwSense).
(fn AwBoot ()
  (if (== (G MsaaStage) 2)
    (Development|ExecuteConsoleCommand :Command "r.MSAACount 2"))
  (for i (range (G Voices))
    (Utilities|Array|Add (G Seen) 0.0)
    (Utilities|Array|Add (G Charge) 0.0)
    (Utilities|Array|Add (G Shown) 0.0)
    (Utilities|Array|Add (G ShownV) 0.0)
    (Utilities|Array|Add (G Flash) 0.0)
    (Utilities|Array|Add (G LastT) -99.0)
    (Utilities|Array|Add (G LastU) -99.0)
    (Utilities|Array|Add (G PulA) -99.0)
    (Utilities|Array|Add (G PulB) -99.0)
    (Utilities|Array|Add (G Rv) 0.0))
  (for e (range (G MaxEvents))
    (Utilities|Array|Add (G EvV) 0)
    (Utilities|Array|Add (G EvLives) 0)
    (Utilities|Array|Add (G EvPh) 0.0)
    (Utilities|Array|Add (G EvBorn) -99.0)
    (Utilities|Array|Add (G EvVel) 0.0)
    (Utilities|Array|Add (G EvLast) -99.0))
  (S EvNext 0)
  (S EvCount 0)
  (S Phase 0)
  (S Clock 0.0)
  (S LoopP 0.0)
  (S NextDebug 3.0)
  (CallFunction|AwBootComps)
  (Utilities|IsValid (G Voice)
    (:"Is Valid"
      (Actor|Tick|AddTickPrerequisiteActor :self (G Voice) :PrerequisiteActor self)
      (Actor|Tick|SetActorTickEnabled :self (G Voice) :bEnabled false))))

;;@ AwBootComps
;; Cordillera: 3 capas (LayerR0/Rpk/R1 x,y,z = capa 0,1,2; altura LayerH, niebla LayerFog, corrimiento LayerShift) de la malla
;; polar de Heart en el piso, bajo los ojos. El sol: una esfera opaca de SunScale. La espiral: MaxEvents perlas ocultas
;; (M_MindMote_SC en ambar) y el eje. Al final, con el arpa: el azimut de la primera y la ultima cuerda (Az0, Az1).
(fn AwBootComps ()
  (bind fl (Math|Vector|MakeVector :X (.x (G EyePos)) :Y (.y (G EyePos)) :Z (- (.z (G EyePos)) 120.0)))
  (if (== (G Mode) 0)
    (for L (range 3)
      (bind c (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
      (Transformation|SetMobility c "Movable")
      (Transformation|SetAbsolute c true true true)
      (Components|StaticMesh|SetStaticMesh c (G RidgeMesh))
      (Rendering|Material|SetMaterial c 0 (G RidgeMat))
      (Collision|SetCollisionEnabled c "NoCollision")
      (Rendering|SetCastShadow c false)
      (Transformation|SetWorldLocation c fl)
      (bind rpk (select (== L 0) (.x (G LayerRpk)) (select (== L 1) (.y (G LayerRpk)) (.z (G LayerRpk)))))
      (Rendering|Material|SetScalarParameterValueonMaterials c "R0" (select (== L 0) (.x (G LayerR0)) (select (== L 1) (.y (G LayerR0)) (.z (G LayerR0)))))
      (Rendering|Material|SetScalarParameterValueonMaterials c "Rpk" rpk)
      (Rendering|Material|SetScalarParameterValueonMaterials c "R1" (select (== L 0) (.x (G LayerR1)) (select (== L 1) (.y (G LayerR1)) (.z (G LayerR1)))))
      (Rendering|Material|SetScalarParameterValueonMaterials c "Hmax" (* (* rpk (Math|Trig|Tan(Degrees) (G PeakDeg))) (select (== L 0) (.x (G LayerH)) (select (== L 1) (.y (G LayerH)) (.z (G LayerH))))))
      (Rendering|Material|SetScalarParameterValueonMaterials c "FogMax" (select (== L 0) (.x (G LayerFog)) (select (== L 1) (.y (G LayerFog)) (.z (G LayerFog)))))
      (Rendering|Material|SetScalarParameterValueonMaterials c "AzShift" (select (== L 0) (.x (G LayerShift)) (select (== L 1) (.y (G LayerShift)) (.z (G LayerShift)))))
      (Rendering|Material|SetScalarParameterValueonMaterials c "AzSpan" (G AzSpan))
      (Rendering|Material|SetScalarParameterValueonMaterials c "PeakW" (G PeakW))
      (Rendering|Material|SetScalarParameterValueonMaterials c "Nv" (Math|Conversions|ToFloat(Integer) (G Voices)))
      (Utilities|Array|Add (G RidgeComps) c))
    (elif (== (G Mode) 1)
      (bind s (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
      (Transformation|SetMobility s "Movable")
      (Transformation|SetAbsolute s true true true)
      (Components|StaticMesh|SetStaticMesh s (G SunMesh))
      (Rendering|Material|SetMaterial s 0 (G SunMat))
      (Collision|SetCollisionEnabled s "NoCollision")
      (Rendering|SetCastShadow s false)
      (Transformation|SetWorldLocation s (G EyePos))
      (Transformation|SetWorldScale3D s (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (G SunScale)))
      (Rendering|Material|SetScalarParameterValueonMaterials s "SunElev" (G SunElev))
      (S SunComp s)
      (elif (== (G Mode) 2)
        (for e (range (G MaxEvents))
          (bind p (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
          (Transformation|SetMobility p "Movable")
          (Transformation|SetAbsolute p true true true)
          (Components|StaticMesh|SetStaticMesh p (G PearlMesh))
          (Rendering|Material|SetMaterial p 0 (G PearlMat))
          (Collision|SetCollisionEnabled p "NoCollision")
          (Rendering|SetCastShadow p false)
          (bind sd (Math|Float|Fraction (* 0.618034 (Math|Conversions|ToFloat(Integer) e))))
          (Rendering|Material|SetScalarParameterValueonMaterials p "Seed" sd)
          (Rendering|Material|SetScalarParameterValueonMaterials p "Wob" 0.25)
          (Rendering|Material|SetVectorParameterValueonMaterials p "Body" (Math|Conversions|ToVector(LinearColor) (Math|Color|Lerp(LinearColor) (G PearlCol) (G PearlColB) sd)))
          (Rendering|Material|SetVectorParameterValueonMaterials p "Rim" (Math|Conversions|ToVector(LinearColor) (G PearlRim)))
          (Rendering|Material|SetVectorParameterValueonMaterials p "Glow" (Math|Conversions|ToVector(LinearColor) (G PearlGlow)))
          (Rendering|SetVisibility p false false)
          (Utilities|Array|Add (G EvComp) p))
        (bind a (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
        (Transformation|SetMobility a "Movable")
        (Transformation|SetAbsolute a true true true)
        (Components|StaticMesh|SetStaticMesh a (G AxisMesh))
        (Rendering|Material|SetMaterial a 0 (G PearlMat))
        (Collision|SetCollisionEnabled a "NoCollision")
        (Rendering|SetCastShadow a false)
        (Rendering|Material|SetVectorParameterValueonMaterials a "Body" (Math|Conversions|ToVector(LinearColor) (G PearlGlow)))
        (Rendering|Material|SetVectorParameterValueonMaterials a "Rim" (Math|Conversions|ToVector(LinearColor) (G PearlCol)))
        (Rendering|Material|SetScalarParameterValueonMaterials a "Wob" 0.0)
        (Rendering|Material|SetScalarParameterValueonMaterials a "Lit" 0.3)
        (S AxisComp a)
        (else
          (CallFunction|AwBootAir)))))
  (Utilities|IsValid (G Harp)
    (:"Is Valid"
      (bind st (Class|BPHarpSC|GetStrings (G Harp)))
      (bind p0 (Transformation|GetWorldLocation (Utilities|Array|Get(acopy) st 0)))
      (bind p1 (Transformation|GetWorldLocation (Utilities|Array|Get(acopy) st (- (G Voices) 1))))
      (bind a0 (* (G AzGain) (Math|Trig|Atan2(Degrees) (- (.y p0) (.y (G EyePos))) (- (.x p0) (.x (G EyePos))))))
      (bind a1 (* (G AzGain) (Math|Trig|Atan2(Degrees) (- (.y p1) (.y (G EyePos))) (- (.x p1) (.x (G EyePos))))))
      (S Az0 (select (G FlipAz) a1 a0))
      (S Az1 (select (G FlipAz) a0 a1))
      (for L (range (Utilities|Array|Length (G RidgeComps)))
        (Rendering|Material|SetScalarParameterValueonMaterials (AR RidgeComps L) "Az0" (G Az0))
        (Rendering|Material|SetScalarParameterValueonMaterials (AR RidgeComps L) "Az1" (G Az1))))))

;;@ AwStep
;; Un cuadro: fases -> escuchar el instrumento -> notas de prueba -> eco -> carga -> el mundo del modo -> bordon.
(fn AwStep (Dt)
  (S Clock (+ (G Clock) Dt))
  (S PhaseT (+ (G PhaseT) Dt))
  (CallFunction|AwPhase)
  (CallFunction|AwDebug)
  (CallFunction|AwEcho :Dt Dt)
  (CallFunction|AwShow :Dt Dt)
  (if (== (G Mode) 0)
    (CallFunction|AwRidge)
    (elif (== (G Mode) 1)
      (CallFunction|AwSun)
      (elif (== (G Mode) 2)
        (CallFunction|AwSpiral)
        (else
          (CallFunction|AwAir)))))
  (if (>= (G Mode) 8)
    (CallFunction|AwV2 :Dt Dt))
  (CallFunction|AwDrone)
  (CallFunction|AwSense))

;;@ AwPhase
;; 0 espera StartDelay -> 1 se toca (nace el bordon) -> Progress 1 o StageTime: 2 la coda (el instrumento se va; el mundo
;; repite todo) -> EndHold: 3 bStageDone.
(fn AwPhase ()
  (if (and (== (G Phase) 0) (>= (G Clock) (G StartDelay)))
    (S Phase 1)
    (S PhaseT 0.0)
    (Utilities|Array|Add (G Drones) (Audio|SpawnSound2D :Sound (G DroneA) :VolumeMultiplier (G DroneVol) :PitchMultiplier 1.0 :bAutoDestroy false))
    (elif (and (== (G Phase) 1) (or (>= (G PhaseT) (G StageTime)) (>= (G Progress) 1.0)))
      (S Phase 2)
      (S PhaseT 0.0)
      (if (>= (G Mode) 8)
        (CallFunction|AwCodaBegin)
        (else
          (Rendering|SetActorHiddenInGame :self (G Harp) :bNewHidden true)))
      (elif (and (== (G Phase) 2) (>= (G PhaseT) (G EndHold)))
        (S Phase 3)
        (S StageDone true)))))

;;@ AwSense
;; Una nota nueva por voz (LastPluck del instrumento > Seen) -> AwNote con su fuerza (Energy). Al final apaga el Tick de la voz.
(fn AwSense ()
  (for i (range (G Voices))
    (bind lp (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetLastPluck (G Harp)) i))
    (if (> lp (+ (AR Seen i) 0.0001))
      (WR Seen i lp)
      (CallFunction|AwNote :I i :Vel (Math|Float|Max(Float) (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetEnergy (G Harp)) i) 0.35))))
  (Utilities|IsValid (G Voice)
    (:"Is Valid"
      (Actor|Tick|SetActorTickEnabled :self (G Voice) :bEnabled false))))

;;@ AwNote
;; La nota I con fuerza Vel: carga saturante (Gain), destello; si todavia se toca, se guarda en el bucle (fase cuantizada).
(fn AwNote (I Vel)
  (bind v (Math|Float|Clamp(Float) Vel :Min 0.25 :Max 1.0))
  (bind c (AR Charge I))
  (WR Charge I (+ c (* (* (G Gain) v) (- 1.0 c))))
  (WR Flash I (Math|Float|Max(Float) (AR Flash I) v))
  (WR LastT I (G Clock))
  (WR LastU I (G Clock))
  (if (< (G Phase) 2)
    (bind e (G EvNext))
    (WR EvV e I)
    (WR EvPh e (Math|Float|Fraction (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* (Math|Float|Fraction (/ (G Clock) (G LoopLen))) (G Quant)))) (G Quant))))
    (WR EvBorn e (G Clock))
    (WR EvLives e (G EchoLives))
    (WR EvVel e v)
    (WR EvLast e (G Clock))
    (S EvNext (select (>= (+ (G EvNext) 1) (G MaxEvents)) 0 (+ (G EvNext) 1)))
    (S EvCount (Math|Integer|Min(Integer) (+ (G EvCount) 1) (G MaxEvents)))))

;;@ AwEcho
;; El bucle: cuando la fase del bucle cruza la de una nota guardada (con vidas, o en la coda), el mundo la toca (AwHit).
(fn AwEcho (Dt)
  (bind p (Math|Float|Fraction (/ (G Clock) (G LoopLen))))
  (bind pp (G LoopP))
  (for e (range (G EvCount))
    (bind ph (AR EvPh e))
    (if (and (and (> (AR EvBorn e) -1.0) (> (- (G Clock) (AR EvBorn e)) (* 0.5 (G LoopLen)))) (or (> (AR EvLives e) 0) (== (G Phase) 2)))
      (if (select (<= pp p) (and (> ph pp) (<= ph p)) (or (> ph pp) (<= ph p)))
        (CallFunction|AwHit :E e))))
  (S LoopP p))

;;@ AwHit
;; El mundo toca la nota guardada E con la voz oculta (mas suave), destella su voz y le quita una vida.
(fn AwHit (E)
  (bind v (AR EvV E))
  (Class|BPHarpSC|Pluck :self (G Voice) :I v :Speed (* (G EchoSpeed) (+ 0.4 (* 0.6 (AR EvVel E)))) :Right false)
  (WR Flash v (Math|Float|Max(Float) (AR Flash v) (* (G EchoFlash) (AR EvVel E))))
  (WR EvLast E (G Clock))
  (WR LastT v (G Clock))
  (if (< (G Phase) 2)
    (WR EvLives E (- (AR EvLives E) 1))))

;;@ AwShow
;; Por voz: sostener (El sol: Light del instrumento) carga con HoldGain; Drift lleva despacio hacia un piso autoral; Shown sigue
;; a Charge con un resorte criticamente amortiguado (SpringW); Flash decae en FlashDecay s. Progress = suma / (voces x FillFrac).
(fn AwShow (Dt)
  (S Tmp 0.0)
  (bind w (G SpringW))
  (for i (range (G Voices))
    (bind c (AR Charge i))
    (bind hl (select (== (G Mode) 1) (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetLight (G Harp)) i) 0.0))
    (bind tg (* (G FloorCharge) (+ 0.6 (* 0.8 (Math|Float|Fraction (* 0.618034 (Math|Conversions|ToFloat(Integer) i)))))))
    (WR Charge i (Math|Float|Clamp(Float) (+ (+ c (* (* (* (G HoldGain) Dt) (Math|Float|Clamp(Float) hl)) (- 1.0 c))) (* (* Dt (G Drift)) (Math|Float|Max(Float) (- tg c) 0.0)))))
    (WR ShownV i (+ (AR ShownV i) (* Dt (- (* (* w w) (- (AR Charge i) (AR Shown i))) (* (* 2.0 w) (AR ShownV i))))))
    (WR Shown i (Math|Float|Clamp(Float) (+ (AR Shown i) (* Dt (AR ShownV i))) :Min 0.0 :Max 1.2))
    (WR Flash i (* (AR Flash i) (Math|Float|Clamp(Float) (- 1.0 (/ Dt (Math|Float|Max(Float) (G FlashDecay) 0.05))))))
    (S Tmp (+ (G Tmp) (AR Shown i))))
  (S Progress (Math|Float|Clamp(Float) (/ (G Tmp) (* (Math|Conversions|ToFloat(Integer) (G Voices)) (Math|Float|Max(Float) (G FillFrac) 0.05))))))

;;@ AwVal
;; Lo que se muestra de la voz I (0 fuera de rango). En la Cordillera las octavas suman Sympathy (voz +- SymStep).
(fn AwVal (I)
  (bind n (G Voices))
  (bind j (Math|Integer|Min(Integer) I (- n 1)))
  (bind lo (Math|Integer|Max(Integer) (- j (G SymStep)) 0))
  (bind hi (Math|Integer|Min(Integer) (+ j (G SymStep)) (- n 1)))
  (bind sy (* (G Sympathy) (+ (* (AR Shown lo) (select (>= (- j (G SymStep)) 0) 1.0 0.0)) (* (AR Shown hi) (select (< (+ j (G SymStep)) n) 1.0 0.0)))))
  (return (select (< I n) (+ (AR Shown j) (select (== (G Mode) 0) sy 0.0)) 0.0)))

;;@ AwFl
(fn AwFl (I)
  (bind n (G Voices))
  (return (select (< I n) (AR Flash (Math|Integer|Min(Integer) I (- n 1))) 0.0)))

;;@ AwPush
;; Empaqueta las 20 voces en Ch0..Ch4 (carga mostrada) y Fl0..Fl4 (destello) y el progreso, al material del componente C.
(fn AwPush (C)
  (Rendering|Material|SetColorParameterValueonMaterials C "Ch0" (Math|Color|MakeColor (CallFunction|AwVal :I 0) (CallFunction|AwVal :I 1) (CallFunction|AwVal :I 2) (CallFunction|AwVal :I 3)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Ch1" (Math|Color|MakeColor (CallFunction|AwVal :I 4) (CallFunction|AwVal :I 5) (CallFunction|AwVal :I 6) (CallFunction|AwVal :I 7)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Ch2" (Math|Color|MakeColor (CallFunction|AwVal :I 8) (CallFunction|AwVal :I 9) (CallFunction|AwVal :I 10) (CallFunction|AwVal :I 11)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Ch3" (Math|Color|MakeColor (CallFunction|AwVal :I 12) (CallFunction|AwVal :I 13) (CallFunction|AwVal :I 14) (CallFunction|AwVal :I 15)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Ch4" (Math|Color|MakeColor (CallFunction|AwVal :I 16) (CallFunction|AwVal :I 17) (CallFunction|AwVal :I 18) (CallFunction|AwVal :I 19)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Fl0" (Math|Color|MakeColor (CallFunction|AwFl :I 0) (CallFunction|AwFl :I 1) (CallFunction|AwFl :I 2) (CallFunction|AwFl :I 3)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Fl1" (Math|Color|MakeColor (CallFunction|AwFl :I 4) (CallFunction|AwFl :I 5) (CallFunction|AwFl :I 6) (CallFunction|AwFl :I 7)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Fl2" (Math|Color|MakeColor (CallFunction|AwFl :I 8) (CallFunction|AwFl :I 9) (CallFunction|AwFl :I 10) (CallFunction|AwFl :I 11)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Fl3" (Math|Color|MakeColor (CallFunction|AwFl :I 12) (CallFunction|AwFl :I 13) (CallFunction|AwFl :I 14) (CallFunction|AwFl :I 15)))
  (Rendering|Material|SetColorParameterValueonMaterials C "Fl4" (Math|Color|MakeColor (CallFunction|AwFl :I 16) (CallFunction|AwFl :I 17) (CallFunction|AwFl :I 18) (CallFunction|AwFl :I 19)))
  (Rendering|Material|SetScalarParameterValueonMaterials C "Prog" (G Progress)))

;;@ AwRidge
(fn AwRidge ()
  (for L (range (Utilities|Array|Length (G RidgeComps)))
    (CallFunction|AwPush :C (AR RidgeComps L))))

;;@ AwSun
;; El sol: las bandas (AwPush), su radio de SunMinDeg a SunMaxDeg con el progreso (ease-out) y, en la coda, el campo ambar.
(fn AwSun ()
  (bind s (G SunComp))
  (CallFunction|AwPush :C s)
  (bind pr (G Progress))
  (Rendering|Material|SetScalarParameterValueonMaterials s "SunR" (Math|Float|Lerp (G SunMinDeg) (G SunMaxDeg) (* pr (- 2.0 pr))))
  (Rendering|Material|SetScalarParameterValueonMaterials s "FieldAll" (select (>= (G Phase) 2) (* 0.85 (CallFunction|AwSS :A 0.0 :B (* 0.7 (G EndHold)) :X (G PhaseT))) 0.0)))

;;@ AwSpiral
;; La espiral: cada nota guardada es una perla en el angulo de su fase (gira con el bucle; la linea de lectura mira al usuario),
;; sube RisePerLoop por vuelta, nace volando desde el instrumento (0,6 s), late cuando suena (EvLast) y brilla con su voz.
;; El eje crece con la etapa.
(fn AwSpiral ()
  (bind cc (+ (G EyePos) (G SpiralOff)))
  (bind p (Math|Float|Fraction (/ (G Clock) (G LoopLen))))
  (bind hp (Transformation|GetActorLocation :self (G Harp)))
  (for e (range (G EvCount))
    (bind cm (AR EvComp e))
    (bind ag (- (G Clock) (AR EvBorn e)))
    (bind an (+ 3.1415927 (* 6.2831853 (- (AR EvPh e) p))))
    (bind tp (+ cc (Math|Vector|MakeVector :X (* (G SpiralR) (Math|Trig|Cos(Radians) an)) :Y (* (G SpiralR) (Math|Trig|Sin(Radians) an)) :Z (+ (G SpiralZ0) (* (G RisePerLoop) (/ ag (G LoopLen)))))))
    (bind fy (Math|Float|Clamp(Float) (/ ag 0.6)))
    (bind fe (* (* fy fy) (- 3.0 (* 2.0 fy))))
    (bind pu (Math|Float|Max(Float) (- 1.0 (* 2.5 (- (G Clock) (AR EvLast e)))) 0.0))
    (Transformation|SetWorldLocation cm (+ (Math|Vector|Lerp(Vector) hp tp fe) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (* 25.0 (Math|Trig|Sin(Radians) (* 3.1415927 fy))))))
    (Transformation|SetWorldScale3D cm (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (* (G PearlSize) (* (+ 0.55 (* 0.6 (AR EvVel e))) (+ 1.0 (* 0.45 pu))))))
    (Rendering|Material|SetScalarParameterValueonMaterials cm "Lit" (+ 0.12 (* 0.9 pu)))
    (Rendering|SetVisibility cm true false))
  (bind h (+ 40.0 (* (G RisePerLoop) (/ (Math|Float|Max(Float) (G PhaseT) 0.0) (G LoopLen)))))
  (Transformation|SetWorldLocation (G AxisComp) (+ cc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (+ (- (G SpiralZ0) 20.0) (* 0.5 h)))))
  (Transformation|SetWorldScale3D (G AxisComp) (Math|Vector|MakeVector :X 0.012 :Y 0.012 :Z (/ h 100.0))))

;;@ AwDrone
;; El bordon: la capa A nace con la etapa (AwPhase); B entra con Progress 0,35 y C con 0,7. Cada loop trae su propio fundido de
;; entrada (los .wav), asi no hace falta tocar el volumen de un AudioComponent (SetVolumeMultiplier se resuelve a otra clase).
(fn AwDrone ()
  (bind n (Utilities|Array|Length (G Drones)))
  (if (and (== n 1) (>= (G Progress) 0.35))
    (Utilities|Array|Add (G Drones) (Audio|SpawnSound2D :Sound (G DroneB) :VolumeMultiplier (G DroneVol) :PitchMultiplier 1.0 :bAutoDestroy false))
    (elif (and (== n 2) (>= (G Progress) 0.7))
      (Utilities|Array|Add (G Drones) (Audio|SpawnSound2D :Sound (G DroneC) :VolumeMultiplier (G DroneVol) :PitchMultiplier 1.0 :bAutoDestroy false)))))

;;@ AwDebug
;; Prueba sin visor (bDebugNotes): una nota al azar del instrumento cada DebugEvery s (+-50 %) mientras se toca.
(fn AwDebug ()
  (if (and (and (G DebugNotes) (== (G Phase) 1)) (>= (G Clock) (G NextDebug)))
    (Class|BPHarpSC|Pluck :self (G Harp) :I (Math|Random|RandomIntegerinRange :Min 0 :Max (- (G Voices) 1)) :Speed (* (G DebugSpeed) (Math|Random|RandomFloatinRange :Min 0.4 :Max 1.0)) :Right true)
    (S NextDebug (+ (G Clock) (* (G DebugEvery) (Math|Random|RandomFloatinRange :Min 0.5 :Max 1.5))))))

;;@ AwSS
(fn AwSS (A B X)
  (bind t (Math|Float|Clamp(Float) (/ (- X A) (select (== B A) 0.001 (- B A)))))
  (return (* (* t t) (- 3.0 (* 2.0 t)))))

;;@ AwAirComp
;; Segunda ronda (11-17, D/E/F): un componente del entorno con el material AirMat (MI del modo); Part 0 suelo, 1 cielo.
(fn AwAirComp (M Part)
  (bind c (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
  (Transformation|SetMobility c "Movable")
  (Transformation|SetAbsolute c true true true)
  (Components|StaticMesh|SetStaticMesh c M)
  (Rendering|Material|SetMaterial c 0 (G AirMat))
  (Collision|SetCollisionEnabled c "NoCollision")
  (Rendering|SetCastShadow c false)
  (Rendering|Material|SetScalarParameterValueonMaterials c "Part" Part)
  (Utilities|Array|Add (G AirComps) c)
  (return c))

;;@ AwBootAir
;; D/E/F: el suelo (malla polar del valle de Breath, 640 m, bajo los ojos) y el cielo (esfera de AirSkyScale), los dos con AirMat;
;; el azimut de mundo de cada voz (VoiceAz, grados) una vez. En F (Mode 5) ademas el cuerpo: una esfera proxy con AstroMat.
;; En H (Mode 7, Capullo) ademas la capa cercana: una esfera de CocoonScale con CocoonMat (recibe lo mismo que suelo y cielo).
(fn AwBootAir ()
  (if (== (G Mode) 9)
    (bind va (Actor|GetActorOfClass :ActorClass "/Game/SoulCharger/Mechanics/Breath/Blueprints/BP_BreathValley_SC.BP_BreathValley_SC_C"))
    (for mc (Actor|GetComponentsByClass va "/Script/Engine.StaticMeshComponent")
      (bind m (Utilities|Casting|CastToStaticMeshComponent :Object mc)
        (:then
          (bind nm (Utilities|GetObjectName m))
          (if (Utilities|String|EqualExactly(String) nm "Ground") (S ValleyGround m)
            (else (if (Utilities|String|EqualExactly(String) nm "Sky") (S ValleySky m)))))
        (:CastFailed)))
    (Rendering|Material|SetMaterial (G ValleyGround) 0 (G AirMat))
    (Rendering|Material|SetMaterial (G ValleySky) 0 (G AirMat))
    (Rendering|Material|SetScalarParameterValueonMaterials (G ValleyGround) "Part" 0.0)
    (Rendering|Material|SetScalarParameterValueonMaterials (G ValleySky) "Part" 1.0)
    (Utilities|Array|Add (G AirComps) (G ValleyGround))
    (Utilities|Array|Add (G AirComps) (G ValleySky))
    (else
      (bind g (CallFunction|AwAirComp :M (G AirGroundMesh) :Part 0.0))
      (Transformation|SetWorldLocation g (Math|Vector|MakeVector :X (.x (G EyePos)) :Y (.y (G EyePos)) :Z (- (.z (G EyePos)) 120.0)))
      (bind s (CallFunction|AwAirComp :M (G AirSkyMesh) :Part 1.0))
      (Transformation|SetWorldLocation s (G EyePos))
      (Transformation|SetWorldScale3D s (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (G AirSkyScale)))))
  (if (== (G Mode) 7)
    (bind cc (CallFunction|AwAirComp :M (G AirSkyMesh) :Part 2.0))
    (Rendering|Material|SetMaterial cc 0 (G CocoonMat))
    (Transformation|SetWorldLocation cc (G EyePos))
    (Transformation|SetWorldScale3D cc (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (G CocoonScale))))
  (if (>= (G Mode) 8)
    (bind dn (CallFunction|AwAirComp :M (G DustMesh) :Part 3.0))
    (Rendering|Material|SetMaterial dn 0 (G DustMatNear))
    (Transformation|SetWorldLocation dn (G EyePos))
    (Rendering|SetBoundsScale dn 200.0)
    (bind dm (CallFunction|AwAirComp :M (G DustMesh) :Part 3.0))
    (Rendering|Material|SetMaterial dm 0 (G DustMatMid))
    (Transformation|SetWorldLocation dm (G EyePos))
    (Rendering|SetBoundsScale dm 200.0)
    (bind df (CallFunction|AwAirComp :M (G DustMesh) :Part 5.0))
    (Rendering|Material|SetMaterial df 0 (G DustMatFar))
    (Transformation|SetWorldLocation df (G EyePos))
    (Rendering|SetBoundsScale df 200.0)
    (bind dk (CallFunction|AwAirComp :M (G DustMesh) :Part 4.0))
    (Rendering|Material|SetMaterial dk 0 (G DustMatComet))
    (Transformation|SetWorldLocation dk (G EyePos))
    (Rendering|SetBoundsScale dk 200.0))
  (for L (range (Utilities|Array|Length (G AirComps)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az0" (Math|Color|MakeColor (AR VoiceAz 0) (AR VoiceAz 1) (AR VoiceAz 2) (AR VoiceAz 3)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az1" (Math|Color|MakeColor (AR VoiceAz 4) (AR VoiceAz 5) (AR VoiceAz 6) (AR VoiceAz 7)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az2" (Math|Color|MakeColor (AR VoiceAz 8) 0.0 0.0 0.0))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WX0" (Math|Color|MakeColor (Math|Trig|Cos(Degrees) (AR VoiceAz 0)) (Math|Trig|Cos(Degrees) (AR VoiceAz 1)) (Math|Trig|Cos(Degrees) (AR VoiceAz 2)) (Math|Trig|Cos(Degrees) (AR VoiceAz 3))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WX1" (Math|Color|MakeColor (Math|Trig|Cos(Degrees) (AR VoiceAz 4)) (Math|Trig|Cos(Degrees) (AR VoiceAz 5)) (Math|Trig|Cos(Degrees) (AR VoiceAz 6)) (Math|Trig|Cos(Degrees) (AR VoiceAz 7))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WX2" (Math|Color|MakeColor (Math|Trig|Cos(Degrees) (AR VoiceAz 8)) 1.0 1.0 1.0))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WY0" (Math|Color|MakeColor (Math|Trig|Sin(Degrees) (AR VoiceAz 0)) (Math|Trig|Sin(Degrees) (AR VoiceAz 1)) (Math|Trig|Sin(Degrees) (AR VoiceAz 2)) (Math|Trig|Sin(Degrees) (AR VoiceAz 3))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WY1" (Math|Color|MakeColor (Math|Trig|Sin(Degrees) (AR VoiceAz 4)) (Math|Trig|Sin(Degrees) (AR VoiceAz 5)) (Math|Trig|Sin(Degrees) (AR VoiceAz 6)) (Math|Trig|Sin(Degrees) (AR VoiceAz 7))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WY2" (Math|Color|MakeColor (Math|Trig|Sin(Degrees) (AR VoiceAz 8)) 0.0 0.0 0.0)))
  (if (== (G Mode) 5)
    (bind a (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
    (Transformation|SetMobility a "Movable")
    (Transformation|SetAbsolute a true true true)
    (Components|StaticMesh|SetStaticMesh a (G AstroMesh))
    (Rendering|Material|SetMaterial a 0 (G AstroMat))
    (Collision|SetCollisionEnabled a "NoCollision")
    (Rendering|SetCastShadow a false)
    (Transformation|SetWorldLocation a (+ (G EyePos) (G AstroOff)))
    (Transformation|SetWorldScale3D a (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (/ (+ (+ (G AstroSpread) (+ (G AstroR0) (G AstroRGain))) (+ (G AstroRKick) (+ (G AstroDrift) 80.0))) 50.0)))
    (S AstroComp a)))

;;@ AwAge
;; Segundos desde la ultima vez que sono la voz I (toque o eco), tope 8 (el material los usa para el brillo que viaja).
(fn AwAge (I)
  (bind n (G Voices))
  (return (select (< I n) (Math|Float|Min(Float) (- (G Clock) (AR LastT (Math|Integer|Min(Integer) I (- n 1)))) 8.0) 8.0)))

;;@ AwAir
;; D/E/F por cuadro: Coda (0 -> 1 en el 70 % de EndHold) y, a suelo y cielo, la carga, el destello, la edad y la coda.
(fn AwAir ()
  (S Coda (select (>= (G Phase) 2) (select (>= (G Mode) 8) (CallFunction|AwSS :A (G CodaFrom) :B (G CodaTo) :X (G PhaseT)) (CallFunction|AwSS :A 0.0 :B (* 0.7 (G EndHold)) :X (G PhaseT))) 0.0))
  (for L (range (Utilities|Array|Length (G AirComps)))
    (bind c (AR AirComps L))
    (CallFunction|AwPush :C c)
    (Rendering|Material|SetColorParameterValueonMaterials c "Fa0" (Math|Color|MakeColor (CallFunction|AwAge :I 0) (CallFunction|AwAge :I 1) (CallFunction|AwAge :I 2) (CallFunction|AwAge :I 3)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Fa1" (Math|Color|MakeColor (CallFunction|AwAge :I 4) (CallFunction|AwAge :I 5) (CallFunction|AwAge :I 6) (CallFunction|AwAge :I 7)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Fa2" (Math|Color|MakeColor (CallFunction|AwAge :I 8) 8.0 8.0 8.0))
    (Rendering|Material|SetScalarParameterValueonMaterials c "Coda" (G Coda)))
  (if (== (G Mode) 5)
    (CallFunction|AwAstro)))

;;@ AwBall
;; F: la gota de la voz I (relativa al cuerpo, w = radio). Nace en un arco abierto (AstroSpread, por su azimut de mundo) y, con su
;; carga (o la coda), viaja a su lobulo del cuerpo (filotaxis, AstroLobe); crece con la carga y late con el destello; deriva.
(fn AwBall (I)
  (bind f (Math|Conversions|ToFloat(Integer) I))
  (bind k (Math|Float|Max(Float) (CallFunction|AwSS :A 0.0 :B 0.9 :X (AR Shown I)) (G Coda)))
  (bind sa (Math|Trig|Sin(Radians) (* 0.0087266 (AR VoiceAz I))))
  (bind ga (* 2.39996 f))
  (bind lr (* (G AstroLobe) (+ 0.25 (* 0.75 (Math|Float|Sqrt (/ (+ f 0.5) 9.0))))))
  (bind dr (* (G AstroDrift) (- 1.0 (* 0.7 k))))
  (bind x (+ (Math|Float|Lerp (* (* -0.35 (G AstroSpread)) (* sa sa)) (* (* 0.3 lr) (Math|Trig|Sin(Radians) (* 1.3 ga))) k) (* dr (Math|Trig|Sin(Radians) (+ (* 0.31 (G Clock)) f)))))
  (bind y (+ (Math|Float|Lerp (* (G AstroSpread) sa) (* lr (Math|Trig|Sin(Radians) ga)) k) (* dr (Math|Trig|Cos(Radians) (+ (* 0.23 (G Clock)) (* 1.7 f))))))
  (bind z (+ (Math|Float|Lerp (* (* 0.15 (G AstroSpread)) (Math|Trig|Sin(Radians) (+ (* 1.7 f) 0.5))) (* lr (Math|Trig|Cos(Radians) ga)) k) (* dr (Math|Trig|Sin(Radians) (+ (* 0.27 (G Clock)) (* 2.3 f))))))
  (return (Math|Color|MakeColor x y z (+ (+ (G AstroR0) (* (G AstroRGain) (AR Shown I))) (* (G AstroRKick) (AR Flash I))))))

;;@ AwAstro
;; F: las 9 gotas al material del cuerpo (C0..C8) y su destello y progreso (AwPush).
(fn AwAstro ()
  (bind a (G AstroComp))
  (Rendering|Material|SetColorParameterValueonMaterials a "C0" (CallFunction|AwBall :I 0))
  (Rendering|Material|SetColorParameterValueonMaterials a "C1" (CallFunction|AwBall :I 1))
  (Rendering|Material|SetColorParameterValueonMaterials a "C2" (CallFunction|AwBall :I 2))
  (Rendering|Material|SetColorParameterValueonMaterials a "C3" (CallFunction|AwBall :I 3))
  (Rendering|Material|SetColorParameterValueonMaterials a "C4" (CallFunction|AwBall :I 4))
  (Rendering|Material|SetColorParameterValueonMaterials a "C5" (CallFunction|AwBall :I 5))
  (Rendering|Material|SetColorParameterValueonMaterials a "C6" (CallFunction|AwBall :I 6))
  (Rendering|Material|SetColorParameterValueonMaterials a "C7" (CallFunction|AwBall :I 7))
  (Rendering|Material|SetColorParameterValueonMaterials a "C8" (CallFunction|AwBall :I 8))
  (Rendering|Material|SetScalarParameterValueonMaterials a "Coda" (G Coda))
  (CallFunction|AwPush :C a))

;;@ AwV2
;; Contraluz V2 (Mode 8, 11-17; plan tools/bp_fuentes/AttractWorlds/PLAN-CONTRALUZ-V2.md): por cuadro, los pulsos del eco
;; (lanzados RailBack s antes de que suene), el revelado de la trama, el cierre y lo que se empuja a los materiales.
;; 11-17 (Beltran): el polvo no reacciona a cada golpe; aparece con el progreso y, mientras se toca, empieza a girar y a
;; juntarse alrededor (TorPlay, SpinPlay x Progress^2), hasta el toro de la coda.
(fn AwV2 (Dt)
  (CallFunction|AwRailScan)
  (CallFunction|AwReveal :Dt Dt)
  (if (>= (G Phase) 2)
    (CallFunction|AwCodaStep :Dt Dt)
    (else
      (bind pg (Math|Float|Max(Float) (G Progress) (Math|Float|Clamp(Float) (/ (G PhaseT) (G StageTime)))))
      (S TorAmt (* (G TorPlay) pg))
      (S TorA (+ (G TorA) (* (* Dt (G TorSpeedA)) (* (G SpinPlay) pg))))
      (S TorB (+ (G TorB) (* (* Dt (G TorSpeedB)) (* (G SpinPlay) pg))))))
  (CallFunction|AwTramaPush)
  (if (== (G Mode) 9)
    (CallFunction|AwWellPush)))

;;@ AwRailScan
;; La misma prueba de cruce de AwEcho, adelantada RailBack s: cuando el bucle va a cruzar la fase de una nota guardada que
;; todavia va a sonar, sale el pulso de vuelta por su riel (AwRailLaunch) y llega justo cuando suena.
(fn AwRailScan ()
  (bind p (Math|Float|Fraction (/ (+ (G Clock) (G RailBack)) (G LoopLen))))
  (bind pp (G LoopP2))
  (for e (range (G EvCount))
    (bind ph (AR EvPh e))
    (if (and (and (> (AR EvBorn e) -1.0) (> (- (+ (G Clock) (G RailBack)) (AR EvBorn e)) (* 0.5 (G LoopLen)))) (or (> (AR EvLives e) 0) (>= (G Phase) 2)))
      (if (select (<= pp p) (and (> ph pp) (<= ph p)) (or (> ph pp) (<= ph p)))
        (CallFunction|AwRailLaunch :V (AR EvV e)))))
  (S LoopP2 p))

;;@ AwRailLaunch
;; Dos ranuras por voz (PulA, PulB = momento de llegada). Si las dos estan ocupadas, ese eco viaja sin verse.
(fn AwRailLaunch (V)
  (bind tt (+ (+ (G Clock) (G RailBack)) (G EchoLead)))
  (if (< (AR PulA V) (G Clock))
    (WR PulA V tt)
    (elif (< (AR PulB V) (G Clock))
      (WR PulB V tt))))

;;@ AwReveal
;; Rv: el revelado de la trama sigue a Shown con un paso bajo (RevTau), asi aparece despues del pulso; en la coda va a 1.
(fn AwReveal (Dt)
  (for i (range (G Voices))
    (bind tg (select (>= (G Phase) 2) 1.0 (AR Shown i)))
    (WR Rv i (+ (AR Rv i) (* (- tg (AR Rv i)) (Math|Float|Clamp(Float) (/ Dt (G RevTau))))))))

;;@ AwEta
;; Segundos que faltan para que llegue el pulso de vuelta de la voz V en la ranura Slot (99 = ninguno).
(fn AwEta (V Slot)
  (bind n (G Voices))
  (bind j (Math|Integer|Min(Integer) V (- n 1)))
  (bind t (- (select (== Slot 0) (AR PulA j) (AR PulB j)) (G Clock)))
  (return (select (and (< V n) (> t 0.0)) t 99.0)))

;;@ AwAgeU
;; Segundos desde el ultimo toque DEL USUARIO en la voz I (tope 8): el pulso de ida.
(fn AwAgeU (I)
  (bind n (G Voices))
  (return (select (< I n) (Math|Float|Min(Float) (- (G Clock) (AR LastU (Math|Integer|Min(Integer) I (- n 1)))) 8.0) 8.0)))

;;@ AwRvI
(fn AwRvI (I)
  (bind n (G Voices))
  (return (select (< I n) (AR Rv (Math|Integer|Min(Integer) I (- n 1))) 0.0)))

;;@ AwCodaBegin
;; Una vez, al empezar la coda: el hang tickea despues del director (asi AwCodaStep le apaga el Tick cada cuadro: no se puede
;; tocar mas; gotcha 635); se guarda el reposo de los pads y del cuerpo; se esconden los anillos.
(fn AwCodaBegin ()
  (S SpinEnd (Math|Float|Max(Float) (G Progress) (Math|Float|Clamp(Float) (/ (G PhaseT) (G StageTime)))))
  (if (G Dismantle)
    (CallFunction|AwCodaHang)))

;;@ AwCodaHang
;; Solo con bDismantle: el hang tickea despues del director (asi AwCodaStep le apaga el Tick: no se puede tocar mas; gotcha
;; 635); se guarda el reposo de los pads y del cuerpo; se esconden los anillos.
(fn AwCodaHang ()
  (Actor|Tick|AddTickPrerequisiteActor :self (G Harp) :PrerequisiteActor self)
  (for j (range (Utilities|Array|Length (Class|BPHarpSC|GetHangPads (G Harp))))
    (Utilities|Array|Add (G PadRest) (Transformation|GetWorldLocation (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetHangPads (G Harp)) j)))
    (Utilities|Array|Add (G PadGo) 0.0))
  (S BodyRest (Transformation|GetWorldLocation (Class|BPHarpSC|GetHangBody (G Harp))))
  (for j (range (Utilities|Array|Length (Class|BPHarpSC|GetHangRings (G Harp))))
    (Rendering|SetVisibility (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetHangRings (G Harp)) j) false false)))

;;@ AwCodaStep
;; La coda (reloj tc = PhaseT): el hang no responde; los pads se van volando por sus rieles (AwPadFly); el cuerpo se hunde en
;; el espejo y el instrumento se oculta; el polvo forma el toro (TorAmt 0 -> 1, giro con rampa de entrada y de salida).
(fn AwCodaStep (Dt)
  (bind tc (G PhaseT))
  (if (G Dismantle)
    (CallFunction|AwDismantle :Tc tc))
  (bind pg (Math|Float|Max(Float) (G Progress) (G SpinEnd)))
  (S TorAmt (Math|Float|Lerp (* (G TorPlay) pg) 1.0 (CallFunction|AwSS :A (G TorFrom) :B (G TorTo) :X tc)))
  (bind sv (* (Math|Float|Lerp (* (G SpinPlay) pg) 1.0 (CallFunction|AwSS :A (G TorFrom) :B (+ (G TorFrom) 6.0) :X tc)) (- 1.0 (CallFunction|AwSS :A (- (G EndHold) 8.0) :B (- (G EndHold) 4.0) :X tc))))
  (S TorA (+ (G TorA) (* (* Dt (G TorSpeedA)) sv)))
  (S TorB (+ (G TorB) (* (* Dt (G TorSpeedB)) sv))))

;;@ AwPadFly
;; El pad J se va por el riel de su voz hacia su montania: de agudos a graves, uno cada PadStagger s, el ding al final. Al
;; partir manda su pulso de ida (LastU) y su destello; vuela PadFlyTime s acelerando, baja a ras del espejo y se oculta.
(fn AwPadFly (J Tc)
  (bind pad (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetHangPads (G Harp)) J))
  (bind v (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetPadNote (G Harp)) J))
  (bind fv (Math|Conversions|ToFloat(Integer) v))
  (bind t0 (+ 0.6 (* (G PadStagger) (select (== v 0) 9.0 (- 8.0 fv)))))
  (bind u (Math|Float|Clamp(Float) (/ (- Tc t0) (G PadFlyTime))))
  (if (and (> u 0.0) (< (AR PadGo J) 0.5))
    (WR PadGo J 1.0)
    (WR LastU v (G Clock))
    (WR Flash v 1.0))
  (if (> u 0.0)
    (bind rest (AR PadRest J))
    (bind dx (- (.x rest) (.x (G EyePos))))
    (bind dy (- (.y rest) (.y (G EyePos))))
    (bind r0 (Math|Float|Max(Float) (Math|Float|Sqrt (+ (* dx dx) (* dy dy))) 10.0))
    (bind a0 (Math|Trig|Atan2(Degrees) dy dx))
    (bind a (* 0.0174533 (Math|Float|Lerp a0 (AR VoiceAz v) (CallFunction|AwSS :A 0.0 :B 0.4 :X u))))
    (bind r (Math|Float|Lerp r0 (* (G RailFarCm) (Math|Float|Lerp 1.0 0.45 (/ fv 8.0))) (* u (* u u))))
    (bind z (Math|Float|Lerp (.z rest) (- (.z (G EyePos)) 95.0) (CallFunction|AwSS :A 0.0 :B 0.33 :X u)))
    (Transformation|SetWorldLocation pad (Math|Vector|MakeVector :X (+ (.x (G EyePos)) (* r (Math|Trig|Cos(Radians) a))) :Y (+ (.y (G EyePos)) (* r (Math|Trig|Sin(Radians) a))) :Z z))
    (Rendering|SetVisibility pad (< u 1.0) false)))

;;@ AwTramaPush
;; A suelo, cielo y polvo: Fu (edad del toque del usuario), Ea/Eb (llegada del eco), Rv (revelado), Tor (toro).
(fn AwTramaPush ()
  (for L (range (Utilities|Array|Length (G AirComps)))
    (bind c (AR AirComps L))
    (Rendering|Material|SetColorParameterValueonMaterials c "Fu0" (Math|Color|MakeColor (CallFunction|AwAgeU :I 0) (CallFunction|AwAgeU :I 1) (CallFunction|AwAgeU :I 2) (CallFunction|AwAgeU :I 3)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Ea0" (Math|Color|MakeColor (CallFunction|AwEta :V 0 :Slot 0) (CallFunction|AwEta :V 1 :Slot 0) (CallFunction|AwEta :V 2 :Slot 0) (CallFunction|AwEta :V 3 :Slot 0)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Eb0" (Math|Color|MakeColor (CallFunction|AwEta :V 0 :Slot 1) (CallFunction|AwEta :V 1 :Slot 1) (CallFunction|AwEta :V 2 :Slot 1) (CallFunction|AwEta :V 3 :Slot 1)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Rv0" (Math|Color|MakeColor (CallFunction|AwRvI :I 0) (CallFunction|AwRvI :I 1) (CallFunction|AwRvI :I 2) (CallFunction|AwRvI :I 3)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Fu1" (Math|Color|MakeColor (CallFunction|AwAgeU :I 4) (CallFunction|AwAgeU :I 5) (CallFunction|AwAgeU :I 6) (CallFunction|AwAgeU :I 7)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Ea1" (Math|Color|MakeColor (CallFunction|AwEta :V 4 :Slot 0) (CallFunction|AwEta :V 5 :Slot 0) (CallFunction|AwEta :V 6 :Slot 0) (CallFunction|AwEta :V 7 :Slot 0)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Eb1" (Math|Color|MakeColor (CallFunction|AwEta :V 4 :Slot 1) (CallFunction|AwEta :V 5 :Slot 1) (CallFunction|AwEta :V 6 :Slot 1) (CallFunction|AwEta :V 7 :Slot 1)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Rv1" (Math|Color|MakeColor (CallFunction|AwRvI :I 4) (CallFunction|AwRvI :I 5) (CallFunction|AwRvI :I 6) (CallFunction|AwRvI :I 7)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Fu2" (Math|Color|MakeColor (CallFunction|AwAgeU :I 8) 8.0 8.0 8.0))
    (Rendering|Material|SetColorParameterValueonMaterials c "Ea2" (Math|Color|MakeColor (CallFunction|AwEta :V 8 :Slot 0) 99.0 99.0 99.0))
    (Rendering|Material|SetColorParameterValueonMaterials c "Eb2" (Math|Color|MakeColor (CallFunction|AwEta :V 8 :Slot 1) 99.0 99.0 99.0))
    (Rendering|Material|SetColorParameterValueonMaterials c "Rv2" (Math|Color|MakeColor (CallFunction|AwRvI :I 8) 0.0 0.0 0.0))
    (Rendering|Material|SetColorParameterValueonMaterials c "Tor" (Math|Color|MakeColor (G TorAmt) (G TorA) (G TorB) (G TorGlow)))))

;;@ AwDismantle
;; Solo con bDismantle (por ahora apagado: Beltran 11-17 "mantene el hang hasta el final, mas adelante vemos la animacion"):
;; el hang no responde; los pads se van por sus rieles (AwPadFly); el cuerpo se hunde en el espejo y el hang se oculta.
(fn AwDismantle (Tc)
  (Actor|Tick|SetActorTickEnabled :self (G Harp) :bEnabled false)
  (bind ub (Math|Float|Clamp(Float) (/ (- Tc (G BodyFrom)) (G BodySinkTime))))
  (Transformation|SetWorldLocation (Class|BPHarpSC|GetHangBody (G Harp)) (- (G BodyRest) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (* 90.0 (CallFunction|AwSS :A 0.0 :B 1.0 :X ub)))))
  (for j (range (Utilities|Array|Length (G PadRest)))
    (CallFunction|AwPadFly :J j :Tc Tc))
  (if (>= ub 1.0)
    (Rendering|SetActorHiddenInGame :self (G Harp) :bNewHidden true)))

;;@ AwWellAmp
;; V4: cuanto brilla el pozo de la voz I este cuadro (lo que antes calculaba cada pixel): carga x WellGlowK + (destello + florecer al
;; llegar el pulso de ida) x WellFlashK + exhalacion al lanzar el eco x WellBreathK.
(fn AwWellAmp (I)
  (bind u (CallFunction|AwAgeU :I I))
  (bind wf (* (CallFunction|AwSS :A (- (G RailOut) 0.25) :B (G RailOut) :X u) (Math|Float|Exp (/ (Math|Float|Max(Float) (- u (G RailOut)) 0.0) -1.8))))
  (bind xa (- (G RailBack) (CallFunction|AwEta :V I :Slot 0)))
  (bind xb (- (G RailBack) (CallFunction|AwEta :V I :Slot 1)))
  (bind ba (select (> xa 0.0) (* (/ xa 0.35) (Math|Float|Exp (- 1.0 (/ xa 0.35)))) 0.0))
  (bind bb (select (> xb 0.0) (* (/ xb 0.35) (Math|Float|Exp (- 1.0 (/ xb 0.35)))) 0.0))
  (bind sv (CallFunction|AwVal :I I))
  (bind fv (CallFunction|AwFl :I I))
  (return (select (< I (G Voices)) (+ (+ (* (G WellGlowK) sv) (* (G WellFlashK) (+ (* 0.2 fv) wf))) (* (G WellBreathK) (+ ba bb))) 0.0)))

;;@ AwWellPush
;; V4: las 9 amplitudes de los pozos (WA0..2) a suelo y cielo del valle.
(fn AwWellPush ()
  (bind w0 (Math|Color|MakeColor (CallFunction|AwWellAmp :I 0) (CallFunction|AwWellAmp :I 1) (CallFunction|AwWellAmp :I 2) (CallFunction|AwWellAmp :I 3)))
  (bind w1 (Math|Color|MakeColor (CallFunction|AwWellAmp :I 4) (CallFunction|AwWellAmp :I 5) (CallFunction|AwWellAmp :I 6) (CallFunction|AwWellAmp :I 7)))
  (bind w2 (Math|Color|MakeColor (CallFunction|AwWellAmp :I 8) 0.0 0.0 0.0))
  (bind hb (Transformation|GetWorldLocation (Class|BPHarpSC|GetHangBody (G Harp))))
  (bind ho (Math|Color|MakeColor (- (.x hb) (.x (G EyePos))) (- (.y hb) (.y (G EyePos))) (- (- (.z hb) (.z (G EyePos))) (G HangDrop)) 0.0))
  (for L (range (Utilities|Array|Length (G AirComps)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WA0" w0)
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WA1" w1)
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WA2" w2)
    (Rendering|Material|SetScalarParameterValueonMaterials (AR AirComps L) "DbgCut" (G DbgCut))
    (Rendering|Material|SetScalarParameterValueonMaterials (AR AirComps L) "CometHome" 1.0)
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "HangOff" ho)))
