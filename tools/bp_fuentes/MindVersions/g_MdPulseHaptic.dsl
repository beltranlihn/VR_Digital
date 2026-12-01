(fn MdPulseHaptic ()
  (bind pc (Game|GetPlayerController 0))
  (Utilities|IsValid pc
    (:"Is Valid"
      (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (Variables|9-Sonido|GetHapticEffect) :Hand "Left" :Scale (Variables|9-Sonido|GetHapticScale))
      (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (Variables|9-Sonido|GetHapticEffect) :Hand "Right" :Scale (Variables|9-Sonido|GetHapticScale)))))