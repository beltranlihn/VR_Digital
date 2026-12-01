(fn V6SoulFollow ()
  ;; Soul.Follow(V6LeadTP): frenada fisica detras de lo que el Hall lleva delante. firma real (T12): Follow(Target).
  (bind _l (Actor|GetAllActorswithTag (Variables|A-Autor|GetLeadTag)))
  (if (> (Utilities|Array|Length _l) 0)
    (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|Follow :self (Variables|Z-Estado|GetSoul) :Target (Utilities|Array|Get(acopy) _l 0))))))
