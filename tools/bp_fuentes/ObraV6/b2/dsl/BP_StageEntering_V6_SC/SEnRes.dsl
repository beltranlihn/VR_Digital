(fn SEnRes ()
  ;; BREATH: un puntaje 0-1 por ciclo guiado (CycleScores de BP_BreathStage_SC, como ResBreath de la demo)
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (Variables|Y-Resultados|SetResScores (Class|BPBreathStageSC|GetCycleScores (Variables|Z-Estado|GetBS))))))
