(fn LfDotC1Show ()
  (bind k (Math|Float|Clamp(Float) (- 1.0 (* 2.0 (Variables|Z-Foco|GetFocus)))))
  (Utilities|IsValid (Variables|Z-Foco|GetDotComp)
    (:"Is Valid"
      (Transformation|SetWorldLocation (Variables|Z-Foco|GetDotComp) (Variables|Z-Foco|GetDotFix))
      (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Z-Foco|GetDotComp) "Fade" k)
      (Rendering|SetVisibility (Variables|Z-Foco|GetDotComp) (and (and (Variables|Z-Foco|GetDotSet) (and (Variables|Z-Foco|GetBegun) (== (Variables|Z-Estado|GetPhase) 1))) (> k 0.01)) false))))
