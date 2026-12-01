(fn V6FinalCharge ()
  ;; stub de T26: Soul.FinalCharge(sc4_charge). VERIFICAR la firma (plan §1.5: FinalCharge(TP)).
  (bind _tps (Actor|GetAllActorsWithTag (Utilities|Array|Get(acopy) (Variables|A-Autor|GetTpCharge) 4)))
  (if (> (Utilities|Array|Length _tps) 0)
    (Variables|Z-Estado|SetChargeTP (Utilities|Array|Get(acopy) _tps 0)))
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|FinalCharge :self (Variables|Z-Estado|GetSoul) :Target (Variables|Z-Estado|GetChargeTP)))))
