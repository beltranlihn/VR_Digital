;; La palabra de la ultima amebita entregada: emerge junto a la ameba (WordOffset) con el barrido liquido en WordIn s, queda
;; WordHold s y se disuelve en WordOut s, mirando a los ojos.
(fn LfWord ()
  (bind w (Variables|Z-Estado|GetWordComp))
  (bind t (- (Variables|Z-Estado|GetClock) (Variables|Z-Estado|GetWordAt)))
  (bind on (and (>= (Variables|Z-Estado|GetWordAt) 0.0) (< t (+ (Variables|A-Palabras|GetWordIn) (+ (Variables|A-Palabras|GetWordHold) (Variables|A-Palabras|GetWordOut))))))
  (Rendering|SetVisibility w on false)
  (if on
    (bind wl (+ (Transformation|GetActorLocation :self (Variables|C-Mundo|GetMain)) (Variables|A-Palabras|GetWordOffset)))
    (Transformation|SetWorldLocationAndRotation w wl (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator :Roll 90.0 :Pitch 0.0 :Yaw 90.0) (Math|Rotator|MakeRotfromX (- wl (Variables|Z-Estado|GetEyeL)))))
    (Rendering|Material|SetScalarParameterValueonMaterials w "Reveal" (Math|Float|Clamp(Float) (/ t (Math|Float|Max(Float) (Variables|A-Palabras|GetWordIn) 0.1))))
    (Rendering|Material|SetScalarParameterValueonMaterials w "Out" (Math|Float|Clamp(Float) (/ (- t (+ (Variables|A-Palabras|GetWordIn) (Variables|A-Palabras|GetWordHold))) (Math|Float|Max(Float) (Variables|A-Palabras|GetWordOut) 0.1))))
    (Rendering|Material|SetScalarParameterValueonMaterials w "LT" t)))
