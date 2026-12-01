(fn V6AlmaAside ()
  ;; instrucciones: Alma se corre al costado (sc<K>_alma_side), viajando
  (CallFunction|V6AlmaPlace :Src (Utilities|Array|Get(acopy) (Variables|A-Autor|GetTpSide) (Variables|Z-Estado|GetK)) :Dst (Variables|A-Autor|GetAlmaTagB))
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (Class|BPAlmaSC|MoveTo (Variables|Z-Estado|GetAlma) :PointTag (Variables|A-Autor|GetAlmaTagB)))))
