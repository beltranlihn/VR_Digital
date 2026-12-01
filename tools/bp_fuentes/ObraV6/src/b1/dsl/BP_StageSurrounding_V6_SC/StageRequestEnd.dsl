(fn StageRequestEnd ()
  ;; le pide a la mecanica que cierre por su camino (siempre termina en bStageDone: lo garantiza cada mecanica; el director
  ;; ademas tiene el tope Corte_Espera)
  (if (< (Variables|Z-Estado|GetPh) 3)
    (Variables|Z-Estado|SetPh 3))
  (CallFunction|SSuEndMech)
  (Development|PrintString "V6 StageSurrounding: StageRequestEnd" :bPrintToScreen false))
