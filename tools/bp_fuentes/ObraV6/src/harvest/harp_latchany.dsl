(fn LatchAny (I K)
  (Utilities|Array|Resize (Variables|Z-Estado|GetLatch1) (Math|Integer|Max(Integer) (Utilities|Array|Length (Variables|Z-Estado|GetLatch1)) 4))
  (return (and (>= I 0) (or (or (and (!= K 0) (== I (- (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetLatch1)) 1))) (and (!= K 1) (== I (- (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetLatch1) 1) 1)))) (or (and (!= K 2) (== I (- (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetLatch1) 2) 1))) (and (!= K 3) (== I (- (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetLatch1) 3) 1))))))))
