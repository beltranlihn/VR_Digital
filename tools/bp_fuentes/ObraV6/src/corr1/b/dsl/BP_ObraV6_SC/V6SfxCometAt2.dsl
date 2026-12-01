(fn V6SfxCometAt2 ()
  (Utilities|IsValid (Variables|Z-Estado|GetCometAC)
    (:"Is Valid"
      (Transformation|SetWorldLocation (Variables|Z-Estado|GetCometAC) (Transformation|GetActorLocation (Variables|Z-Estado|GetSoul))))))
