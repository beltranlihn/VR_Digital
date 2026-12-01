(fn InkSave ()
  (bind _tbtool (Variables|Default|GetTBTool))
  (Utilities|IsValid _tbtool
    (:"Is Valid"
      (Class|BPCTBToolNC|SaveSketch _tbtool)
      (|SetbInkFired (> (Class|BPCTBToolNC|GetSketchPhase _tbtool) 0)))))
