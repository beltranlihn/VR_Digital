(fn SSuOutroMech ()
  ;; la paleta y el pincel se van; el dibujo QUEDA visible (T01-7: ContractDone no lo oculta)
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (Class|BPTBDirectorNC|StageOutro (Variables|Z-Estado|GetTB))
      (Class|BPTBDirectorNC|SetHidePawnHands :self (Variables|Z-Estado|GetTB) :bHidePawnHands false))))
