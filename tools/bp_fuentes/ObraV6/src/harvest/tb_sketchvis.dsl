(fn SketchVis (On)
  (for _array_element (Class|BPCTBToolNC|GetSketchSet (Variables|Default|GetTBTool))
    (Rendering|SetActorHiddenInGame _array_element (not On))))
