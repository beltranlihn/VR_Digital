(fn V6SoulConst ()
  ;; SHARE: Soul.ToConst(V6LeadTP en su casa): llega volando a la constelacion (Const_AlmaLlega). firma real (T12): ToConst(Target).
  (bind _l (Actor|GetAllActorswithTag (Variables|A-Autor|GetLeadTag)))
  (if (> (Utilities|Array|Length _l) 0)
    (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|ToConst :self (Variables|Z-Estado|GetSoul) :Target (Utilities|Array|Get(acopy) _l 0))))))
