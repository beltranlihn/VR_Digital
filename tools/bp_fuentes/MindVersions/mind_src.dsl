;; BP_MindDirector_SC (2026-11-16) - fuente de los grafos. (G X) getter, (S X v) setter, (AR X i) elemento i del arreglo X,
;; (WR X i v) escribe el elemento i. gen_mind_dsl.py los expande y escribe mind_dsl.json. Un bloque ;;@ = un grafo.
;; Las TRES versiones de Mind (revision con Fable, 11-16). Comparten la ameba principal (BP_LovingCell_SC) y la CARGA GRADUAL:
;; cada amebita entrega su energia en paquetes (Packets) que viajan como estela (NS_ThoughtMotes_SC) y llegan a la ameba; cada
;; llegada sube ChargeT y da un latido (Pulse); Charge sigue a ChargeT con un resorte (SpringW): crece, se ilumina hacia el
;; perla calido, se aviva. Calm (0-1) = quietud de cabeza y manos (o EEGIn si llega) -> GlobalState de la celula y EEG del fluido.
;;   Mode 0 LA CORRIENTE: el mundo avanza (TravelStep del fluido); las amebitas vienen hacia ti; mirar una la vacia en tu ameba;
;;          las que no miras pasan y quedan atras.
;;   Mode 1 AGUAS QUIETAS: las manos revuelven el agua; la quietud trae a las amebitas timidas, una por vez, y se funden.
;;   Mode 2 LA LINTERNA: penumbra; la mirada es un cono de luz; lo que alumbras despierta, suena y gotea luz a tu ameba.

;;@ EventGraph
(event EventBeginPlay
  (CallFunction|MdBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|MdStep :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))

