(event EventBeginPlay
  (CallFunction|MdBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|MdStep :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))