(fn SetCell (K On)
  (for _index (range (Utilities|Array|Length (Variables|Interno|GetCellIdx)))
    (if (== (Utilities|Array|Get(acopy) (Variables|Interno|GetCellIdx) _index) K)
      (CallFunction|SetActorOn (Utilities|Array|Get(acopy) (Variables|Interno|GetCellActors) _index) On (Utilities|Array|Get(acopy) (Variables|Interno|GetInitColl) _index) (== K 2)))))
