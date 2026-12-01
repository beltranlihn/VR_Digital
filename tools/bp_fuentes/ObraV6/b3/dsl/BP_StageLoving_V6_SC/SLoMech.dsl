;; cada cuadro: el panel narrativo (fase 1); la primera mirada sostenida (FocusHighT >= FocusHold, PROPUESTA de fila de la
;; Partitura) o Loving_InicioTope -> la mecanica empieza y V6_34; las voces y la ayuda; la gracia; el cierre.
(fn SLoMech ()
  (if (== (Variables|Z-Estado|GetPh) 1)
    (CallFunction|SLoTut))
  (Utilities|IsValid (Variables|Z-Estado|GetLF)
    (:"Is Valid"
      (if (and (>= (Variables|Z-Estado|GetPh) 2) (and (not (Variables|Z-Estado|GetLfBegun)) (or (>= (Class|BPLovingFocusV6SC|GetFocusHighT (Variables|Z-Estado|GetLF)) (Variables|A-Autor|GetFocusHold)) (>= (Variables|Z-Estado|GetT) (+ (Variables|Z-Estado|GetBeginT) (Variables|C-Partitura|GetLovingInicioTope))))))
        (Variables|Z-Estado|SetLfBegun true)
        (Variables|Z-Estado|SetBeginT (Variables|Z-Estado|GetT))
        (Class|BPLovingFocusV6SC|StageBegin (Variables|Z-Estado|GetLF))
        (Development|PrintString "V6 StageLoving: primera mirada: la ameba despierta" :bPrintToScreen false))
      (if (and (Variables|Z-Estado|GetLfBegun) (and (== (Class|BPLovingFocusV6SC|GetMerged (Variables|Z-Estado|GetLF)) 0) (>= (Variables|Z-Estado|GetT) (+ (Variables|Z-Estado|GetBeginT) (Variables|C-Partitura|GetLovingGracia)))))
        (Class|BPLovingFocusV6SC|SetGrace :self (Variables|Z-Estado|GetLF) :bGrace true))
      (if (Variables|Z-Estado|GetLfBegun)
        (CallFunction|SLoVoices)
        (CallFunction|SLoHelp))
      (if (and (>= (Variables|Z-Estado|GetPh) 2) (Class|BPLovingFocusV6SC|GetStageDone (Variables|Z-Estado|GetLF)))
        (Variables|0-Contrato|SetStageDone true)))))
