(event EventBeginPlay
  (CallFunction|LfBoot)
  (CallFunction|LfDotBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|LfStep :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
