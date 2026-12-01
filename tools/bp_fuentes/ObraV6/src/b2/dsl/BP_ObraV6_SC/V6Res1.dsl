(fn V6Res1 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageRecognizing_V6_SC.BP_StageRecognizing_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Variables|Y-Resultados|SetResBeats (Class|BPStageRecognizingV6SC|GetResBeats _s))
      (Development|PrintString "V6: resultados de la etapa 1 leidos" :bPrintToScreen false))))
