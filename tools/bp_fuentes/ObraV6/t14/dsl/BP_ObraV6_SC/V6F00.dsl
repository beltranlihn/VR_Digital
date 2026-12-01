(fn V6F00 ()
  ;; 0 Arranque: espera el precalentado y la celda (V6_Hall; en debug 0-4 no hay celda que esperar)
  (if (and (Variables|Z-Estado|GetPrewarmed) (or (Variables|Z-Estado|GetCellVis) (and (>= (Variables|B-Debug|GetDebugStage) 0) (<= (Variables|B-Debug|GetDebugStage) 4))))
    (if (< (Variables|B-Debug|GetDebugStage) 0)
      (Variables|Z-Estado|SetFaseNext 1)
    (CallFunction|V6GoFase)
      (else
        (CallFunction|V6DebugJump)))))
