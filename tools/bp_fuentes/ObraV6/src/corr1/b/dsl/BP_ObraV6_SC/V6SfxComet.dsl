(fn V6SfxComet ()
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Variables|Z-Estado|SetCometAC (Audio|SpawnSoundatLocation :Sound (Variables|A-Autor|GetSfxComet) :Location (Transformation|GetActorLocation (Variables|Z-Estado|GetSoul)) :VolumeMultiplier (Variables|A-Autor|GetSfxCometVol))))))
