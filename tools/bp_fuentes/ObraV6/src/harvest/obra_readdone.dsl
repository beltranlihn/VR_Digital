(fn ReadDone (K)
  (switch Utilities|FlowControl|Switch|SwitchonInt K
    (:0
      (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Mechanics/Breath/Blueprints/BP_BreathStage_SC.BP_BreathStage_SC_C"))
      (Variables|Interno|SetDoneNow (|GetbStageDone _returnvalue)))
    (:1
      (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC_C"))
      (Variables|Interno|SetDoneNow (|GetbStageDone _returnvalue)))
    (:2
      (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_LovingCell_SC.BP_LovingCell_SC_C"))
      (Variables|Interno|SetDoneNow (|GetbStageDone _returnvalue)))
    (:3
      (bind _returnvalue (Actor|GetActorOfClass "/SC_Sequencer/Blueprints/BP_Sequencer_SC.BP_Sequencer_SC_C"))
      (Variables|Interno|SetDoneNow (|GetbStageDone _returnvalue)))
    (:4
      (bind _returnvalue (Actor|GetActorOfClass "/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C"))
      (Variables|Interno|SetDoneNow (|GetbStageDone _returnvalue)))))
