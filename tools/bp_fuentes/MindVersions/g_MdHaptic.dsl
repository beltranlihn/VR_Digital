(fn MdHaptic (A)
  (bind pc (Game|GetPlayerController 0))
  (Utilities|IsValid pc
    (:"Is Valid"
      (Game|Feedback|SetHapticsbyValue pc (Variables|E-Corriente|GetHapFreq) A)
      (Game|Feedback|SetHapticsbyValue pc (Variables|E-Corriente|GetHapFreq) A "Right"))))