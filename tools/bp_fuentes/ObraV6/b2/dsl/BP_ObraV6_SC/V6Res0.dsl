(fn V6Res0 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageEntering_V6_SC.BP_StageEntering_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Variables|Y-Resultados|SetResScores (Class|BPStageEnteringV6SC|GetResScores _s))
      (Development|PrintString "V6: resultados de la etapa 0 leidos" :bPrintToScreen false))))
