(fn StageBegin ()
  ;; practica: se va el panel y arranca la mecanica por su contrato
  (Variables|Z-Estado|SetPh 2)
  (Variables|Z-Estado|SetPT 0.0)
  (Variables|0-Contrato|SetInstrReady true)
  (CallFunction|SLoPanelDown)
  (CallFunction|SLoBeginMech)
  (Development|PrintString "V6 StageLoving: StageBegin" :bPrintToScreen false))
