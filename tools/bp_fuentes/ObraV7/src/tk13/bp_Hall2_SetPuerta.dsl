(fn SetPuerta (A)
  (Transformation|SetRelativeLocation :self (Variables|Default|GetPuerta) :NewLocation (Math|Vector|MakeVector (* (Math|Float|Clamp(Float) A 0.0 1.0) 370.0) 833.0 195.0)))
