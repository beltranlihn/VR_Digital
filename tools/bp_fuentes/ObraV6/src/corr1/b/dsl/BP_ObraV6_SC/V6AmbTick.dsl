;; = AmbTick de la Obra: los volumenes de las dos camas y el bucle (crossfade consigo misma AmbFadeOut s antes de que el clip
;; termine). Reloj REAL (el audio no se acelera con Speed).
(fn V6AmbTick ()
  (bind d (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05))
  (Variables|Z-Estado|SetAmbAge (+ (Variables|Z-Estado|GetAmbAge) d))
  (Variables|Z-Estado|SetAmbOldAge (+ (Variables|Z-Estado|GetAmbOldAge) d))
  (CallFunction|V6AmbVolCur)
  (CallFunction|V6AmbVolOld)
  (if (and (Variables|Z-Estado|GetAmbCurOn) (and (>= (Variables|Z-Estado|GetAmbNow) 1) (and (> (Variables|Z-Estado|GetAmbLen) (+ (Variables|A-Autor|GetAmbFadeOut) 2.0)) (>= (Variables|Z-Estado|GetAmbAge) (- (Variables|Z-Estado|GetAmbLen) (Variables|A-Autor|GetAmbFadeOut))))))
    (Development|PrintString "V6: ambiente en bucle (crossfade consigo mismo)" :bPrintToScreen false)
    (CallFunction|V6AmbTo :K (Variables|Z-Estado|GetAmbNow))))
