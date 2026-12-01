;; (FOCO) sin foco aparece un punto tenue donde apunta la cabeza (DotDist al frente); se desvanece al volver (Focus 0,5 -> 0).
;; El hilo hacia la ameba (GUION §7.1) queda pendiente.
(fn LfDot ()
  (Utilities|IsValid (Variables|Z-Foco|GetDotComp)
    (:"Is Valid"
      (bind k (Math|Float|Clamp(Float) (- 1.0 (* 2.0 (Variables|Z-Foco|GetFocus)))))
      (Transformation|SetWorldLocation (Variables|Z-Foco|GetDotComp) (+ (Variables|Z-Estado|GetEyeL) (* (Variables|Z-Estado|GetEyeF) (Variables|F-Foco|GetDotDist))))
      (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Z-Foco|GetDotComp) "Fade" k)
      (Rendering|SetVisibility (Variables|Z-Foco|GetDotComp) (and (and (Variables|Z-Foco|GetBegun) (== (Variables|Z-Estado|GetPhase) 1)) (> k 0.01)) false))))
