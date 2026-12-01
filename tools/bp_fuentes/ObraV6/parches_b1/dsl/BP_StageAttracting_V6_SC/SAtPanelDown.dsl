(fn SAtPanelDown ()
  ;; VERIFICAR: PanelClose(bGiveOut) tiene que destruir el actor al terminar su salida (SetLifeSpan en el panel, T13);
  ;; si no lo hace, agregar aca un DestroyActor diferido.
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelClose :self (Variables|Z-Estado|GetPanel) :GiveOut (Variables|A-Autor|GetGiveOut)))))
