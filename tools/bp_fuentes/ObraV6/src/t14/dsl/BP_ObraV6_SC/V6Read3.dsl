(fn V6Read3 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Variables|Z-Estado|SetReady (Class|BPStageAttractingV6SC|GetInstrReady _s))
      (Variables|Z-Estado|SetDone (Class|BPStageAttractingV6SC|GetStageDone _s)))
    (:"Is Not Valid"
      (Variables|Z-Estado|SetReady true)
      (Variables|Z-Estado|SetDone true))))