;;@ MdBoot
;; Las amebitas (esfera + M_MindMote_SC, ocultas) y su lugar segun el modo (1: anillo al frente; 2: dispersas en un casquete);
;; (los sorteos se leen del arreglo: un bind de un nodo puro se re-sortea en cada uso) el pool de estelas (PacketPool, apagadas); el titulo de la palabra; la ameba; el fluido (manos solo en Aguas quietas).
(fn MdBoot ()
  (CallFunction|MdBootMain)
  (bind n (Math|Integer|Max(Integer) (G MoteCount) 1))
  (for i (range n)
    (bind sd (Math|Random|RandomFloatinRange :Min 0.0 :Max 1.0))
    (bind fi (/ (Math|Conversions|ToFloat(Integer) i) (Math|Float|Max(Float) (Math|Conversions|ToFloat(Integer) (- n 1)) 1.0)))
    (bind ys (select (== (G Mode) 1) (G StillYaw) (G LanternYaw)))
    (bind yw (+ (* ys (- (* 2.0 fi) 1.0)) (Math|Random|RandomFloatinRange :Min -6.0 :Max 6.0)))
    (bind pt (select (== (G Mode) 1) (Math|Random|RandomFloatinRange :Min -8.0 :Max 20.0) (Math|Random|RandomFloatinRange :Min -12.0 :Max 32.0)))
    (bind ds (select (== (G Mode) 1) (* (G StillRadius) (Math|Random|RandomFloatinRange :Min 0.85 :Max 1.15)) (Math|Random|RandomFloatinRange :Min 220.0 :Max 420.0)))
    (bind h (+ (G EyePos) (* (Math|Vector|GetForwardVector (Math|Rotator|MakeRotator :Roll 0.0 :Pitch pt :Yaw yw)) ds)))
    (Utilities|Array|Add (G MHome) h)
    (Utilities|Array|Add (G MPos) (AR MHome i))
    (Utilities|Array|Add (G MVel) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))
    (Utilities|Array|Add (G MState) 0)
    (Utilities|Array|Add (G MLaunched) 0)
    (Utilities|Array|Add (G MEnergy) 1.0)
    (Utilities|Array|Add (G MBorn) 0.0)
    (Utilities|Array|Add (G MEndAt) 0.0)
    (Utilities|Array|Add (G MLit) 0.0)
    (Utilities|Array|Add (G MSize) (* (G MoteSize) (Math|Random|RandomFloatinRange :Min (- 1.0 (G MoteSizeVar)) :Max (+ 1.0 (G MoteSizeVar)))))
    (Utilities|Array|Add (G MSeed) sd)
    (Utilities|Array|Add (G MApproach) 0.0)
    (Utilities|Array|Add (G MNoteAt) -1.0)
    (Utilities|Array|Add (G MNextDrip) 0.0)
    (Utilities|Array|Add (G MArrived) 0)
    (bind c (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
    (Transformation|SetMobility c "Movable")
    (Transformation|SetAbsolute c true true true)
    (Components|StaticMesh|SetStaticMesh c (G MoteMesh))
    (Rendering|Material|SetMaterial c 0 (G MoteMat))
    (Collision|SetCollisionEnabled c "NoCollision")
    (Rendering|SetCastShadow c false)
    (Transformation|SetWorldLocation c (AR MHome i))
    (Rendering|Material|SetScalarParameterValueonMaterials c "Seed" (AR MSeed i))
    (Rendering|Material|SetScalarParameterValueonMaterials c "Wob" (G MoteWob))
    (Rendering|Material|SetVectorParameterValueonMaterials c "Body" (Math|Conversions|ToVector(LinearColor) (Math|Color|Lerp(LinearColor) (G BodyA) (G BodyB) (AR MSeed i))))
    (Rendering|Material|SetVectorParameterValueonMaterials c "Rim" (Math|Conversions|ToVector(LinearColor) (G RimCol)))
    (Rendering|Material|SetVectorParameterValueonMaterials c "Glow" (Math|Conversions|ToVector(LinearColor) (G GlowCol)))
    (Rendering|SetVisibility c false false)
    (Utilities|Array|Add (G MComp) c)
    (bind wc (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
    (Transformation|SetMobility wc "Movable")
    (Transformation|SetAbsolute wc true true true)
    (Components|StaticMesh|SetStaticMesh wc (G WordMesh))
    (Collision|SetCollisionEnabled wc "NoCollision")
    (Rendering|SetCastShadow wc false)
    (Rendering|SetTranslucentSortPriority wc 110)
    (Transformation|SetWorldScale3D wc (Math|Vector|MakeVector :X (* 4.0 (G MoteWordScale)) :Y (G MoteWordScale) :Z 1.0))
    (Rendering|SetVisibility wc false false)
    (Rendering|Material|SetMaterial wc 0 (AR WordMats 0))
    (Utilities|Array|Add (G MWComp) wc)
    (Utilities|Array|Add (G MWord) 0)
    (Utilities|Array|Add (G MWTaken) -1.0)
    (Utilities|Array|Add (G MWVis) 0.0))
  (for j (range (Math|Integer|Max(Integer) (G PacketPool) 1))
    (Utilities|Array|Add (G PComp) (Niagara|SpawnSystematLocation :SystemTemplate (G PacketSystem) :Location (G MainHome) :bAutoDestroy false :bAutoActivate false))
    (Utilities|Array|Add (G PState) 0)
    (Utilities|Array|Add (G PFrom) (G MainHome))
    (Utilities|Array|Add (G PAt) 0.0)
    (Utilities|Array|Add (G PSrc) 0))
  (bind w (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
  (Transformation|SetMobility w "Movable")
  (Transformation|SetAbsolute w true true true)
  (Components|StaticMesh|SetStaticMesh w (G WordMesh))
  (Collision|SetCollisionEnabled w "NoCollision")
  (Rendering|SetCastShadow w false)
  (Rendering|SetTranslucentSortPriority w 110)
  (Transformation|SetWorldScale3D w (Math|Vector|MakeVector :X (* 4.0 (G WordScale)) :Y (G WordScale) :Z 1.0))
  (Rendering|SetVisibility w false false)
  (S WordComp w)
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
  (S RecvI -1)
  (S LastArr -99.0)
  (S PulseS 0.0)
  (S HapLast 0.0)
  (S HapNext 0.0)
  (S WordNext 0)
  (S WordAt -1.0)
  (S WordI -1)
  (S Target -1)
  (S StillNext -1)
  (S StillLeft 99)
  (S Phase 0)
  (S Clock 0.0)
  (S MainRevealAt -1.0)
  (S LightP -1.0)
  (S Calm 0.5)
  (S EyeFP (Math|Vector|MakeVector :X 1.0 :Y 0.0 :Z 0.0))
  (Utilities|IsValid (G Fluid)
    (:"Is Valid"
      (S GlowBase (Class|BPFluidMediumSC|GetGlowAmount (G Fluid)))
      (Class|BPFluidMediumSC|SetFakeEEG :self (G Fluid) :bFakeEEG false)
      (Class|BPFluidMediumSC|SetHandStir :self (G Fluid) :bHandStir (== (G Mode) 1))
      (Class|BPFluidMediumSC|SetTravelSpeed :self (G Fluid) :TravelSpeed (G TravelSpeed))
      (Class|BPFluidMediumSC|SetTravel :self (G Fluid) :bTravel false))))

;;@ MdBootMain
;; La ameba principal (de FdBootMain): lugar, giro, escala, vida propia, 6 colores y deriva sorteada. Nace oculta.
(fn MdBootMain ()
  (bind c (G Main))
  (Utilities|IsValid c
    (:"Is Valid"
      (S MainHome (Transformation|GetActorLocation :self c))
      (S MainRot (Transformation|GetActorRotation :self c))
      (S MainSc (Transformation|GetActorScale3D :self c))
      (S BaseLife (Math|Color|MakeColor (Class|BPLovingCellSC|GetNoiseAmount c) (Class|BPLovingCellSC|GetStrandCurl c) (Class|BPLovingCellSC|GetOrganicMotion c) (Class|BPLovingCellSC|GetFloatAmount c)))
      (S BasePulse (Class|BPLovingCellSC|GetPulseSpeed c))
      (S WF (Math|Vector|MakeVector :X (Math|Random|RandomFloatinRange :Min 0.6 :Max 1.5) :Y (Math|Random|RandomFloatinRange :Min 0.6 :Max 1.5) :Z (Math|Random|RandomFloatinRange :Min 0.6 :Max 1.5)))
      (S WP (Math|Vector|MakeVector :X (Math|Random|RandomFloatinRange :Min 0.0 :Max 6.2831853) :Y (Math|Random|RandomFloatinRange :Min 0.0 :Max 6.2831853) :Z (Math|Random|RandomFloatinRange :Min 0.0 :Max 6.2831853)))
      (Utilities|Array|Add (G OrigCol) (Class|BPLovingCellSC|GetAmoebaColor1 c))
      (Utilities|Array|Add (G OrigCol) (Class|BPLovingCellSC|GetAmoebaColor2 c))
      (Utilities|Array|Add (G OrigCol) (Class|BPLovingCellSC|GetMembraneColor c))
      (Utilities|Array|Add (G OrigCol) (Class|BPLovingCellSC|GetMembraneRim c))
      (Utilities|Array|Add (G OrigCol) (Class|BPLovingCellSC|GetOuterColor c))
      (Utilities|Array|Add (G OrigCol) (Class|BPLovingCellSC|GetDustColor c))
      (Rendering|SetActorHiddenInGame :self c :bNewHidden true)
      (CallFunction|MdLook :L 0.0))))

;;@ MdStep
;; Un cuadro: fases -> ojo y calma -> el modo -> cada amebita -> estelas -> la ameba -> la palabra -> el fluido.
;; Fases: 0 espera StartDelay -> 1 la etapa (StageTime s; Aguas quietas termina antes si ya se fundieron todas) -> 2 cierre
;; (EndHold s: la carga sube al menos a FloorCharge, FinaleSound) -> 3 bStageDone.
(fn MdStep (Dt)
  (S LastDt Dt)
  (S Clock (+ (G Clock) Dt))
  (S PhaseT (+ (G PhaseT) Dt))
  (if (and (== (G Phase) 0) (>= (G Clock) (G StartDelay)))
    (S Phase 1)
    (S PhaseT 0.0)
    (S MainRevealAt (G Clock))
    (S NextSpawn (+ (G Clock) 1.5))
    (CallFunction|MdHands)
    (if (> (G Mode) 0)
      (for i (range (Utilities|Array|Length (G MState)))
        (WR MState i 1)
        (WR MBorn i (+ (G Clock) (+ 1.0 (* (Math|Conversions|ToFloat(Integer) i) (select (== (G Mode) 1) 0.6 0.15))))))
      (else
        (CallFunction|MdTravel :On true)))
    (elif (and (== (G Phase) 1) (or (>= (G PhaseT) (G StageTime)) (and (== (G Mode) 1) (== (G StillLeft) 0))))
      (S Phase 2)
      (S PhaseT 0.0)
      (S ChargeT (Math|Float|Max(Float) (G ChargeT) (G FloorCharge)))
      (CallFunction|MdSound :Snd (G FinaleSound) :Vol (G SfxVol) :Pitch 1.0)
      (CallFunction|MdTravel :On false)
      (elif (and (== (G Phase) 2) (>= (G PhaseT) (G EndHold)))
        (S Phase 3)
        (S StageDone true))))
  (CallFunction|MdEye :Dt Dt)
  (if (== (G Mode) 0)
    (CallFunction|MdDrift :Dt Dt)
    (elif (== (G Mode) 1)
      (CallFunction|MdStill :Dt Dt)
      (else
        (CallFunction|MdLantern :Dt Dt))))
  (for i (range (Utilities|Array|Length (G MState)))
    (CallFunction|MdMote :I i))
  (CallFunction|MdPackets :Dt Dt)
  (CallFunction|MdMain :Dt Dt)
  (CallFunction|MdWord)
  (if (== (G Mode) 0)
    (CallFunction|MdCollect :Dt Dt))
  (Utilities|IsValid (G Fluid)
    (:"Is Valid"
      (S HandV (Math|Float|Max(Float) (Math|Vector|Distance(Vector) (Class|BPFluidMediumSC|GetHandVL (G Fluid)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0)) (Math|Vector|Distance(Vector) (Class|BPFluidMediumSC|GetHandVR (G Fluid)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
      (Class|BPFluidMediumSC|SetEEG :self (G Fluid) :EEG (G Calm)))))

;;@ MdEye
;; El ojo (EyeL, EyeF): la camara; sin camara o con bDebugAuto, uno simulado (corriente: mira la amebita mas cercana 75 % del
;; tiempo; quietud: al frente; linterna: barre +-60 grados). Calm: quietud de la cabeza (grados/s entre CalmLoDeg y CalmHiDeg)
;; por quietud de las manos (velocidad del fluido, HandLo-HandHi cm/s); EEGIn >= 0 la mezcla con EEGWeight. Sube con CalmSmooth,
;; baja 4 veces mas rapido. Prueba de quietud: un sobresalto cada 20 s. HandV lo escribe MdStep (un cuadro de retraso).
(fn MdEye (Dt)
  (S EyeL (G EyePos))
  (if (== (G Mode) 2)
    (S EyeF (Math|Vector|GetForwardVector (Math|Rotator|MakeRotator :Roll 0.0 :Pitch (+ 10.0 (* 12.0 (Math|Trig|Sin(Radians) (* 0.13 (G Clock))))) :Yaw (* 60.0 (Math|Trig|Sin(Radians) (* 0.21 (G Clock)))))))
    (else
      (S GBest -1)
      (S GBestDot 99999.0)
      (if (== (G Mode) 0)
        (for i (range (Utilities|Array|Length (G MState)))
          (bind p (AR MPos i))
          (if (and (and (== (AR MState i) 1) (> (AR MEnergy i) 0.0)) (and (> (.x p) (+ (.x (G EyePos)) 80.0)) (< (.x p) (G GBestDot))))
            (S GBestDot (.x p))
            (S GBest i))))
      (S EyeF (select (and (>= (G GBest) 0) (< (Math|Float|Fraction (/ (G Clock) 6.0)) 0.75)) (Math|Vector|Normalize (- (AR MPos (Math|Integer|Max(Integer) (G GBest) 0)) (G EyeL))) (Math|Vector|MakeVector :X 1.0 :Y 0.0 :Z 0.0)))))
  (if (not (G DebugAuto))
    (CallFunction|MdCam))
  (bind ang (/ (* 57.3 (Math|Vector|Distance(Vector) (G EyeF) (G EyeFP))) (Math|Float|Max(Float) Dt 0.001)))
  (bind q (* (- 1.0 (CallFunction|MdSS :A (G CalmLoDeg) :B (G CalmHiDeg) :X ang)) (- 1.0 (CallFunction|MdSS :A (G HandLo) :B (G HandHi) :X (G HandV)))))
  (bind q2 (select (and (G DebugAuto) (== (G Mode) 1)) (select (< (Math|Float|Fraction (/ (G Clock) 20.0)) 0.85) 1.0 0.0) q))
  (bind raw (select (>= (G EEGIn) 0.0) (Math|Float|Lerp q2 (G EEGIn) (G EEGWeight)) q2))
  (S Calm (Math|Interpolation|FInterpTo :Current (G Calm) :Target raw :DeltaTime Dt :InterpSpeed (select (< raw (G Calm)) (* 4.0 (G CalmSmooth)) (G CalmSmooth))))
  (S EyeFP (G EyeF)))

;;@ MdGaze
;; Corriente: Target = la amebita viva, con energia y ya aparecida, mas centrada dentro del cono (GazeDeg para entrar, GazeOut
;; para la que ya se mira), dentro de SelDist y con su palabra ya visible (MWVis >= 0,8): primero se lee, despues se elige.
(fn MdGaze ()
  (S GBest -1)
  (S GBestDot -2.0)
  (for i (range (Utilities|Array|Length (G MState)))
    (bind d (Math|Vector|DotProduct (Math|Vector|Normalize (- (AR MPos i) (G EyeL))) (G EyeF)))
    (if (and (and (== (AR MState i) 1) (> (AR MEnergy i) 0.0)) (and (>= (- (G Clock) (AR MBorn i)) (* 0.9 (G AppearTime))) (and (and (>= d (Math|Trig|Cos(Degrees) (select (== i (G Target)) (G GazeOut) (G GazeDeg)))) (> d (G GBestDot))) (and (< (Math|Vector|Distance(Vector) (AR MPos i) (G EyeL)) (G SelDist)) (or (== i (G Target)) (>= (AR MWVis i) 0.8))))))
      (S GBestDot d)
      (S GBest i)))
  (S Target (G GBest)))

;;@ MdSpawn
;; Corriente: la amebita I nace a SpawnDist cm por delante, en un carril que pasa a PassMin-LaneWide cm a un lado (la primera,
;; casi al centro) y a LaneLo-LaneHi cm de altura respecto de los ojos; viene con la corriente mas su nado (Swim).
(fn MdSpawn (I First)
  (bind sn (Math|Conversions|ToFloat(Integer) (G Spawned)))
  (bind sg (select (< (Math|Float|Fraction (* sn 0.5)) 0.25) -1.0 1.0))
  (bind y (select First 55.0 (* sg (Math|Float|Lerp (G PassMin) (G LaneWide) (Math|Float|Fraction (+ (* sn 0.618034) 0.3))))))
  (bind zz (select First 10.0 (Math|Float|Lerp (G LaneLo) (G LaneHi) (Math|Float|Fraction (+ (* sn 0.381966) 0.7)))))
  (WR MPos I (+ (G EyePos) (Math|Vector|MakeVector :X (G SpawnDist) :Y y :Z zz)))
  (WR MVel I (Math|Vector|MakeVector :X (* -1.0 (+ (G TravelSpeed) (* (G Swim) (Math|Random|RandomFloatinRange :Min 0.6 :Max 1.4)))) :Y (Math|Random|RandomFloatinRange :Min -3.0 :Max 3.0) :Z (Math|Random|RandomFloatinRange :Min -2.0 :Max 2.0)))
  (WR MState I 1)
  (WR MBorn I (G Clock))
  (WR MEnergy I 1.0)
  (WR MLaunched I 0)
  (WR MLit I 0.0)
  (bind pw (CallFunction|MdPick))
  (WR MWord I pw)
  (WR MWTaken I -1.0)
  (WR MWVis I 0.0)
  (WR MArrived I 0)
  (Rendering|Material|SetMaterial (AR MWComp I) 0 (AR WordMats (AR MWord I))))

;;@ MdDrift
;; LA CORRIENTE. Nace una amebita cada SpawnGap s (+-25 %) mientras dura la etapa; todas avanzan hacia ti; la que miras se
;; enciende y se vacia en DeliverTime s (MdDeliver); las que pasan detras de ti (120 cm) se liberan.
(fn MdDrift (Dt)
  (CallFunction|MdGaze)
  (if (and (== (G Phase) 1) (>= (G Clock) (G NextSpawn)))
    (S SpawnSlot -1)
    (for i (range (Utilities|Array|Length (G MState)))
      (if (and (== (AR MState i) 0) (< (G SpawnSlot) 0))
        (S SpawnSlot i)))
    (if (>= (G SpawnSlot) 0)
      (CallFunction|MdSpawn :I (G SpawnSlot) :First (== (G Spawned) 0))
      (S Spawned (+ (G Spawned) 1)))
    (S NextSpawn (+ (G Clock) (* (G SpawnGap) (Math|Random|RandomFloatinRange :Min 0.75 :Max 1.25)))))
  (for i (range (Utilities|Array|Length (G MState)))
    (bind st (AR MState i))
    (if (> st 0)
      (WR MPos i (+ (AR MPos i) (* (AR MVel i) Dt)))
      (WR MLit i (Math|Interpolation|FInterpTo :Current (AR MLit i) :Target (select (== i (G Target)) 1.0 (G LitBase)) :DeltaTime Dt :InterpSpeed (G LitSpeed)))
      (if (< (.x (AR MPos i)) (- (.x (G EyePos)) 120.0))
        (WR MState i 0)
        (elif (and (== st 1) (== i (G Target)))
          (CallFunction|MdDeliver :I i :Dt Dt :Rate (/ 1.0 (Math|Float|Max(Float) (G DeliverTime) 0.2))))))))

;;@ MdStill
;; AGUAS QUIETAS. Con calma (Calm sobre CalmNeed), la primera amebita que queda (StillNext) se acerca a tu ameba en
;; ApproachTime s; con movimiento retrocede (ScatterTime) y todas se apartan JoltCm (Jolt). Al llegar (MApproach 1) se funde:
;; se vacia en MergeTime s. En el cierre llegan todas solas. StillLeft = las que faltan.
(fn MdStill (Dt)
  (bind cf (CallFunction|MdSS :A (- (G CalmNeed) 0.15) :B (+ (G CalmNeed) 0.15) :X (G Calm)))
  (S Jolt (Math|Interpolation|FInterpTo :Current (G Jolt) :Target (- 1.0 (CallFunction|MdSS :A 0.15 :B 0.5 :X (G Calm))) :DeltaTime Dt :InterpSpeed 3.0))
  (S StillNext -1)
  (S StillLeft 0)
  (for i (range (Utilities|Array|Length (G MState)))
    (if (== (AR MState i) 1)
      (S StillLeft (+ (G StillLeft) 1))
      (if (and (< (G StillNext) 0) (< (AR MApproach i) 1.0))
        (S StillNext i))))
  (bind mc (Transformation|GetActorLocation :self (G Main)))
  (for i (range (Utilities|Array|Length (G MState)))
    (if (== (AR MState i) 1)
      (bind ap (AR MApproach i))
      (bind fin (== (G Phase) 2))
      (WR MApproach i (Math|Float|Clamp(Float) (select (or fin (== i (G StillNext))) (+ ap (- (/ (* Dt (select fin 1.0 cf)) (select fin 2.0 (Math|Float|Max(Float) (G ApproachTime) 0.5))) (/ (* Dt (* 0.5 (select fin 0.0 (- 1.0 cf)))) (Math|Float|Max(Float) (G ScatterTime) 0.2)))) (- ap (/ (* Dt (* 0.5 (- 1.0 cf))) (Math|Float|Max(Float) (G ScatterTime) 0.2))))))
      (bind a0 (AR MApproach i))
      (bind a (* (* a0 a0) (- 3.0 (* 2.0 a0))))
      (bind hm (AR MHome i))
      (bind dst (+ mc (* (Math|Vector|Normalize (- hm mc)) (G MergeGap))))
      (WR MPos i (+ (Math|Vector|Lerp(Vector) hm dst a) (* (Math|Vector|Normalize (- hm (G EyePos))) (* (G JoltCm) (* (G Jolt) (- 1.0 a))))))
      (WR MLit i (Math|Interpolation|FInterpTo :Current (AR MLit i) :Target (+ (G LitBase) (* (- 1.0 (G LitBase)) (* a cf))) :DeltaTime Dt :InterpSpeed 3.0))
      (if (>= (AR MApproach i) 1.0)
        (CallFunction|MdDeliver :I i :Dt Dt :Rate (/ 1.0 (Math|Float|Max(Float) (G MergeTime) 0.2)))))))

;;@ MdLantern
;; LA LINTERNA. La mirada es un cono suave (LanternDeg, se abre 8 grados con la calma). Lo alumbrado se enciende (MLit) y se
;; apaga despacio (LitHold s); al despertar suena su nota (Notes); mientras esta encendido gotea un paquete cada DripGap/MLit s
;; hasta vaciarse. El fluido sigue lo encendido (GlowAmount de LanternDark a 1). En el cierre todo se enciende solo.
(fn MdLantern (Dt)
  (bind cn (Math|Trig|Cos(Degrees) (+ (G LanternDeg) (* 8.0 (G Calm)))))
  (S LitSum 0.0)
  (for i (range (Utilities|Array|Length (G MState)))
    (if (== (AR MState i) 1)
      (bind d (Math|Vector|DotProduct (Math|Vector|Normalize (- (AR MPos i) (G EyeL))) (G EyeF)))
      (bind w0 (CallFunction|MdSS :A cn :B (- 1.0 (* 0.25 (- 1.0 cn))) :X d))
      (bind w (select (== (G Phase) 2) (Math|Float|Max(Float) w0 (Math|Float|Clamp(Float) (/ (G PhaseT) 4.0))) (select (>= (- (G Clock) (AR MBorn i)) (G AppearTime)) w0 0.0)))
      (WR MLit i (Math|Float|Max(Float) (- (AR MLit i) (/ Dt (Math|Float|Max(Float) (G LitHold) 0.5))) w))
      (bind lt (AR MLit i))
      (S LitSum (+ (G LitSum) lt))
      (if (and (> w 0.6) (< (AR MNoteAt i) 0.0))
        (WR MNoteAt i (G Clock))
        (CallFunction|MdSound :Snd (G NoteSound) :Vol (G NoteVol) :Pitch (AR Notes (Math|Integer|Min(Integer) i (- (Utilities|Array|Length (G Notes)) 1))))
        (elif (< lt 0.15)
          (WR MNoteAt i -1.0)))
      (if (and (and (> lt 0.35) (> (AR MEnergy i) 0.0)) (>= (G Clock) (AR MNextDrip i)))
        (WR MEnergy i (Math|Float|Max(Float) (- (AR MEnergy i) (/ 1.0 (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G Packets) 1)))) 0.0))
        (WR MNextDrip i (+ (G Clock) (/ (G DripGap) (Math|Float|Max(Float) lt 0.35))))
        (CallFunction|MdLaunch :I i))))
  (Utilities|IsValid (G Fluid)
    (:"Is Valid"
      (Class|BPFluidMediumSC|SetGlowAmount :self (G Fluid) :GlowAmount (* (G GlowBase) (Math|Float|Lerp (G LanternDark) 1.0 (Math|Float|Clamp(Float) (/ (* 2.0 (G LitSum)) (Math|Float|Max(Float) (Math|Conversions|ToFloat(Integer) (Utilities|Array|Length (G MState))) 1.0)))))))))

;;@ MdDeliver
;; La amebita I entrega energia a ritmo Rate (1/s): baja MEnergy y lanza un paquete cada vez que cruza un 1/Packets. Vacia y
;; con todos sus paquetes lanzados: MdDone. Lo entregado a medias ya llego (no hay que terminarla).
(fn MdDeliver (I Dt Rate)
  (bind np (Math|Integer|Max(Integer) (G Packets) 1))
  (WR MEnergy I (Math|Float|Max(Float) (- (AR MEnergy I) (* Dt Rate)) 0.0))
  (bind k (Math|Float|Round (- (* (- 1.0 (AR MEnergy I)) (Math|Conversions|ToFloat(Integer) np)) 0.499)))
  (if (< (AR MLaunched I) k)
    (WR MLaunched I (+ (AR MLaunched I) 1))
    (CallFunction|MdLaunch :I I)
    (if (and (== (G Mode) 0) (< (AR MWTaken I) 0.0))
      (CallFunction|MdTake :I I)))
  (if (and (<= (AR MEnergy I) 0.0) (>= (AR MLaunched I) np))
    (CallFunction|MdDone :I I)))

;;@ MdDone
;; Vacia: se va (MState 2, se encoge en 0,8 s) y, si hay palabras, la ameba recibe la siguiente (bWords).
(fn MdDone (I)
  (WR MState I 2)
  (WR MEndAt I (G Clock))
  (if (and (and (G Words) (not (== (G Mode) 0))) (> (Utilities|Array|Length (G WordMats)) 0))
    (S WordI (select (>= (+ (G WordI) 1) (Utilities|Array|Length (G WordMats))) 0 (+ (G WordI) 1)))
    (S WordAt (G Clock))
    (Rendering|Material|SetMaterial (G WordComp) 0 (AR WordMats (G WordI)))))

;;@ MdMote
;; Lo que se ve de la amebita I: aparece (AppearTime, ease-out), se encoge con lo entregado (ShrinkBy), ondula de lado
;; (SwayAmp) y se va al vaciarse (0,8 s). Lit = su brillo interno; en la linterna su cuerpo sale de la penumbra (MoteDark).
(fn MdMote (I)
  (bind c (AR MComp I))
  (bind st (AR MState I))
  (bind ap0 (Math|Float|Clamp(Float) (/ (- (G Clock) (AR MBorn I)) (Math|Float|Max(Float) (G AppearTime) 0.1))))
  (bind ap (- 1.0 (* (- 1.0 ap0) (- 1.0 ap0))))
  (bind vn0 (select (== st 2) (- 1.0 (Math|Float|Clamp(Float) (/ (- (G Clock) (AR MEndAt I)) 0.8))) 1.0))
  (bind vn (* (* vn0 vn0) (- 3.0 (* 2.0 vn0))))
  (bind sz (* (AR MSize I) (* (* ap vn) (Math|Float|Lerp (- 1.0 (G ShrinkBy)) 1.0 (AR MEnergy I)))))
  (if (and (== st 2) (<= vn0 0.0))
    (WR MState I 0))
  (Rendering|SetVisibility c (and (> st 0) (> sz 0.0005)) false)
  (bind sd (* 6.2831853 (AR MSeed I)))
  (bind ml (+ (AR MPos I) (Math|Vector|MakeVector :X 0.0 :Y (* (G SwayAmp) (Math|Trig|Sin(Radians) (+ (* 0.37 (G Clock)) sd))) :Z (* (* 0.6 (G SwayAmp)) (Math|Trig|Sin(Radians) (+ (* 0.29 (G Clock)) (* 1.7 sd)))))))
  (if (== (G Mode) 0)
    (CallFunction|MdMoteWord :I I :P ml :Sz sz))
  (if (> st 0)
    (Transformation|SetWorldLocation c ml)
    (Transformation|SetWorldScale3D c (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (Math|Float|Max(Float) sz 0.0005)))
    (Rendering|Material|SetScalarParameterValueonMaterials c "Lit" (AR MLit I))
    (if (< (G MoteDark) 0.999)
      (bind dk (Math|Float|Lerp (G MoteDark) 1.0 (AR MLit I)))
      (Rendering|Material|SetVectorParameterValueonMaterials c "Body" (Math|Conversions|ToVector(LinearColor) (* (Math|Color|Lerp(LinearColor) (G BodyA) (G BodyB) (AR MSeed I)) dk)))
      (Rendering|Material|SetVectorParameterValueonMaterials c "Rim" (Math|Conversions|ToVector(LinearColor) (* (G RimCol) dk))))))

;;@ MdLaunch
;; Un paquete de energia de la amebita I: toma una estela libre del pool, la pone en la amebita y la prende. Sin estela libre,
;; la energia llega igual al instante (no se pierde).
(fn MdLaunch (I)
  (S SpawnSlot -1)
  (for j (range (Utilities|Array|Length (G PState)))
    (if (and (== (AR PState j) 0) (< (G SpawnSlot) 0))
      (S SpawnSlot j)))
  (if (< (G SpawnSlot) 0)
    (S ChargeT (+ (G ChargeT) (/ 1.0 (* (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G Packets) 1)) (Math|Float|Max(Float) (G FillMotes) 1.0)))))
    (WR MArrived I (+ (AR MArrived I) 1))
    (S RecvI I)
    (S LastArr (G Clock))
    (else
      (bind j (G SpawnSlot))
      (bind m (AR PComp j))
      (WR PState j 1)
      (WR PAt j (G Clock))
      (WR PFrom j (AR MPos I))
      (WR PSrc j I)
      (Transformation|SetWorldLocation m (AR MPos I))
      (Niagara|SetNiagaraVariable(Position) m "Target" (Transformation|GetActorLocation :self (G Main)))
      (Niagara|SetNiagaraVariable(Float) m "Push" (G FlyPush))
      (Niagara|SetNiagaraVariable(Float) m "Pull" 0.0)
      (Niagara|SetNiagaraVariable(Float) m "Radius" (G FlyRadius))
      (Niagara|SetNiagaraVariable(Float) m "Noise" (G FlyNoise))
      (Niagara|SetNiagaraVariable(Float) m "Life" (Math|Float|Max(Float) (G FlyLife) 0.2))
      (Niagara|SetNiagaraVariable(Float) m "SpawnRate" (G FlyRate))
      (Niagara|SetNiagaraVariable(Float) m "Fade" 1.0)
      (Niagara|SetNiagaraVariable(LinearColor) m "OrbColor" (Math|Color|NewOpacity(LinearColor) (G GlowCol) (G FlyAlpha)))
      (Niagara|SetNiagaraVariable(Float) m "SizeMin" (G FlySize))
      (Niagara|SetNiagaraVariable(Float) m "SizeMax" (* 2.0 (G FlySize)))
      (Components|Activation|Activate m true))))

;;@ MdPackets
;; Cada estela en vuelo viaja de su amebita al nucleo de la ameba por una curva (Bezier con arco FlyArc hacia arriba) en
;; FlyTime s, acelerando al final. Al llegar: ChargeT sube 1/(Packets x FillMotes), Pulse += PulseKick (tope 1,5), suena la
;; cuenta (su nota sube con la carga) y un toque haptico (HapticScale). Despues deja morir su estela y se libera.
(fn MdPackets (Dt)
  (S InFlight 0)
  (bind mc (Transformation|GetActorLocation :self (G Main)))
  (for j (range (Utilities|Array|Length (G PState)))
    (bind st (AR PState j))
    (bind m (AR PComp j))
    (if (== st 1)
      (S InFlight (+ (G InFlight) 1))
      (bind t (Math|Float|Clamp(Float) (/ (- (G Clock) (AR PAt j)) (Math|Float|Max(Float) (G FlyTime) 0.1))))
      (bind u (* t t))
      (bind p0 (AR PFrom j))
      (bind ct (+ (* (+ p0 mc) 0.5) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (G FlyArc))))
      (Transformation|SetWorldLocation m (+ (+ (* p0 (* (- 1.0 u) (- 1.0 u))) (* ct (* 2.0 (* u (- 1.0 u))))) (* mc (* u u))))
      (if (>= t 1.0)
        (Niagara|SetNiagaraVariable(Float) m "SpawnRate" 0.0)
        (WR PState j 2)
        (WR PAt j (G Clock))
        (S ChargeT (+ (G ChargeT) (/ 1.0 (* (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G Packets) 1)) (Math|Float|Max(Float) (G FillMotes) 1.0)))))
        (S Pulse (Math|Float|Min(Float) (+ (G Pulse) (G PulseKick)) 1.5))
        (bind src (AR PSrc j))
        (WR MArrived src (+ (AR MArrived src) 1))
        (S RecvI src)
        (S LastArr (G Clock))
        (bind ni (Math|Integer|Min(Integer) (Math|Float|Round (* (Math|Float|Clamp(Float) (G ChargeT)) 9.0)) (- (Utilities|Array|Length (G Notes)) 1)))
        (CallFunction|MdSound :Snd (G BeadSound) :Vol (G BeadVol) :Pitch (* 0.5 (AR Notes (Math|Integer|Max(Integer) ni 0))))
        (if (not (== (G Mode) 0))
          (CallFunction|MdPulseHaptic)))
      (elif (and (== st 2) (>= (G Clock) (+ (AR PAt j) (+ (G FlyLife) 0.3))))
        (WR PState j 0)
        (Components|Activation|Deactivate m)))))

;;@ MdMain
;; La ameba principal. Charge sigue a ChargeT con un resorte criticamente amortiguado (SpringW rad/s): sube sin escalones y sin
;; pasarse. Pulse (los latidos de cada llegada) decae en PulseDecay s. Escala MainScaleLo -> MainScaleHi con smootherstep de
;; Charge (LINEAL desde 2026-11-20: cada amebita suma lo mismo y el tamano queda), +PulseScale por latido; aparece con ease-out-back (RevealTime). Vida y brazos se avivan con Charge (AwakeLife,
;; AwakeCurl, en LifeSteps escalones); GlobalState = Calm x StateCalm; Agitation de AgitActive a AgitCalm con la calma, mas
;; PulseAgit por latido. Luz L = Charge + PulseLight x Pulse (MdLook, solo si cambio). Deriva y balanceo como en Feed.
(fn MdMain (Dt)
  (bind c (G Main))
  (Utilities|IsValid c
    (:"Is Valid"
      (bind w (G SpringW))
      (S ChargeT (Math|Float|Min(Float) (G ChargeT) 1.0))
      (S ChargeV (+ (G ChargeV) (* Dt (- (* (* w w) (- (G ChargeT) (G Charge))) (* (* 2.0 w) (G ChargeV))))))
      (S Charge (Math|Float|Clamp(Float) (+ (G Charge) (* Dt (G ChargeV)))))
      (S Pulse (* (G Pulse) (Math|Float|Clamp(Float) (- 1.0 (/ Dt (Math|Float|Max(Float) (G PulseDecay) 0.05))))))
      (S PulseS (Math|Interpolation|FInterpTo :Current (G PulseS) :Target (G Pulse) :DeltaTime Dt :InterpSpeed 9.0))
      (bind npk (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G Packets) 1)))
      (bind rtg (Math|Float|Clamp(Float) (select (and (>= (G RecvI) 0) (< (- (G Clock) (G LastArr)) (G RecvHold))) (/ (Math|Conversions|ToFloat(Integer) (AR MArrived (Math|Integer|Max(Integer) (G RecvI) 0))) npk) 0.0)))
      (S Recv (select (> rtg (G Recv)) (Math|Interpolation|FInterpTo :Current (G Recv) :Target rtg :DeltaTime Dt :InterpSpeed (G RecvRise)) (Math|Float|Max(Float) (- (G Recv) (* Dt (G RecvFall))) rtg)))
      (bind rs (CallFunction|MdSS :A 0.0 :B 1.0 :X (G Recv)))
      (bind e0 (G Charge))
      (bind e (* (* (* e0 e0) e0) (+ (* e0 (- (* e0 6.0) 15.0)) 10.0)))
      (bind ps (G PulseS))
      (bind ra (G MainRevealAt))
      (bind rv (select (< ra 0.0) 0.0 (Math|Float|Clamp(Float) (/ (- (G Clock) ra) (Math|Float|Max(Float) (G RevealTime) 0.1)))))
      (bind xr (- rv 1.0))
      (bind rb (Math|Float|Max(Float) (+ 1.0 (+ (* 1.8 (* (* xr xr) xr)) (* 0.8 (* xr xr)))) 0.001))
      (bind sc (* rb (* (Math|Float|Lerp (G MainScaleLo) (G MainScaleHi) e0) (+ (+ 1.0 (* (G PulseScale) ps)) (* (G RecvScale) rs)))))
      (bind ns (Math|Float|Max(Float) (G LifeSteps) 1.0))
      (bind ml (+ 1.0 (* (- (G AwakeLife) 1.0) e)))
      (bind mk (+ 1.0 (* (- (G AwakeCurl) 1.0) e)))
      (bind (lN lK lM lF) (Utilities|Struct|BreakLinearColor (G BaseLife)))
      (bind wf (G WF))
      (bind wp (G WP))
      (bind tw (* (* 6.2831853 (G DriftHz)) (G Clock)))
      (bind dr (Math|Vector|MakeVector :X (+ (Math|Trig|Sin(Radians) (+ (* tw (.x wf)) (.x wp))) (* 0.5 (Math|Trig|Sin(Radians) (+ (* tw (* 2.236 (.x wf))) (* 2.0 (.y wp)))))) :Y (+ (Math|Trig|Sin(Radians) (+ (* tw (.y wf)) (.y wp))) (* 0.5 (Math|Trig|Sin(Radians) (+ (* tw (* 2.236 (.y wf))) (* 2.0 (.z wp)))))) :Z (* 0.7 (+ (Math|Trig|Sin(Radians) (+ (* tw (.z wf)) (.z wp))) (* 0.5 (Math|Trig|Sin(Radians) (+ (* tw (* 2.236 (.z wf))) (* 2.0 (.x wp)))))))))
      (Transformation|SetActorLocation :self c :NewLocation (+ (G MainHome) (* dr (G DriftAmp))))
      (bind hr (G MainRot))
      (bind wr (G WanderRot))
      (Transformation|SetActorRotation :self c :NewRotation (Math|Rotator|MakeRotator :Roll (+ (.roll hr) (* wr (Math|Trig|Sin(Radians) (+ (* tw (* 0.83 (.y wf))) (.z wp))))) :Pitch (+ (.pitch hr) (* (* 0.6 wr) (Math|Trig|Sin(Radians) (+ (* tw (* 0.71 (.z wf))) (.x wp))))) :Yaw (+ (.yaw hr) (* wr (Math|Trig|Sin(Radians) (+ (* tw (* 0.67 (.x wf))) (.y wp)))))))
      (Transformation|SetActorScale3D :self c :NewScale3D (* (G MainSc) sc))
      (Rendering|SetActorHiddenInGame :self c :bNewHidden (<= rv 0.0))
      (Class|BPLovingCellSC|SetGlobalState :self c :GlobalState (* (G Calm) (G StateCalm)))
      (Class|BPLovingCellSC|SetAgitation :self c :Agitation (+ (Math|Float|Lerp (G AgitActive) (G AgitCalm) (G Calm)) (* (G PulseAgit) ps)))
      (Class|BPLovingCellSC|SetNoiseAmount :self c :NoiseAmount (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* ns (Math|Float|Min(Float) (* (* lN ml) (+ 1.0 (* (G RecvNoise) rs))) 2.0)))) ns))
      (Class|BPLovingCellSC|SetStrandCurl :self c :StrandCurl (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* ns (Math|Float|Min(Float) (* lK mk) 2.0)))) ns))
      (Class|BPLovingCellSC|SetOrganicMotion :self c :OrganicMotion (/ (Math|Conversions|ToFloat(Integer) (Math|Float|Round (* ns (* (* lM ml) (+ 1.0 (* (* 0.5 (G RecvNoise)) rs)))))) ns))
      (Class|BPLovingCellSC|SetFloatAmount :self c :FloatAmount (* lF ml))
      (Class|BPLovingCellSC|SetPulseSpeed :self c :PulseSpeed (* (G BasePulse) ml))
      (bind L (+ (+ e (* (G PulseLight) ps)) (* (G RecvLight) rs)))
      (if (> (Math|Float|Absolute(Float) (- L (G LightP))) (G LightTol))
        (S LightP L)
        (CallFunction|MdLook :L L)))))

