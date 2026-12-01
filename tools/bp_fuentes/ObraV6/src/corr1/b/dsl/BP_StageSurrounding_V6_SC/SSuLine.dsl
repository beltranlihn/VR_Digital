(fn SSuLine (Key)
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelLine :self (Variables|Z-Estado|GetPanel) :LineKey Key))))
