(fn V6HallPrep ()
  ;; el guion del Hall no usa el contrato entero (lo maneja FlowHall con el BP_HallDirector_SC de la celda); solo recibe
  ;; StagePrepare para saber si es una pasada automatica.
  (bind _s (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageHall_V6_SC.BP_StageHall_V6_SC_C"))
  (Utilities|IsValid _s
    (:"Is Valid"
      (Class|BPStageHallV6SC|StagePrepare :self _s :bRight (Variables|Z-Estado|GetRight) :bAuto (Variables|B-Debug|GetAuto)))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - no esta BP_StageHall_V6_SC en V6_Hall" :bPrintToScreen false))))
