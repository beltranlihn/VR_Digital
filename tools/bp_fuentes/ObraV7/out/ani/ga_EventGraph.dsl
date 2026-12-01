(event EventBeginPlay (CallFunction|ArmBoot))
(event EventTick (DeltaSeconds) (CallFunction|ArmTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.0333)))