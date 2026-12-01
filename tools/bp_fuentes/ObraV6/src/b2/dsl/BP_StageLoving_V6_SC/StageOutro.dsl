(fn StageOutro ()
  ;; (B2) primero los resultados (Res*, con la mecanica todavia viva); despues las herramientas dejan las manos
  (Variables|Z-Estado|SetPh 5)
  (CallFunction|SLoRes)
  (CallFunction|SLoOutroMech)
  (CallFunction|SLoHandsBack)
  (Development|PrintString "V6 StageLoving: StageOutro" :bPrintToScreen false))
