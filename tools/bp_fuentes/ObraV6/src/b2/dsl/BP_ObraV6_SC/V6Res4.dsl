(fn V6Res4 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Variables|Y-Resultados|SetResInk (Class|BPStageSurroundingV6SC|GetResInk _s))
      (Variables|Y-Resultados|SetResStrokes (Class|BPStageSurroundingV6SC|GetResStrokes _s))
      (Development|PrintString "V6: resultados de la etapa 4 leidos" :bPrintToScreen false))))
