(fn SAtOutroMech ()
  ;; sin BP_Harp_SC.Release todavia (T24b): el hang deja de tickear y se oculta, y se ocultan los mandos montados
  (CallFunction|SAtHideCtrls)
  (Utilities|IsValid (Variables|Z-Estado|GetHang)
    (:"Is Valid"
      (Actor|Tick|SetActorTickEnabled :self (Variables|Z-Estado|GetHang) :bEnabled false)
      (Rendering|SetActorHiddenInGame (Variables|Z-Estado|GetHang) true))))