;;@ MdLook
;; Pinta la ameba con luz L (0 apagada, 1 cargada, > 1 latido) sobre sus colores originales (MdMix) y la empuja (PushLook);
;; la envoltura y el polvo van directo al material.
(fn MdLook (L)
  (bind c (G Main))
  (Class|BPLovingCellSC|SetAmoebaColor1 :self c :AmoebaColor1 (CallFunction|MdMix :C (AR OrigCol 0) :L L))
  (Class|BPLovingCellSC|SetAmoebaColor2 :self c :AmoebaColor2 (CallFunction|MdMix :C (AR OrigCol 1) :L L))
  (Class|BPLovingCellSC|SetMembraneColor :self c :MembraneColor (CallFunction|MdMix :C (AR OrigCol 2) :L L))
  (Class|BPLovingCellSC|SetMembraneRim :self c :MembraneRim (CallFunction|MdMix :C (AR OrigCol 3) :L L))
  (Class|BPLovingCellSC|SetOuterColor :self c :OuterColor (CallFunction|MdMix :C (AR OrigCol 4) :L L))
  (Class|BPLovingCellSC|SetDustColor :self c :DustColor (CallFunction|MdMix :C (AR OrigCol 5) :L L))
  (Class|BPLovingCellSC|PushLook :self c)
  (Rendering|Material|SetColorParameterValueonMaterials (Class|BPLovingCellSC|GetOuterShell c) "OuterCol" (Math|Color|NewOpacity(LinearColor) (Class|BPLovingCellSC|GetOuterColor c) (Class|BPLovingCellSC|GetOuterOpacity c)))
  (Rendering|Material|SetColorParameterValueonMaterials (Class|BPLovingCellSC|GetDust c) "DustCol" (Class|BPLovingCellSC|GetDustColor c)))

