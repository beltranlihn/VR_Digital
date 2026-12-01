(fn SEnPrep ()
  ;; bajo el velo: metaball y pacer ocultos hasta la practica (FBoot de la demo), la vida del valle (StageEnv) y la mano del
  ;; rig. bAuto: VERIFICAR que BP_BreathRig_SC tenga bFakeBreath (respiracion falsa); si no, quitar esa linea: el pacer de la
  ;; etapa corre y cierra solo aunque nadie respire.
  (CallFunction|SEnHideMech)
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (Class|BPBreathStageSC|StageEnv (Variables|Z-Estado|GetBS))
      (Utilities|IsValid (Variables|Z-Estado|GetBRig)
          (:"Is Valid"
            (Class|BPBreathRigSC|SetHandedness :self (Variables|Z-Estado|GetBRig) :bRightSide (Variables|0-Contrato|GetRightUse))
            (Class|BPBreathRigSC|SetFakeBreath :self (Variables|Z-Estado|GetBRig) :bFakeBreath (Variables|0-Contrato|GetAutoSim)))))))
