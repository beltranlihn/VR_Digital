(fn V6F00 ()
  (if (and (|GetbPrewarmed) (or (|GetbCellVis) (and (>= (Variables|B-Debug|GetDebugStage) 0) (<= (Variables|B-Debug|GetDebugStage) 4))))
    (if (< (Variables|B-Debug|GetDebugStage) 0)
      (Variables|Z-Estado|SetFaseNext 1)
      (CallFunction|V6GoFase)
      (else
        (CallFunction|V6DebugJump)))))
