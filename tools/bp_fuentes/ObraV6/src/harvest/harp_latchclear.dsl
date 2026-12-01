(fn LatchClear (Right)
  (if Right
    (Variables|Z-Estado|SetLatchR1 0)
    (else
      (Variables|Z-Estado|SetLatchL1 0))))
