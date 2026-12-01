;; el aro de la maqueta late con el latido real (SetLive con BeatEnv); ayuda V6_21h a Instr_AyudaA[1] sin zona; HeartPulses
;; pulsos -> ok y bInstrReady
(fn SReInstr ()
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (if (and (not (Variables|Z-Estado|GetHelped)) (and (not (Class|BPHeartManagerSC|GetHeartZone (Variables|Z-Estado|GetHM))) (and (>= (Variables|Z-Estado|GetPT) (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetInstrAyudaA) 1)) (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT)))))
        (Variables|Z-Estado|SetHelped true)
        (CallFunction|SReSay :Clip (Variables|A-Autor|GetVo21h)))
      (bind be (Class|BPHeartManagerSC|GetBeatEnv (Variables|Z-Estado|GetHM)))
      (if (and (not (Variables|Z-Estado|GetBeatHi)) (> be 0.6))
        (Variables|Z-Estado|SetBeatHi true)
        (Variables|Z-Estado|SetLocalBeats (+ (Variables|Z-Estado|GetLocalBeats) 1)))
      (if (< be 0.3)
        (Variables|Z-Estado|SetBeatHi false))
      (if (and (not (Variables|0-Contrato|GetInstrReady)) (>= (Math|Integer|Max(Integer) (Class|BPHeartManagerSC|GetBeatCount (Variables|Z-Estado|GetHM)) (Variables|Z-Estado|GetLocalBeats)) (Variables|A-Autor|GetHeartPulses)))
        (Variables|0-Contrato|SetInstrReady true)
        (CallFunction|SReStepOk)
        (Development|PrintString "V6 StageRecognizing: tres pulsos: bInstrReady" :bPrintToScreen false))
      (Utilities|IsValid (Variables|Z-Estado|GetPanel)
        (:"Is Valid"
          (Class|BPInstrPanelV6SC|SetLive :self (Variables|Z-Estado|GetPanel) :R (+ (Variables|A-Autor|GetLiveBase) (* (Variables|A-Autor|GetLiveAmp) (Class|BPHeartManagerSC|GetBeatEnv (Variables|Z-Estado|GetHM))))))))))
