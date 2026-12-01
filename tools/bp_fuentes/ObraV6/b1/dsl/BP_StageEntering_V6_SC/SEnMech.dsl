(fn SEnMech ()
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (if (and (>= (Variables|Z-Estado|GetPh) 2) (Class|BPBreathStageSC|GetStageDone (Variables|Z-Estado|GetBS)))
        (Variables|0-Contrato|SetStageDone true)))))
