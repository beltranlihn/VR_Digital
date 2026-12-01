;; enciende la etiqueta LabN del panel y avanza el contador
(fn SSuLab ()
  (Variables|Z-Estado|SetLabN (+ (Variables|Z-Estado|GetLabN) 1))
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelLabel :self (Variables|Z-Estado|GetPanel) :Lab (- (Variables|Z-Estado|GetLabN) 1) :bOn (Variables|A-Autor|GetYes)))))
