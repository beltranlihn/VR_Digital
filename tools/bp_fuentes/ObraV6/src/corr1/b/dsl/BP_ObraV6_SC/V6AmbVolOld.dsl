(fn V6AmbVolOld ()
  (bind v (* (Variables|Z-Estado|GetAmbOldVol) (- 1.0 (Math|Float|Clamp(Float) (/ (Variables|Z-Estado|GetAmbOldAge) (Math|Float|Max(Float) (Variables|A-Autor|GetAmbFadeOut) 0.1))))))
  (if (<= (Variables|Z-Estado|GetAmbOldAge) (+ (Variables|A-Autor|GetAmbFadeOut) 0.5))
    (CallFunction|V6AcVol :AC (Variables|Z-Estado|GetAmbOld) :V v)))
