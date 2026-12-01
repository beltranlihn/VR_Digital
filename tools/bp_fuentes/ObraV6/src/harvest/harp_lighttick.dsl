(fn LightTick (DT)
  (CallFunction|LightEnsure)
  (for _index (range (Utilities|Array|Length (Variables|Z-Estado|GetStrings)))
    (CallFunction|LightOne _index (/ DT (Math|Float|Max(Float) (Variables|2-Luz|GetLightDecay) 0.05)))))
