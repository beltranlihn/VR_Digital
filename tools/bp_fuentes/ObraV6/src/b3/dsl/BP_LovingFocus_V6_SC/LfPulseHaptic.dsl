;; El toque por paquete de Aguas quietas y La linterna (como antes). Funcion aparte por el IsValid.
(fn LfPulseHaptic ()
  (bind pc (Game|GetPlayerController 0))
  (Utilities|IsValid pc
    (:"Is Valid"
      (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (Variables|9-Sonido|GetHapticEffect) :Hand "Left" :Scale (Variables|9-Sonido|GetHapticScale))
      (Game|Feedback|PlayHapticEffect :self pc :HapticEffect (Variables|9-Sonido|GetHapticEffect) :Hand "Right" :Scale (Variables|9-Sonido|GetHapticScale)))))
