(fn StubTick (Dt)
  ;; espera StubWait (3 s) en las instrucciones y otros StubWait en la practica
  (Variables|Z-Estado|SetClock (+ (Variables|Z-Estado|GetClock) Dt))
  (if (and (== (Variables|Z-Estado|GetStep) 1) (>= (Variables|Z-Estado|GetClock) (Variables|A-Autor|GetStubWait)))
    (Variables|Z-Estado|SetInstrReady true))
  (if (and (== (Variables|Z-Estado|GetStep) 2) (and (>= (Variables|Z-Estado|GetClock) (Variables|A-Autor|GetStubWait)) (not (Variables|Z-Estado|GetStageDone))))
    (Variables|Z-Estado|SetStageDone true)
    (Development|PrintString "V6 STUB: stage done" :bPrintToScreen false)))
