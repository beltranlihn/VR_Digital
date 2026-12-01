(fn V6Res2 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageLoving_V6_SC.BP_StageLoving_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Variables|Y-Resultados|SetResFocusSec (Class|BPStageLovingV6SC|GetResFocusSec _s))
      (Variables|Y-Resultados|SetResFocusTotal (Class|BPStageLovingV6SC|GetResFocusTotal _s))
      (Variables|Y-Resultados|SetResMerged (Class|BPStageLovingV6SC|GetResMerged _s))
      (Development|PrintString "V6: resultados de la etapa 2 leidos" :bPrintToScreen false))))
