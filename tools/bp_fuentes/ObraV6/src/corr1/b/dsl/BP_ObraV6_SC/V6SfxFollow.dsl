;; el sonido del cometa va con el alma mientras viaja; al llegar se funde en SfxCometOut s
(fn V6SfxFollow ()
  (Variables|Z-Estado|SetCometAge (+ (Variables|Z-Estado|GetCometAge) (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05)))
  (if (and (Variables|Z-Estado|GetSfxTrav) (or (not (Variables|Z-Estado|GetSfxArr)) (<= (Variables|Z-Estado|GetCometAge) (+ (Variables|A-Autor|GetSfxCometOut) 0.5))))
    (CallFunction|V6SfxCometAt)
    (CallFunction|V6AcVol :AC (Variables|Z-Estado|GetCometAC) :V (* (Variables|A-Autor|GetSfxCometVol) (select (Variables|Z-Estado|GetSfxArr) (- 1.0 (Math|Float|Clamp(Float) (/ (Variables|Z-Estado|GetCometAge) (Math|Float|Max(Float) (Variables|A-Autor|GetSfxCometOut) 0.1)))) 1.0)))))
