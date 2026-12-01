(fn HallRing (Dt)
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC_C"))
  (Utilities|IsValid _returnvalue
    (:"Is Valid"
      (if (and (>= (Class|BPHallDirectorSC|GetChosenSoul _returnvalue) 0) (> (Utilities|Array|Length (Class|BPSoulPickerSC|GetSouls _returnvalue)) (Class|BPHallDirectorSC|GetChosenSoul _returnvalue)))
        (CallFunction|HallRingStep Dt)))))
