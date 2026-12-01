(fn StageOutro ()
  ;; (B2) primero los resultados (Res*, con la mecanica todavia viva); despues las herramientas dejan las manos
  (Variables|Z-Estado|SetPh 5)
  (CallFunction|SHaRes)
  (CallFunction|SHaOutroMech)
  (CallFunction|SHaHandsBack)
  (Development|PrintString "V6 StageHall: StageOutro" :bPrintToScreen false))
