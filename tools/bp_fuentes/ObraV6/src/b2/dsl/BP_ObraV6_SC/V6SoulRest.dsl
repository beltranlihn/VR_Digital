(fn V6SoulRest ()
  ;; Soul.RestAt(V6SoulRestTP): se posa a la izquierda del panel y respira. firma real (T12): RestAt(Target).
  (bind _tps (Actor|GetAllActorswithTag (Variables|A-Autor|GetSoulRestTag)))
  (if (> (Utilities|Array|Length _tps) 0)
    (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|RestAt :self (Variables|Z-Estado|GetSoul) :Target (Utilities|Array|Get(acopy) _tps 0))))))
