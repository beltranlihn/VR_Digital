(fn V6SoulFreeCalc ()
  ;; bFree <- Soul.Mode == SoulFreeMode. Mode 7 = libre (tracker BP_SoulV6_SC: 0 oculto ... 7 libre ... 12 al pecho).
  (Variables|Z-Estado|SetFree false)
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Variables|Z-Estado|SetFree (== (Class|BPSoulV6SC|GetMode (Variables|Z-Estado|GetSoul)) (Variables|A-Autor|GetSoulFreeMode))))))
