;; CORRECCIONES-1 #7 · BP_StageAttracting_V6_SC · fuente final (agente B). Spec §7 + decision 2026-11-21 (la de esta tanda manda
;; sobre el borrador corr1/attracting/attracting_coda.dsl):
;;   - la casa de los cometas pasa del hang al TP sc3_melody (frente al usuario, a la altura de los ojos) DESDE QUE EMPIEZA LA CODA;
;;   - el hang se va JUSTO DESPUES de que llegaron los cometas de la melodia (todas las notas guardadas sonaron una vez en la coda:
;;     EvLast >= reloj del mundo al empezar la coda) + Attr_HangSaleA; tope Attr_HangSaleTope s de coda;
;;   - la salida dura Attr_HangSeVa (1,5 s): la misma animacion de rieles de la V4 (AwCodaHang + AwDismantle) con su reloj comprimido;
;;     SFX_V6_HangLeave se funde a 0 en esos mismos 1,5 s (volumen por cuadro, sin FadeOut: gotchas 40/535/647);
;;   - la coda se acorta: con el hang oculto, V6_45 dicha y terminada, a Attr_CodaCola s el guion pone bStageDone (EndHold del
;;     mundo, 36 s, queda solo como respaldo).
;; Partitura (DA_Partitura_V6): Attr_HangSeVa 6 -> 1.5; filas nuevas Attr_HangSaleA 0.5, Attr_HangSaleTope 20, Attr_CodaCola 2.5.
;; Las tres nuevas se copian a C-Partitura en SAtLoadPC1 (al empezar la coda), con el valor de creacion en el CDO si falta el DA.
;; Cirugias (jobs/27b), las dos en SAtMech: CallFunction|SAtCoda -> CallFunction|SAtCodaC1 y CallFunction|SAtRise -> SAtRiseC1
;; (mismo pin Dt). BP_AttractWorld_SC y BP_Harp_SC NO se tocan.

;;@ SAtCodaC1
(fn SAtCodaC1 (Dt)
  (if (== (Class|BPAttractWorldSC|GetPhase (G AW)) 2)
    (S CodaT (+ (G CodaT) Dt))
    (if (not (G HomeOn))
      (CallFunction|SAtCodaStart))
    (if (and (not (G Said45)) (>= (G CodaT) (G AttrVoz45A)))
      (S Said45 true)
      (CallFunction|SAtSay :Clip (G Vo45)))
    (if (not (G MelodyIn))
      (CallFunction|SAtMelodyCheck))
    (if (and (not (G DisOn)) (or (and (G MelodyIn) (>= (G CodaT) (+ (G MelodyAt) (G AttrHangSaleA)))) (>= (G CodaT) (G AttrHangSaleTope))))
      (S DisOn true)
      (S DisT 0.0)
      (Class|BPAttractWorldSC|AwCodaHang (G AW))
      (CallFunction|SAtLeaveStart)
      (Development|PrintString "V6 StageAttracting: el hang se va (salida rapida por sus rieles)" :bPrintToScreen false))
    (if (G DisOn)
      (S DisT (+ (G DisT) Dt))
      (Class|BPAttractWorldSC|AwDismantle :self (G AW) :Tc (+ (G HangLeaveLead) (* (G DisT) (/ (G HangLeaveSpan) (Math|Float|Max(Float) (G AttrHangSeVa) 0.1)))))
      (CallFunction|SAtLeaveVol))
    (CallFunction|SAtHome)
    (CallFunction|SAtCodaEnd)))

;;@ SAtCodaStart
;; Una vez, el primer cuadro de la coda: el guion tickea despues del mundo y del hang (asi SAtHome escribe HangOff despues de
;; AwWellPush en el mismo cuadro); la casa del hang de este momento (antes de que el cuerpo se hunda); el reloj del mundo.
(fn SAtCodaStart ()
  (S HomeOn true)
  (S MelodyIn false)
  (S HangGone false)
  (CallFunction|SAtLoadPC1)
  (S Clock0 (Class|BPAttractWorldSC|GetClock (G AW)))
  (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (G AW))
  (Development|PrintString "V6 StageAttracting: coda - los cometas de la melodia vienen al frente (sc3_melody)" :bPrintToScreen false)
  (Utilities|IsValid (G Hang)
    (:"Is Valid"
      (S HomeFrom (- (- (Transformation|GetWorldLocation (Class|BPHarpSC|GetHangBody (G Hang))) (Class|BPAttractWorldSC|GetEyePos (G AW))) (Math|Vector|MakeVector 0.0 0.0 (Class|BPAttractWorldSC|GetHangDrop (G AW)))))
      (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (G Hang)))))

