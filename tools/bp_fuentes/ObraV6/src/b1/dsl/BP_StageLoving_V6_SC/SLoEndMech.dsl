(fn SLoEndMech ()
  ;; el pedido de cierre: fase 1 -> StageTime = PhaseT (pasa a su cierre, EndHold, bStageDone); fase 0 -> arranca y cierra ya
  (Utilities|IsValid (Variables|Z-Estado|GetMD)
    (:"Is Valid"
      (if (== (Class|BPMindDirectorSC|GetPhase (Variables|Z-Estado|GetMD)) 1)
        (Class|BPMindDirectorSC|SetStageTime :self (Variables|Z-Estado|GetMD) :StageTime (Class|BPMindDirectorSC|GetPhaseT (Variables|Z-Estado|GetMD)))
        (elif (== (Class|BPMindDirectorSC|GetPhase (Variables|Z-Estado|GetMD)) 0)
          (Class|BPMindDirectorSC|SetStartDelay :self (Variables|Z-Estado|GetMD) :StartDelay (Class|BPMindDirectorSC|GetClock (Variables|Z-Estado|GetMD)))
          (Class|BPMindDirectorSC|SetStageTime :self (Variables|Z-Estado|GetMD) :StageTime 0.0))))))