;;@ MdMix
;; Apagada = lerp(original, SleepTint, SleepMix) x SleepDim; con luz L vuelve al original (L > 1 lo pasa: latido) y con la
;; carga se entibia hacia WarmCol (WarmMix x min(L, 1)). Conserva el alfa.
(fn MdMix (C L)
  (bind (r g b a) (Utilities|Struct|BreakLinearColor C))
  (bind lit (Math|Color|Lerp(LinearColor) (* (Math|Color|Lerp(LinearColor) C (G SleepTint) (G SleepMix)) (G SleepDim)) C L))
  (return (Math|Color|NewOpacity(LinearColor) (Math|Color|Lerp(LinearColor) lit (* (G WarmCol) (+ 0.4 (* 0.6 L))) (* (G WarmMix) (Math|Float|Min(Float) L 1.0))) a)))

;;@ MdSS
;; smoothstep(A, B, X).
(fn MdSS (A B X)
  (bind t (Math|Float|Clamp(Float) (/ (- X A) (select (== B A) 0.001 (- B A)))))
  (return (* (* t t) (- 3.0 (* 2.0 t)))))

;;@ MdWord
;; La palabra de la ultima amebita entregada: emerge junto a la ameba (WordOffset) con el barrido liquido en WordIn s, queda
;; WordHold s y se disuelve en WordOut s, mirando a los ojos.
(fn MdWord ()
  (bind w (G WordComp))
  (bind t (- (G Clock) (G WordAt)))
  (bind on (and (>= (G WordAt) 0.0) (< t (+ (G WordIn) (+ (G WordHold) (G WordOut))))))
  (Rendering|SetVisibility w on false)
  (if on
    (bind wl (+ (Transformation|GetActorLocation :self (G Main)) (G WordOffset)))
    (Transformation|SetWorldLocationAndRotation w wl (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator :Roll 90.0 :Pitch 0.0 :Yaw 90.0) (Math|Rotator|MakeRotfromX (- wl (G EyeL)))))
    (Rendering|Material|SetScalarParameterValueonMaterials w "Reveal" (Math|Float|Clamp(Float) (/ t (Math|Float|Max(Float) (G WordIn) 0.1))))
    (Rendering|Material|SetScalarParameterValueonMaterials w "Out" (Math|Float|Clamp(Float) (/ (- t (+ (G WordIn) (G WordHold))) (Math|Float|Max(Float) (G WordOut) 0.1))))
    (Rendering|Material|SetScalarParameterValueonMaterials w "LT" t)))

