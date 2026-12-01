(fn V6Read4 ()
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC_C"))
  (Utilities|IsValid _returnvalue
    (:"Is Valid"
      (|SetbReady (|GetbInstrReady _returnvalue))
      (|SetbDone (|GetbStageDone _returnvalue)))
    (:"Is Not Valid"
      (|SetbReady true)
      (|SetbDone true))))
