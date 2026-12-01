;; el unico escritor de volumen de un AudioComponent del director (IsValid incluido)
(fn V6AcVol (AC V)
  (Utilities|IsValid AC
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self AC :VolumeMultiplier V))))
