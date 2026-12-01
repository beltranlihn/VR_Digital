(fn SAtStepOk ()
  ;; borde del panel 0,3 s + SFX_V6_StepOk (VERIFICAR: PanelStepOk, T13)
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelStepOk (Variables|Z-Estado|GetPanel)))))
