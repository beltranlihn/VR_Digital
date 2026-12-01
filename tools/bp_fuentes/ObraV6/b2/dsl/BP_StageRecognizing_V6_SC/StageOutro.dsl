(fn StageOutro ()
  ;; (B2) primero los resultados (Res*, con la mecanica todavia viva); despues las herramientas dejan las manos
  (Variables|Z-Estado|SetPh 5)
  (CallFunction|SReRes)
  (CallFunction|SReOutroMech)
  (CallFunction|SReHandsBack)
  (Development|PrintString "V6 StageRecognizing: StageOutro" :bPrintToScreen false))
