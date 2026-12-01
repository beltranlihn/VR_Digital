(fn SLoMech ()
  (Utilities|IsValid (Variables|Z-Estado|GetMD)
    (:"Is Valid"
      (if (and (>= (Variables|Z-Estado|GetPh) 2) (Class|BPMindDirectorSC|GetStageDone (Variables|Z-Estado|GetMD)))
        (Variables|0-Contrato|SetStageDone true)))))
