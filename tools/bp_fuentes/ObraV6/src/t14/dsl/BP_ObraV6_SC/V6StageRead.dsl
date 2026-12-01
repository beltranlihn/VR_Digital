(fn V6StageRead ()
  ;; StageRead del plan: bReady <- bInstrReady del guion, bDone <- bStageDone del guion. Sin guion: los dos en true (nadie
  ;; queda trabado; V6StageCall ya avisa en el log).
  (if (Variables|B-Debug|GetUseStub)
    (CallFunction|V6StubRead)
    (else
      (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetK)
        (:0
          (CallFunction|V6Read0))
        (:1
          (CallFunction|V6Read1))
        (:2
          (CallFunction|V6Read2))
        (:3
          (CallFunction|V6Read3))
        (:4
          (CallFunction|V6Read4))))))