;;@ MdCam
;; El ojo real: la camara del jugador, si hay. (Va en su propia funcion: en el DSL una rama que termina en IsValid no vuelve
;; al flujo, y lo que sigue en la funcion que la llama no correria.)
(fn MdCam ()
  (bind cm (Game|GetPlayerCameraManager 0))
  (Utilities|IsValid cm
    (:"Is Valid"
      (S EyeL (Camera|GetCameraLocation cm))
      (S EyeF (Math|Vector|GetForwardVector (Camera|GetCameraRotation cm))))))

;;@ MdTravel
;; Prende o apaga el viaje del fluido (La corriente). Funcion aparte por lo mismo que MdCam.
(fn MdTravel (On)
  (Utilities|IsValid (G Fluid)
    (:"Is Valid"
      (Class|BPFluidMediumSC|SetTravel :self (G Fluid) :bTravel On))))

;;@ MdSound
(fn MdSound (Snd Vol Pitch)
  (Utilities|IsValid Snd
    (:"Is Valid"
      (Audio|PlaySound2D :Sound Snd :VolumeMultiplier Vol :PitchMultiplier Pitch))))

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
    (bind c (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
    (Transformation|SetMobility c "Movable")
    (Transformation|SetAbsolute c true true true)
    (Components|StaticMesh|SetStaticMesh c (G WordMesh))
    (Collision|SetCollisionEnabled c "NoCollision")
    (Rendering|SetCastShadow c false)
    (Rendering|SetTranslucentSortPriority c 110)
    (Transformation|SetWorldScale3D c (Math|Vector|MakeVector :X (* 4.0 (G CollScale)) :Y (G CollScale) :Z 1.0))
    (Rendering|SetVisibility c false false)
    (Rendering|Material|SetMaterial c 0 (AR WordMats w))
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
    (Transformation|SetWorldLocationAndRotation c wl (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator :Roll 90.0 :Pitch 0.0 :Yaw 90.0) (Math|Rotator|MakeRotfromX (- wl (G EyeL)))))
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
      (Transformation|SetWorldLocationAndRotation c p (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator :Roll 90.0 :Pitch 0.0 :Yaw 90.0) (Math|Rotator|MakeRotfromX (- p (G EyeL)))))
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

