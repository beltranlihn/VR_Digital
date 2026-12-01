(fn HoldChange (Old New Speed Right)
  (CallFunction|NoteOffIf Old Right)
  (CallFunction|NoteonIf New Speed Right)
  (if Right
    (Variables|Z-Estado|SetHeldR1 (+ New 1))
    (else
      (Variables|Z-Estado|SetHeldL1 (+ New 1)))))
