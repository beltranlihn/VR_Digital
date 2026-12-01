(fn V6AlmaBack ()
  ;; cierre: Alma reaparece al costado (aparece, no viaja: estaba disuelta)
  (CallFunction|V6AlmaPlace :Src (Utilities|Array|Get(acopy) (Variables|A-Autor|GetTpSide) (Variables|Z-Estado|GetK)) :Dst (Variables|A-Autor|GetAlmaTagB))
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (Class|BPAlmaSC|AppearAt (Variables|Z-Estado|GetAlma) :PointTag (Variables|A-Autor|GetAlmaTagB))
      (Development|PrintString "V6: Alma vuelve (cierre)" :bPrintToScreen false))))
