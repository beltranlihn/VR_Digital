;; (T21b) bajo el velo: metaball y pacer ocultos, la vida del valle, la mano del rig, Entering_Explora -> ExploreTime y
;; Entering_Ciclos -> Cycles del pacer. VERIFICAR: los setters SetExploreTime (BP_BreathStage_SC, perilla ExploreTime) y
;; SetCycles (BP_Pacer_SC, Cycles int: por eso el Truncate).
(fn SEnPrep ()
  (CallFunction|SEnLoadP)
  (Variables|Z-Estado|SetStep 0)
  (Variables|Z-Estado|SetBreathN 0)
  (Variables|Z-Estado|SetLastPh -1)
  (Variables|Z-Estado|SetZoneT 0.0)
  (Variables|Z-Estado|SetLow false)
  (Variables|Z-Estado|SetHelped false)
  (Variables|Z-Estado|SetSetF1 false)
  (Variables|Z-Estado|SetSetF2 false)
  (Variables|Z-Estado|SetSaidNat false)
  (Variables|Z-Estado|SetSaid14 false)
  (Variables|Z-Estado|SetSaid15a false)
  (Variables|Z-Estado|SetSaid15b false)
  (CallFunction|SEnHideMech)
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (Class|BPBreathStageSC|StageEnv (Variables|Z-Estado|GetBS))
      (Class|BPBreathStageSC|SetExploreTime :self (Variables|Z-Estado|GetBS) :ExploreTime (Variables|C-Partitura|GetEnteringExplora))
      (Utilities|IsValid (Variables|Z-Estado|GetBRig)
          (:"Is Valid"
            (Class|BPBreathRigSC|SetHandedness :self (Variables|Z-Estado|GetBRig) :bRightSide (Variables|0-Contrato|GetRightUse))
            (Class|BPBreathRigSC|SetFakeBreath :self (Variables|Z-Estado|GetBRig) :bFakeBreath (Variables|0-Contrato|GetAutoSim))
            (Utilities|IsValid (Variables|Z-Estado|GetPacer)
                (:"Is Valid"
                  (Class|BPPacerSC|SetCycles :self (Variables|Z-Estado|GetPacer) :Cycles (Math|Float|Truncate (Variables|C-Partitura|GetEnteringCiclos))))))))))
