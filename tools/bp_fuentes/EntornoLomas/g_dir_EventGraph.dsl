(event EventBeginPlay (CallFunction|ElBoot))
(event EventTick (DeltaSeconds) (CallFunction|ElTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.1)))
(event EventEndPlay (EndPlayReason) (CallFunction|ElEnd))