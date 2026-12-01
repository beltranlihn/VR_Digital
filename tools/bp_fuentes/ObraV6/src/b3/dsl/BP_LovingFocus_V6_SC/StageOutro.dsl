;; (CONTRATO) se apagan la vibracion, el punto y el murmullo
(fn StageOutro ()
  (Variables|Z-Foco|SetBegun false)
  (CallFunction|LfHaptic :A (Math|Float|Min(Float) 0.0 (Variables|Z-Foco|GetFocus)))
  (Utilities|IsValid (Variables|Z-Foco|GetStirComp)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (Variables|Z-Foco|GetStirComp) :VolumeMultiplier 0.001))))
