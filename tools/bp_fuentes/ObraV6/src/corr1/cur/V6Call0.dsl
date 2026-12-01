(fn V6Call0 ()
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageEntering_V6_SC.BP_StageEntering_V6_SC_C"))
  (Utilities|IsValid _returnvalue
    (:"Is Valid"
      (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetVerb)
        (:0
          (Class|BPStageHallV6SC|StagePrepare _returnvalue (|GetbRight) (|GetbAuto)))
        (:1
          (Class|BPBreathStageSC|StageIntro _returnvalue))
        (:2
          (Class|BPBreathStageSC|StageBegin _returnvalue))
        (:3
          (Class|BPBreathStageSC|StageRequestEnd _returnvalue))
        (:4
          (Class|BPBreathStageSC|StageOutro _returnvalue))))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - no esta BP_StageEntering_V6_SC en la celda" false))))
