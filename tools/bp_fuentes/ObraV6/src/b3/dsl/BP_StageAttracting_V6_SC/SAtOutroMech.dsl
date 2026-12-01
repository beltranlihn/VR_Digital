;; (T24b) BP_Harp_SC.Release(): los mandos se van, vuelven las manos y se quita el contexto de input; el hang oculto
(fn SAtOutroMech ()
  (Utilities|IsValid (Variables|Z-Estado|GetHang)
    (:"Is Valid"
      (Class|BPHarpSC|Release (Variables|Z-Estado|GetHang))
      (Actor|Tick|SetActorTickEnabled :self (Variables|Z-Estado|GetHang) :bEnabled false)
      (Rendering|SetActorHiddenInGame (Variables|Z-Estado|GetHang) true))))
