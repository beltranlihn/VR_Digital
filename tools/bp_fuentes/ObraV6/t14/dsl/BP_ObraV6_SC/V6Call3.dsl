(fn V6Call3 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetVerb)
            (:0
              (Class|BPStageAttractingV6SC|StagePrepare :self _s :bRight (Variables|Z-Estado|GetRight) :bAuto (Variables|B-Debug|GetAuto)))
            (:1
              (Class|BPStageAttractingV6SC|StageIntro _s))
            (:2
              (Class|BPStageAttractingV6SC|StageBegin _s))
            (:3
              (Class|BPStageAttractingV6SC|StageRequestEnd _s))
            (:4
              (Class|BPStageAttractingV6SC|StageOutro _s))))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - no esta BP_StageAttracting_V6_SC en la celda" :bPrintToScreen false))))
