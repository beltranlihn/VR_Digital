(event EventBeginPlay
  (CallFunction|V6Boot))
(event EventTick (DeltaSeconds)
  (CallFunction|V6Run :Dt DeltaSeconds))
