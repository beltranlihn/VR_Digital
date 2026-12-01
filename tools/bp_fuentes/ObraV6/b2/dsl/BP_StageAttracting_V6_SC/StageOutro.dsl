(fn StageOutro ()
  ;; (B2) primero los resultados (Res*, con la mecanica todavia viva); despues las herramientas dejan las manos
  (Variables|Z-Estado|SetPh 5)
  (CallFunction|SAtRes)
  (CallFunction|SAtOutroMech)
  (CallFunction|SAtHandsBack)
  (Development|PrintString "V6 StageAttracting: StageOutro" :bPrintToScreen false))
