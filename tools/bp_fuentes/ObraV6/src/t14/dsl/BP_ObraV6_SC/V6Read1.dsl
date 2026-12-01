(fn V6Read1 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageRecognizing_V6_SC.BP_StageRecognizing_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Variables|Z-Estado|SetReady (Class|BPStageRecognizingV6SC|GetInstrReady _s))
      (Variables|Z-Estado|SetDone (Class|BPStageRecognizingV6SC|GetStageDone _s)))
    (:"Is Not Valid"
      (Variables|Z-Estado|SetReady true)
      (Variables|Z-Estado|SetDone true))))
