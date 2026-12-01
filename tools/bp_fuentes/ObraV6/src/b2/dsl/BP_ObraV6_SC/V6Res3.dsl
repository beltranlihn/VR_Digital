(fn V6Res3 ()
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Variables|Y-Resultados|SetResNotesV (Class|BPStageAttractingV6SC|GetResNotesV _s))
      (Variables|Y-Resultados|SetResNotesPh (Class|BPStageAttractingV6SC|GetResNotesPh _s))
      (Variables|Y-Resultados|SetResNotesVel (Class|BPStageAttractingV6SC|GetResNotesVel _s))
      (Development|PrintString "V6: resultados de la etapa 3 leidos" :bPrintToScreen false))))
