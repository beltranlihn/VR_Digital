(fn V6Call2 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageLoving_V6_SC.BP_StageLoving_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetVerb)
            (:0
              (Class|BPStageLovingV6SC|StagePrepare :self _s :bRight (Variables|Z-Estado|GetRight) :bAuto (Variables|B-Debug|GetAuto)))
            (:1
              (Class|BPStageLovingV6SC|StageIntro _s))
            (:2
              (Class|BPStageLovingV6SC|StageBegin _s))
            (:3
              (Class|BPStageLovingV6SC|StageRequestEnd _s))
            (:4
              (Class|BPStageLovingV6SC|StageOutro _s))))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - no esta BP_StageLoving_V6_SC en la celda" :bPrintToScreen false))))
