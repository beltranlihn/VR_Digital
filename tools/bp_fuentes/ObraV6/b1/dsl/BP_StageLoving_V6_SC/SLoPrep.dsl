(fn SLoPrep ()
  ;; BP_MindDirector_SC Mode 1 de la copia, sin tocar su grafo. El plan dice "arranca solo al cargar": aca, si todavia esta en
  ;; su fase 0 (espera StartDelay, 2 s), se lo RETIENE con StartDelay = HoldDelay y StageBegin lo suelta. Si ya arranco, sigue
  ;; como el plan. (Valor de instancia de runtime, no del asset: el nivel no cambia.) bAuto: EEGIn 1 = calma forzada
  ;; (la entrada para el sensor; bDebugAuto no sirve: se lee antes del Play, gotcha 628).
  (Utilities|IsValid (Variables|Z-Estado|GetMD)
    (:"Is Valid"
      (if (== (Class|BPMindDirectorSC|GetPhase (Variables|Z-Estado|GetMD)) 0)
        (Class|BPMindDirectorSC|SetStartDelay :self (Variables|Z-Estado|GetMD) :StartDelay (Variables|A-Autor|GetHoldDelay)))
      (if (Variables|0-Contrato|GetAutoSim)
        (Class|BPMindDirectorSC|SetEEGIn :self (Variables|Z-Estado|GetMD) :EEGIn 1.0)))))
