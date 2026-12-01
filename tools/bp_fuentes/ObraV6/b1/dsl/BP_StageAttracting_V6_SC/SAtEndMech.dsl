(fn SAtEndMech ()
  ;; el pedido: fase 1 -> StageTime = PhaseT (entra la coda de EndHold 36 s <= Corte_Espera 45); fase 0 -> arranca y cierra ya
  (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (if (== (Class|BPAttractWorldSC|GetPhase (Variables|Z-Estado|GetAW)) 1)
        (Class|BPAttractWorldSC|SetStageTime :self (Variables|Z-Estado|GetAW) :StageTime (Class|BPAttractWorldSC|GetPhaseT (Variables|Z-Estado|GetAW)))
        (elif (== (Class|BPAttractWorldSC|GetPhase (Variables|Z-Estado|GetAW)) 0)
          (Class|BPAttractWorldSC|SetStartDelay :self (Variables|Z-Estado|GetAW) :StartDelay 0.0)
          (Class|BPAttractWorldSC|SetStageTime :self (Variables|Z-Estado|GetAW) :StageTime 0.0))))))
