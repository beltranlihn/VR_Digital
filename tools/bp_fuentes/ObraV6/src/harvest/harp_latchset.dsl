(fn LatchSet (Right)
  (bind _returnvalue (Game|GetPlayerController 0))
  (bind _returnvalue_1 0.6)
  (bind _hapticscale (Variables|3-Toque|GetHapticScale))
  (bind _returnvalue_2 (* _hapticscale _returnvalue_1))
  (CallFunction|LatchShow Right)
  (if Right
    (Variables|Z-Estado|SetLatchR1 (Variables|Z-Estado|GetHeldR1))
    (Development|PrintString (Utilities|String|Append "HARP latch " (Utilities|String|ToString(Integer) (- (Variables|Z-Estado|GetHeldR1) 1))) false)
    (Game|Feedback|PlayHapticEffect _returnvalue (Variables|3-Toque|GetHapticEffect) "Right" _returnvalue_2)
    (else
      (Variables|Z-Estado|SetLatchL1 (Variables|Z-Estado|GetHeldL1))
      (Development|PrintString (Utilities|String|Append "HARP latch " (Utilities|String|ToString(Integer) (- (Variables|Z-Estado|GetHeldL1) 1))) false)
      (Game|Feedback|PlayHapticEffect _returnvalue (Variables|3-Toque|GetHapticEffect) "Left" _returnvalue_2))))
