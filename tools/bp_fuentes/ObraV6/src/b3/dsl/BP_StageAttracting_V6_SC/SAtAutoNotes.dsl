(fn SAtAutoNotes ()
  (if (Variables|0-Contrato|GetAutoSim)
    (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (Class|BPAttractWorldSC|SetStartDelay :self (Variables|Z-Estado|GetAW) :StartDelay 0.0)
      (Variables|Z-Estado|SetWorldPlays true)
      (Class|BPAttractWorldSC|SetDebugNotes :self (Variables|Z-Estado|GetAW) :bDebugNotes true)))))
