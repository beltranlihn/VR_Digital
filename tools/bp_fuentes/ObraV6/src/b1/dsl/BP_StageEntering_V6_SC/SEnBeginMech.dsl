(fn SEnBeginMech ()
  ;; la esfera y el pacer aparecen; StageIntro (metaball + ToSensor) y StageBegin (rig activo, exploracion, cuenta, pacer)
  ;; seguidos: el ">= 10" de StageTool cubre el Begin temprano (tracker de BP_BreathStage_SC, 2026-09-30).
  ;; VERIFICAR: las voces internas de la etapa (ClipInstr/Explore/Help/Ready, CountSound, HoldSound/ExhaleSound, bCycleVO) en
  ;; la instancia de V6_Entering (copia de L_Demo_Breath): si son las VO_* de la Obra, suenan encima de V6_11.
  (CallFunction|SEnShowMech)
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (Class|BPBreathStageSC|StageIntro (Variables|Z-Estado|GetBS))
      (Class|BPBreathStageSC|StageBegin (Variables|Z-Estado|GetBS)))))
