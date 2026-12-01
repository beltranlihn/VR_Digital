(fn SSuSlots ()
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|SetSlotA :self (Variables|Z-Estado|GetPanel) :SlotA (Class|BPTBDirectorNC|GetSlotColorA (Variables|Z-Estado|GetTB)))
      (Class|BPInstrPanelV6SC|SetSlotB :self (Variables|Z-Estado|GetPanel) :SlotB (Class|BPTBDirectorNC|GetSlotColorB (Variables|Z-Estado|GetTB))))))
