(fn SEnTick (Dt)
  ;; (B3, reemplaza el comun de b1) bInstrReady lo pone el gesto del usuario (o el tutorial), no el fin de la voz
  (Variables|Z-Estado|SetT (+ (Variables|Z-Estado|GetT) Dt))
  (Variables|Z-Estado|SetPT (+ (Variables|Z-Estado|GetPT) Dt))
  (CallFunction|SEnMech))