;;@ SAtLoadPC1
(fn SAtLoadPC1 ()
  (Utilities|IsValid (G Partitura)
    (:"Is Valid"
      (S AttrHangSaleA (Class|BPPartituraV6SC|GetAttrHangSaleA (G Partitura)))
      (S AttrHangSaleTope (Class|BPPartituraV6SC|GetAttrHangSaleTope (G Partitura)))
      (S AttrCodaCola (Class|BPPartituraV6SC|GetAttrCodaCola (G Partitura))))))

;;@ SAtMelodyCheck
;; La melodia llego cuando cada nota guardada sono al menos una vez en la coda (AwHit escribe EvLast con el reloj del mundo, y
;; cada eco trae su cometa de vuelta RailBack s antes: cuando la ultima nota suena, su cometa ya llego). Sin notas: enseguida.
(fn SAtMelodyCheck ()
  (bind n (Class|BPAttractWorldSC|GetEvCount (G AW)))
  (bind ev (Class|BPAttractWorldSC|GetEvLast (G AW)))
  (S MelHits 0)
  (for e (range n)
    (if (>= (Utilities|Array|Get(acopy) ev e) (G Clock0))
      (S MelHits (+ (G MelHits) 1))))
  (if (>= (G MelHits) n)
    (S MelodyIn true)
    (S MelodyAt (G CodaT))
    (Development|PrintString (Utilities|String|Append "V6 StageAttracting: llego la melodia (notas: " (Utilities|String|Append (Utilities|String|ToString(Integer) n) ")")) :bPrintToScreen false)))

;;@ SAtHome
;; La casa de los cometas (parametro "HangOff" del polvo, relativo a EyePos; AwWellPush la escribe cada cuadro desde el cuerpo del
;; hang) pasa en HomeBlend s de HomeFrom al TargetPoint sc3_melody. Sin el TP no hace nada (los cometas siguen yendo al hang).
(fn SAtHome ()
  (bind tps (Actor|GetAllActorswithTag "sc3_melody"))
  (bind k0 (Math|Float|Clamp(Float) (/ (G CodaT) (Math|Float|Max(Float) (G HomeBlend) 0.1)) 0.0 1.0))
  (bind k (* (* k0 k0) (- 3.0 (* 2.0 k0))))
  (if (> (Utilities|Array|Length tps) 0)
    (CallFunction|SAtHomeTo :To (- (Transformation|GetActorLocation (Utilities|Array|Get(acopy) tps 0)) (Class|BPAttractWorldSC|GetEyePos (G AW))) :K k)))

;;@ SAtHomeTo
(fn SAtHomeTo (To K)
  (bind ho (Math|Vector|Lerp(Vector) (G HomeFrom) To K))
  (for comp (Class|BPAttractWorldSC|GetAirComps (G AW))
    (Rendering|Material|SetColorParameterValueonMaterials comp "HangOff" (Math|Color|MakeColor (.x ho) (.y ho) (.z ho) 0.0))))

;;@ SAtLeaveStart
;; SFX_V6_HangLeave (5 s) suena al empezar la salida; SAtLeaveVol lo baja a 0 en Attr_HangSeVa s: no alarga la salida.
(fn SAtLeaveStart ()
  (S LeaveAC (Audio|SpawnSound2D :Sound (G SfxHangLeave) :VolumeMultiplier (G SfxVol) :PitchMultiplier 1.0 :bAutoDestroy true)))

;;@ SAtLeaveVol
(fn SAtLeaveVol ()
  (bind v (* (G SfxVol) (Math|Float|Clamp(Float) (- 1.0 (/ (G DisT) (Math|Float|Max(Float) (G AttrHangSeVa) 0.1))))))
  (Utilities|IsValid (G LeaveAC)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (G LeaveAC) :VolumeMultiplier v))))

;;@ SAtCodaEnd
;; El hang ya se oculto (Attr_HangSeVa de salida) -> marca; con V6_45 dicha y terminada, a Attr_CodaCola s: bStageDone (una vez).
(fn SAtCodaEnd ()
  (if (and (G DisOn) (and (not (G HangGone)) (>= (G DisT) (G AttrHangSeVa))))
    (S HangGone true)
    (S HangGoneAt (G CodaT))
    (Development|PrintString "V6 StageAttracting: hang oculto" :bPrintToScreen false))
  (if (and (G HangGone) (and (not (G StageDone)) (and (G Said45) (and (>= (G T) (G VoEndT)) (>= (G CodaT) (+ (G HangGoneAt) (G AttrCodaCola)))))))
    (S StageDone true)
    (Development|PrintString "V6 StageAttracting: coda corta: fin de la etapa" :bPrintToScreen false)))

;;@ SAtRiseC1
;; = SAtRise + SFX_V6_HangRise una vez, al empezar a subir (2,5 s; Attr_HangSube 2,4).
(fn SAtRiseC1 (Dt)
  (if (and (G Rising) (not (G RiseSnd)))
    (S RiseSnd true)
    (Audio|PlaySound2D :Sound (G SfxHangRise) :VolumeMultiplier (G SfxVol)))
  (CallFunction|SAtRise :Dt Dt))
