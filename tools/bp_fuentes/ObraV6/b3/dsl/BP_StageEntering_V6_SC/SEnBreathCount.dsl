(fn SEnBreathCount ()
  ;; BreathCount de la demo: una respiracion = bajar de -0,3 y volver a pasar 0,4 (BreathSigned del rig)
  (Utilities|IsValid (Variables|Z-Estado|GetBRig)
    (:"Is Valid"
      (bind s (Class|BPBreathRigSC|GetBreathSigned (Variables|Z-Estado|GetBRig)))
      (if (< s -0.3)
        (Variables|Z-Estado|SetLow true))
      (if (and (Variables|Z-Estado|GetLow) (> s 0.4))
        (Variables|Z-Estado|SetLow false)
        (Variables|Z-Estado|SetBreathN (+ (Variables|Z-Estado|GetBreathN) 1)))
      (Utilities|IsValid (Variables|Z-Estado|GetPanel)
        (:"Is Valid"
          (Class|BPInstrPanelV6SC|SetLive :self (Variables|Z-Estado|GetPanel) :R (+ (Variables|A-Autor|GetLiveBase) (* (Variables|A-Autor|GetLiveAmp) s))))))))
