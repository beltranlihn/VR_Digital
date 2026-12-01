(fn V7Door (East Open)
  (if East
    (Variables|Default|SetDoorET Open)
    (else
      (Variables|Default|SetDoorWT Open)
      (if (and (== (Variables|Default|GetMode) 1) (> Open 0.5))
        (Audio|PlaySoundAtLocation :Sound (Variables|Default|GetSndDoor) :Location (Variables|Default|GetPuertaMundo) :VolumeMultiplier 0.8)))))
