(fn StageRequestEnd ()
  ;; el contrato: el pedido SIEMPRE termina en bStageDone
  (Variables|Z-Estado|SetStageDone true)
  (Development|PrintString "V6 STUB: request end" :bPrintToScreen false))
