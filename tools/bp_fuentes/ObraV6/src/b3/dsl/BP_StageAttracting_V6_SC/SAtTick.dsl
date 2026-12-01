;; (T24b, reemplaza el comun de b1) bInstrReady lo ponen las 3 notas (SAtMech), no el fin de la voz
(fn SAtTick (Dt)
  (Variables|Z-Estado|SetT (+ (Variables|Z-Estado|GetT) Dt))
  (Variables|Z-Estado|SetPT (+ (Variables|Z-Estado|GetPT) Dt))
  (CallFunction|SAtMech))
