(fn V6AmbVolCur ()
  (bind v (* (Variables|Z-Estado|GetAmbCurVol) (Math|Float|Clamp(Float) (/ (Variables|Z-Estado|GetAmbAge) (Math|Float|Max(Float) (Variables|A-Autor|GetAmbFadeIn) 0.1)) 0.001 1.0)))
  (if (Variables|Z-Estado|GetAmbCurOn)
    (CallFunction|V6AcVol :AC (Variables|Z-Estado|GetAmbCur) :V v)))
