(fn V6AlmaExit ()
  ;; KEEP: Alma va a la puerta (TP hall_alma_exit de V6_Hall) y la seguimos
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (Class|BPAlmaSC|MoveTo (Variables|Z-Estado|GetAlma) :PointTag (Variables|A-Autor|GetAlmaExitTag)))))
