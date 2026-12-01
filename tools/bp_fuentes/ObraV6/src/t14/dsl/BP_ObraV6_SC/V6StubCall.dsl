(fn V6StubCall ()
  (Utilities|IsValid (Variables|Z-Estado|GetStub)
    (:"Is Valid"
      (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetVerb)
            (:0
              (Class|BPStageStubV6SC|StagePrepare :self (Variables|Z-Estado|GetStub) :bRight (Variables|Z-Estado|GetRight) :bAuto (Variables|B-Debug|GetAuto)))
            (:1
              (Class|BPStageStubV6SC|StageIntro (Variables|Z-Estado|GetStub)))
            (:2
              (Class|BPStageStubV6SC|StageBegin (Variables|Z-Estado|GetStub)))
            (:3
              (Class|BPStageStubV6SC|StageRequestEnd (Variables|Z-Estado|GetStub)))
            (:4
              (Class|BPStageStubV6SC|StageOutro (Variables|Z-Estado|GetStub)))))))
