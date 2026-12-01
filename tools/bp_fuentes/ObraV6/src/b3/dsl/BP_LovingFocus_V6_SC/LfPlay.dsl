(fn LfPlay (Snd Vol Pitch)
  (Utilities|IsValid Snd
    (:"Is Valid"
      (Audio|PlaySound2D :Sound Snd :VolumeMultiplier Vol :PitchMultiplier Pitch))))
