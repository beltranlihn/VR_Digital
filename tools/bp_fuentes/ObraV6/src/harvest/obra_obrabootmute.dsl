(fn ObraBootMute ()
  (if (not (Variables|Interno|GetBooted))
    (bind _outactors (Actor|GetAllActorsOfClass "/Script/Engine.AmbientSound"))
    (for _array_element _outactors
      (Audio|Components|Audio|SetPaused (Class|AmbientSound|GetAudioComponent _array_element) true))))
