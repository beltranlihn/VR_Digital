(fn HandRead ()
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC_C"))
  (Utilities|IsValid _returnvalue
    (:"Is Valid"
      (Variables|Interno|SetUserRight (|GetbRightHanded _returnvalue)))))
