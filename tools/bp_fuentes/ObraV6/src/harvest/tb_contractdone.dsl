(fn ContractDone ()
  (bind _tbtool (Variables|Default|GetTBTool))
  (Utilities|IsValid _tbtool
    (:"Is Valid"
      (|SetbStageDone (or (|GetbStageDone) (and (|GetbSystemDone) (== (Class|BPCTBToolNC|GetSketchPhase _tbtool) 0)))))))
