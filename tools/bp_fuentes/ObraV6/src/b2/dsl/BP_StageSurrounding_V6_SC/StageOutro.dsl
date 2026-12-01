(fn StageOutro ()
  ;; (B2) primero los resultados (Res*, con la mecanica todavia viva); despues las herramientas dejan las manos
  (Variables|Z-Estado|SetPh 5)
  (CallFunction|SSuRes)
  (CallFunction|SSuOutroMech)
  (CallFunction|SSuHandsBack)
  (Development|PrintString "V6 StageSurrounding: StageOutro" :bPrintToScreen false))
