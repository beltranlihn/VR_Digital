(fn AwRidge ()
  (for L (range (Utilities|Array|Length (Variables|Z-Estado|GetRidgeComps)))
    (CallFunction|AwPush :C (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetRidgeComps) L))))