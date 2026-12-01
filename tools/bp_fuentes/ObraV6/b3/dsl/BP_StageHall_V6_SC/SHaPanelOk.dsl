(fn SHaPanelOk ()
  ;; el gesto se hizo: borde y ok, y el panel se va (se destruye solo: bAutoDestroy del panel)
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelStepOk (Variables|Z-Estado|GetPanel))
      (Class|BPInstrPanelV6SC|PanelClose :self (Variables|Z-Estado|GetPanel) :GiveOut false))))
