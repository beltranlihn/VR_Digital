;; = SAtRise + SFX_V6_HangRise una vez, al empezar a subir (2,5 s; Attr_HangSube 2,4).
(fn SAtRiseC1 (Dt)
  (if (and (Variables|Z-Estado|GetRising) (not (Variables|Z-Estado|GetRiseSnd)))
    (Variables|Z-Estado|SetRiseSnd true)
    (Audio|PlaySound2D :Sound (Variables|A-Autor|GetSfxHangRise) :VolumeMultiplier (Variables|A-Autor|GetSfxVol)))
  (CallFunction|SAtRise :Dt Dt))
