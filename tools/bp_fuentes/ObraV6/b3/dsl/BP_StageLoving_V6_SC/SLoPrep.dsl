;; (T23b) BP_LovingFocus_V6_SC de la celda (T23b lo coloca en lugar de BP_MindDirector_SC_C_0): su EndHold = Loving_CierreQuieto;
;; bAuto -> foco intermitente (bAutoFocus)
(fn SLoPrep ()
  (CallFunction|SLoLoadP)
  (Variables|Z-Estado|SetStep 0)
  (Variables|Z-Estado|SetHelpN 0)
  (Variables|Z-Estado|SetLfBegun false)
  (Variables|Z-Estado|SetSaid34 false)
  (Variables|Z-Estado|SetSaid36 false)
  (Variables|Z-Estado|SetSaid37 false)
  (Variables|Z-Estado|SetLine2 false)
  (Utilities|IsValid (Variables|Z-Estado|GetLF)
    (:"Is Valid"
      (Class|BPLovingFocusV6SC|SetEndHold :self (Variables|Z-Estado|GetLF) :EndHold (Variables|C-Partitura|GetLovingCierreQuieto))
      (Class|BPLovingFocusV6SC|SetAutoFocus :self (Variables|Z-Estado|GetLF) :bAutoFocus (Variables|0-Contrato|GetAutoSim)))
    (:"Is Not Valid"
      (Development|PrintString "V6 StageLoving: ATENCION - no esta BP_LovingFocus_V6_SC en V6_Loving" :bPrintToScreen false))))
