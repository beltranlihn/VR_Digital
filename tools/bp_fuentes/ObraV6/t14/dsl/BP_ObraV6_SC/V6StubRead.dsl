(fn V6StubRead ()
  (Utilities|IsValid (Variables|Z-Estado|GetStub)
    (:"Is Valid"
      (Variables|Z-Estado|SetReady (Class|BPStageStubV6SC|GetInstrReady (Variables|Z-Estado|GetStub)))
      (Variables|Z-Estado|SetDone (Class|BPStageStubV6SC|GetStageDone (Variables|Z-Estado|GetStub))))
    (:"Is Not Valid"
      (Variables|Z-Estado|SetReady true)
      (Variables|Z-Estado|SetDone true))))
