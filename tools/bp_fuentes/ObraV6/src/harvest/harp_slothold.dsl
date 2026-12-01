(fn SlotHold (K I Down)
  (bind _holdglow (Variables|2-Luz|GetHoldGlow))
  (bind _energy (Variables|Z-Estado|GetEnergy))
  (bind _output (Utilities|Array|Get(acopy) _energy I))
  (bind _returnvalue (Math|Float|Max(Float) _output _holdglow))
  (if Down
    (Rendering|Material|SetScalarParameterValueOnMaterials (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetStrings) I) "Energy" _returnvalue)
    (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetEnergy) I _returnvalue)
    (else
      (CallFunction|SlotFree K I))))
