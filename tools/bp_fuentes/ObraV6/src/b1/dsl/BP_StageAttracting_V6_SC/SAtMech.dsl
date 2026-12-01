(fn SAtMech ()
  (if (Variables|Z-Estado|GetHangHold)
    (CallFunction|SAtHold))
  (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (if (and (>= (Variables|Z-Estado|GetPh) 2) (Class|BPAttractWorldSC|GetStageDone (Variables|Z-Estado|GetAW)))
        (Variables|0-Contrato|SetStageDone true)))))
