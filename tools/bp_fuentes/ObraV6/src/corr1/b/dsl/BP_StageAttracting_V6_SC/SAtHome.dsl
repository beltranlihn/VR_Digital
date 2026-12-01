;; La casa de los cometas (parametro "HangOff" del polvo, relativo a EyePos; AwWellPush la escribe cada cuadro desde el cuerpo del
;; hang) pasa en HomeBlend s de HomeFrom al TargetPoint sc3_melody. Sin el TP no hace nada (los cometas siguen yendo al hang).
(fn SAtHome ()
  (bind tps (Actor|GetAllActorswithTag "sc3_melody"))
  (bind k0 (Math|Float|Clamp(Float) (/ (Variables|Z-Estado|GetCodaT) (Math|Float|Max(Float) (Variables|A-Autor|GetHomeBlend) 0.1)) 0.0 1.0))
  (bind k (* (* k0 k0) (- 3.0 (* 2.0 k0))))
  (if (> (Utilities|Array|Length tps) 0)
    (CallFunction|SAtHomeTo :To (- (Transformation|GetActorLocation (Utilities|Array|Get(acopy) tps 0)) (Class|BPAttractWorldSC|GetEyePos (Variables|Z-Estado|GetAW))) :K k)))
