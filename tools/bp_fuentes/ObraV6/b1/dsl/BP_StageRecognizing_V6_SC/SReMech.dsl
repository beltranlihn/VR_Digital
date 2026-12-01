(fn SReMech ()
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (if (and (>= (Variables|Z-Estado|GetPh) 2) (Class|BPHeartManagerSC|GetStageDone (Variables|Z-Estado|GetHM)))
        (Variables|0-Contrato|SetStageDone true)))))
