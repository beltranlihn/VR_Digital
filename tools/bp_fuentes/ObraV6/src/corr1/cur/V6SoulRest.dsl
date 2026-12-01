(fn V6SoulRest ()
  (bind _outactors (Actor|GetAllActorsWithTag (Variables|A-Autor|GetSoulRestTag)))
  (if (> (Utilities|Array|Length _outactors) 0)
    (Utilities|IsValid (Variables|Z-Estado|GetSoul)
      (:"Is Valid"
        (Class|BPSoulV6SC|RestAt (Variables|Z-Estado|GetSoul) (Utilities|Array|Get(acopy) _outactors))))))
