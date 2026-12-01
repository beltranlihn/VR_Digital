(fn V6Charge ()
  ;; Soul.Charge(K, sc<K>_charge, StageColor[K]). firma real (T12): Charge(Stage, Target, Color). Sin alma: la fase 8 espera los tiempos de la Partitura (V6SoulBusyCalc).
  (bind _tps (Actor|GetAllActorsWithTag (Utilities|Array|Get(acopy) (Variables|A-Autor|GetTpCharge) (Variables|Z-Estado|GetK))))
  (if (> (Utilities|Array|Length _tps) 0)
    (Variables|Z-Estado|SetChargeTP (Utilities|Array|Get(acopy) _tps 0)))
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|Charge :self (Variables|Z-Estado|GetSoul) :Stage (Variables|Z-Estado|GetK) :Target (Variables|Z-Estado|GetChargeTP) :Color (Utilities|Array|Get(acopy) (Variables|A-Autor|GetStageColor) (Variables|Z-Estado|GetK)))
      (Development|PrintString (Utilities|String|Append "V6: carga de la etapa " (Utilities|String|ToString(Integer) (Variables|Z-Estado|GetK))) :bPrintToScreen false))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - sin BP_SoulV6_SC: la carga se simula con los tiempos de la Partitura" :bPrintToScreen false))))
