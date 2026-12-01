(fn StageOutro ()
  ;; (B2) primero los resultados (Res*, con la mecanica todavia viva); despues las herramientas dejan las manos
  (Variables|Z-Estado|SetPh 5)
  (CallFunction|SEnRes)
  (CallFunction|SEnOutroMech)
  (CallFunction|SEnHandsBack)
  (Development|PrintString "V6 StageEntering: StageOutro" :bPrintToScreen false))
