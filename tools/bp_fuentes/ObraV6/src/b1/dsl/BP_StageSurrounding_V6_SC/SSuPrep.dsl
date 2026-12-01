(fn SSuPrep ()
  ;; la mano elegida dibuja: SetHandedness(LeftHanded = no derecha). HoldTime 9 ya esta en la instancia (T10).
  (Variables|Z-Estado|SetWaitTB false)
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (Class|BPTBDirectorNC|SetHandedness :self (Variables|Z-Estado|GetTB) :LeftHanded (not (Variables|0-Contrato|GetRightUse))))))
