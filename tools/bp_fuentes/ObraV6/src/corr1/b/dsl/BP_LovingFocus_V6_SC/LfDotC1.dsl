;; Decision 2026-11-21: el punto guia queda FIJO en el mundo, cerca de la ameba central (nada pegado a la cabeza salvo el HUD).
;; Se fija una vez, cuando empieza la etapa (bBegun): sobre la linea ojos -> ameba, DotNear cm delante del centro de la ameba
;; (hacia el usuario). Mirarlo es mirar la ameba. Aparece y se desvanece igual que LfDot (Focus 0,5 -> 0).
(fn LfDotC1 ()
  (bind c (Variables|C-Mundo|GetMain))
  (Utilities|IsValid c
    (:"Is Valid"
      (if (and (not (Variables|Z-Foco|GetDotSet)) (Variables|Z-Foco|GetBegun))
        (Variables|Z-Foco|SetDotSet true)
        (Variables|Z-Foco|SetDotFix (+ (Transformation|GetActorLocation c) (* (Math|Vector|Normalize (- (Variables|Z-Estado|GetEyeL) (Transformation|GetActorLocation c))) (Variables|F-Foco|GetDotNear)))))
      (CallFunction|LfDotC1Show))))
