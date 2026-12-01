(event EventBeginPlay
  (CallFunction|RVBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|RVTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
