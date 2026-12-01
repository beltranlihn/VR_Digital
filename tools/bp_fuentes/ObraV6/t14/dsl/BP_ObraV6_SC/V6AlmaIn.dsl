(fn V6AlmaIn ()
  ;; bienvenida: Alma aparece al centro (sc<K>_alma_in)
  (CallFunction|V6AlmaPlace :Src (Utilities|Array|Get(acopy) (Variables|A-Autor|GetTpIn) (Variables|Z-Estado|GetK)) :Dst (Variables|A-Autor|GetAlmaTagA))
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (Class|BPAlmaSC|AppearAt (Variables|Z-Estado|GetAlma) :PointTag (Variables|A-Autor|GetAlmaTagA))
      (Development|PrintString "V6: Alma entra (bienvenida)" :bPrintToScreen false))))
