(fn SAtBeginMech ()
  ;; StartDelay 0: AwPhase pasa a la fase 1 (entra el bordon). bAuto: bDebugNotes (el mundo toca notas solo).
  (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (Class|BPAttractWorldSC|SetStartDelay :self (Variables|Z-Estado|GetAW) :StartDelay 0.0)
      (if (Variables|0-Contrato|GetAutoSim)
        (Class|BPAttractWorldSC|SetDebugNotes :self (Variables|Z-Estado|GetAW) :bDebugNotes true)))))
