(fn HoldChange2 (Old New Speed Right Z)
  (CallFunction|NoteOffif2 Old Right)
  (CallFunction|NoteonIf New Speed Right)
  (CallFunction|HoldBegin New Right Z)
  (if Right
    (Variables|Z-Estado|SetHeldR1 (+ New 1))
    (else
      (Variables|Z-Estado|SetHeldL1 (+ New 1)))))
