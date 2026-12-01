(fn HallGrabTick ()
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC_C"))
  (Utilities|IsValid _returnvalue
    (:"Is Valid"
      (Variables|Interno|SetHallGrabbed (and (== (Class|FaceTrackingComponentPICO|GetMode _returnvalue) 1) (>= (Class|BPHallDirectorSC|GetStep _returnvalue) 13))))))
