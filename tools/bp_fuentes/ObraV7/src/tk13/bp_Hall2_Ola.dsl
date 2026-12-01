(fn Ola (T0)
  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetLineasLuz) (select (== (Variables|Hall2|GetOlaN) 0) "T0a" "T0b") (+ (Utilities|Time|GetGameTimeinSeconds) T0))
  (Variables|Hall2|SetOlaN (+ (Variables|Hall2|GetOlaN) 1)))
