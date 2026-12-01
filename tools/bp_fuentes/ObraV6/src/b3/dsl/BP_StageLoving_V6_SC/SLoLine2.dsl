(fn SLoLine2 ()
  ;; la segunda linea del panel narrativo (VERIFICAR: PanelLine, T13)
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelLine :self (Variables|Z-Estado|GetPanel) :LineKey (Variables|A-Autor|GetLine2S)))))
