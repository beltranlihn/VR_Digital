;; (T23b, reemplaza el comun de b1) sin el "bInstrReady al terminar la voz": en Loving lo pone SLoTut
(fn SLoTick (Dt)
  (Variables|Z-Estado|SetT (+ (Variables|Z-Estado|GetT) Dt))
  (Variables|Z-Estado|SetPT (+ (Variables|Z-Estado|GetPT) Dt))
  (CallFunction|SLoMech))
