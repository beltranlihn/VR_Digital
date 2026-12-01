(event EventBeginPlay
  (CallFunction|TourBegin))

(event Collision|EventActorBeginOverlap (OtherActor))

(event EnhancedInputActionIA_Shoot_Right (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EventTick (DeltaSeconds)
  (CallFunction|DirectorStep (Math|Float|Min(Float) DeltaSeconds 0.0333))
  (CallFunction|CheckController self)
  (CallFunction|IntroStep)
  (CallFunction|GateStepTB)
  (CallFunction|SizeGate DeltaSeconds)
  (CallFunction|UpdateTipColor self))

(event EnhancedInputActionIA_Hand_IndexCurl_Right (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EnhancedInputActionIA_Hand_IndexCurl_Left (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EnhancedInputActionIA_Shoot_Left (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EventEndPlay (EndPlayReason)
  (CallFunction|RemoveDrawIMC))
