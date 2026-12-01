(fn SHaGoHud ()
  ;; nace el HUD -> el alma vuela a su lugar en el HUD (Soul.GoHud). VERIFICAR la firma (T12).
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|GoHud (Variables|Z-Estado|GetSoul))
      (Development|PrintString "V6 StageHall: el alma va al HUD" :bPrintToScreen false))))
