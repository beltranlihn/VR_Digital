;; (FOCO) Focus 0-1 = mirar la ameba Y estar quieto (Calm). Sube a FocusRise, baja FocusFallMul veces mas rapido (GUION §7.1:
;; sube en 0,7 s, cae cuatro veces mas rapido). bAutoFocus (bAuto del guion): foco intermitente AutoOn de cada AutoCycle s.
;; Contadores para el guion: FocusHighT (seguidos sobre FocusHi), FocusLowT (seguidos bajo FocusLo), FocusGainN, FocusLostN,
;; y para los resultados FocusSec (en foco) / FocusTotal (de practica). Al recuperar el foco: FocusOnSound.
(fn LfFocus (Dt)
  (bind raw (select (Variables|F-Foco|GetAutoFocus) (select (< (Math|Float|Fraction (/ (Variables|Z-Estado|GetClock) (Math|Float|Max(Float) (Variables|F-Foco|GetAutoCycle) 1.0))) (Variables|F-Foco|GetAutoOn)) 1.0 0.0) (select (Variables|Z-Foco|GetLooking) (Variables|Z-Estado|GetCalm) 0.0)))
  (Variables|Z-Foco|SetFocus (Math|Interpolation|FInterpTo :Current (Variables|Z-Foco|GetFocus) :Target raw :DeltaTime Dt :InterpSpeed (select (< raw (Variables|Z-Foco|GetFocus)) (* (Variables|F-Foco|GetFocusRise) (Variables|F-Foco|GetFocusFallMul)) (Variables|F-Foco|GetFocusRise))))
  (Variables|Z-Foco|SetFocusHighT (select (>= (Variables|Z-Foco|GetFocus) (Variables|F-Foco|GetFocusHi)) (+ (Variables|Z-Foco|GetFocusHighT) Dt) 0.0))
  (Variables|Z-Foco|SetFocusLowT (select (< (Variables|Z-Foco|GetFocus) (Variables|F-Foco|GetFocusLo)) (+ (Variables|Z-Foco|GetFocusLowT) Dt) 0.0))
  (if (and (>= (Variables|Z-Foco|GetFocus) (Variables|F-Foco|GetFocusHi)) (< (Variables|Z-Foco|GetFocusP) (Variables|F-Foco|GetFocusHi)))
    (Variables|Z-Foco|SetFocusGainN (+ (Variables|Z-Foco|GetFocusGainN) 1))
    (if (Variables|Z-Foco|GetBegun)
      (CallFunction|LfPlay :Snd (Variables|F-Foco|GetFocusOnSound) :Vol (Variables|9-Sonido|GetSfxVol) :Pitch (Math|Float|Max(Float) 1.0 0.0))))
  (if (and (< (Variables|Z-Foco|GetFocus) (Variables|F-Foco|GetFocusLo)) (>= (Variables|Z-Foco|GetFocusP) (Variables|F-Foco|GetFocusLo)))
    (Variables|Z-Foco|SetFocusLostN (+ (Variables|Z-Foco|GetFocusLostN) 1)))
  (if (and (Variables|Z-Foco|GetBegun) (== (Variables|Z-Estado|GetPhase) 1))
    (Variables|Z-Foco|SetFocusTotal (+ (Variables|Z-Foco|GetFocusTotal) Dt))
    (if (>= (Variables|Z-Foco|GetFocus) 0.5)
      (Variables|Z-Foco|SetFocusSec (+ (Variables|Z-Foco|GetFocusSec) Dt))))
  (Variables|Z-Foco|SetFocusP (Variables|Z-Foco|GetFocus)))
