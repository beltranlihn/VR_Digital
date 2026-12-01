(event EventBeginPlay
  (CallFunction|EnsureStrings)
  (CallFunction|InitLook)
  (CallFunction|MakeNames)
  (CallFunction|BuildSynth))

(event EventTick (DeltaSeconds)
  (CallFunction|HarpTick2 DeltaSeconds))

(event EnhancedInputActionIA_Shoot_Right (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EnhancedInputActionIA_Shoot_Left (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EnhancedInputActionIA_Grab_Right_Pressed (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EnhancedInputActionIA_Grab_Right_Released (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EnhancedInputActionIA_Grab_Left_Pressed (ActionValue ElapsedSeconds TriggeredSeconds InputAction))

(event EnhancedInputActionIA_Grab_Left_Released (ActionValue ElapsedSeconds TriggeredSeconds InputAction))
