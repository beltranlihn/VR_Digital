;; la saliente anterior (si todavia sonaba) a 0: el clip termina solo y se destruye (bAutoDestroy)
(fn V6AmbKillOld ()
  (Utilities|IsValid (Variables|Z-Estado|GetAmbOld)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (Variables|Z-Estado|GetAmbOld) :VolumeMultiplier 0.0))))
