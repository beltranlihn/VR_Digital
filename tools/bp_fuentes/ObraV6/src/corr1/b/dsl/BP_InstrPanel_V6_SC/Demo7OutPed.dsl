(fn Demo7OutPed ()
  (bind s (Math|Float|Max(Float) (Variables|Default|GetK) 0.001))
  (Utilities|IsValid (Variables|Default|GetPed)
    (:"Is Valid"
      (Transformation|SetActorScale3D (Variables|Default|GetPed) (Math|Vector|MakeVector (* (Variables|Default|GetPedScale) s) (* (Variables|Default|GetPedScale) s) (* (Variables|Default|GetPedScale) s))))))
