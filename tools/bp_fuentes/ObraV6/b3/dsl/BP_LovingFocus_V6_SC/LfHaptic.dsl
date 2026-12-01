;; Vibracion continua de los dos mandos con amplitud A (0 la apaga). Funcion aparte por el IsValid (ver LfCam).
(fn LfHaptic (A)
  (bind pc (Game|GetPlayerController 0))
  (Utilities|IsValid pc
    (:"Is Valid"
      (Game|Feedback|SetHapticsbyValue pc (Variables|E-Corriente|GetHapFreq) A)
      (Game|Feedback|SetHapticsbyValue pc (Variables|E-Corriente|GetHapFreq) A "Right"))))
