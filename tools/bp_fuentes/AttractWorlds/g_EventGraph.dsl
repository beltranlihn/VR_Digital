(event EventBeginPlay
  (CallFunction|AwBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|AwStep :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
(event EventEndPlay (EndPlayReason)
  (if (== (Variables|C-Cierre|GetMsaaStage) 2)
    (Development|ExecuteConsoleCommand :Command "r.MSAACount 4")))