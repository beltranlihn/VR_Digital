;; Una vez, el primer cuadro de la coda: el guion tickea despues del mundo y del hang (asi SAtHome escribe HangOff despues de
;; AwWellPush en el mismo cuadro); la casa del hang de este momento (antes de que el cuerpo se hunda); el reloj del mundo.
(fn SAtCodaStart ()
  (Variables|Z-Estado|SetHomeOn true)
  (Variables|Z-Estado|SetMelodyIn false)
  (Variables|Z-Estado|SetHangGone false)
  (CallFunction|SAtLoadPC1)
  (Variables|Z-Estado|SetClock0 (Class|BPAttractWorldSC|GetClock (Variables|Z-Estado|GetAW)))
  (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (Variables|Z-Estado|GetAW))
  (Development|PrintString "V6 StageAttracting: coda - los cometas de la melodia vienen al frente (sc3_melody)" :bPrintToScreen false)
  (Utilities|IsValid (Variables|Z-Estado|GetHang)
    (:"Is Valid"
      (Variables|Z-Estado|SetHomeFrom (- (- (Transformation|GetWorldLocation (Class|BPHarpSC|GetHangBody (Variables|Z-Estado|GetHang))) (Class|BPAttractWorldSC|GetEyePos (Variables|Z-Estado|GetAW))) (Math|Vector|MakeVector 0.0 0.0 (Class|BPAttractWorldSC|GetHangDrop (Variables|Z-Estado|GetAW)))))
      (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (Variables|Z-Estado|GetHang)))))
