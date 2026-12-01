;; El OutStep de IC: con K (1 -> 0 en OutT) se achican paleta y mando, y el trazo se des-dibuja.
(fn Demo7Out ()
  (bind s (Math|Float|Max(Float) (Variables|Default|GetK) 0.001))
  (CallFunction|StrokeOut :R s)
  (Utilities|IsValid (Variables|Default|GetPal)
    (:"Is Valid"
      (Transformation|SetActorRelativeScale3D (Variables|Default|GetPal) (Math|Vector|MakeVector (* (Variables|Default|GetPalScale) s) (* (Variables|Default|GetPalScale) s) (* (Variables|Default|GetPalScale) s)))
      (CallFunction|Demo7OutPed))))