;;@ MdHands
;; Las manos de Inner Canvas (SKM_ICMano8, PolyOne "Free Pack - VR Hands", CC-BY 4.0: credito en el cartel) en vez de las de VR
;; Template: malla en los componentes HandRight/HandLeft del pawn, MI_Hand_SC (blanca translucida de la Obra) y escala 0,9. Copia
;; de BP_ICFlow_IC.FHands (2026-11-20, pedido de Beltran). El pawn de la Obra no se toca: se cambia en juego, al empezar la etapa.
(fn MdHands ()
  (Utilities|IsValid (Game|GetPlayerPawn 0)
    (:"Is Valid"
      (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandRight")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c "/Game/InnerCanvas/Hands/SKM_ICMano8_R.SKM_ICMano8_R")
          (Rendering|Material|SetMaterial _c 0 "/Game/SoulCharger/Core/Pawn/Materials/MI_Hand_SC.MI_Hand_SC")
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector 0.9 0.9 0.9)))
        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandLeft")
          (Components|SkeletalMesh|SetSkeletalMeshAsset _c "/Game/InnerCanvas/Hands/SKM_ICMano8_L.SKM_ICMano8_L")
          (Rendering|Material|SetMaterial _c 0 "/Game/SoulCharger/Core/Pawn/Materials/MI_Hand_SC.MI_Hand_SC")
          (Transformation|SetRelativeScale3D _c (Math|Vector|MakeVector 0.9 0.9 0.9)))))))
