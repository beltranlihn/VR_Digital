(fn PadPress (I P)
  (if (Utilities|Array|IsValidIndex (Variables|Z-Estado|GetPadC) I)
    (return (- (- (Math|Vector|DotProduct (Math|Vector|vector-vector P (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetPadC) I)) (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetPadN) I)) (Variables|4-Hang|GetPadTopH))))
    (else
      (return 0.0))))
