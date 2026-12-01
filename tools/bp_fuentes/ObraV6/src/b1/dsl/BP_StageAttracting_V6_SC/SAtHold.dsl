(fn SAtHold ()
  (Utilities|IsValid (Variables|Z-Estado|GetHang)
    (:"Is Valid"
      (if (not (Variables|Z-Estado|GetPrereq))
        (Variables|Z-Estado|SetPrereq true)
        (Actor|Tick|AddTickPrerequisiteActor :self (Variables|Z-Estado|GetHang) :PrerequisiteActor self))
      (Actor|Tick|SetActorTickEnabled :self (Variables|Z-Estado|GetHang) :bEnabled false)
      (Rendering|SetActorHiddenInGame (Variables|Z-Estado|GetHang) true))))
