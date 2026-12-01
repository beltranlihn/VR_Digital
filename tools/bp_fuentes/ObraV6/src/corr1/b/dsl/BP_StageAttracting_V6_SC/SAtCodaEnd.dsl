;; El hang ya se oculto (Attr_HangSeVa de salida) -> marca; con V6_45 dicha y terminada, a Attr_CodaCola s: bStageDone (una vez).
(fn SAtCodaEnd ()
  (if (and (Variables|Z-Estado|GetDisOn) (and (not (Variables|Z-Estado|GetHangGone)) (>= (Variables|Z-Estado|GetDisT) (Variables|C-Partitura|GetAttrHangSeVa))))
    (Variables|Z-Estado|SetHangGone true)
    (Variables|Z-Estado|SetHangGoneAt (Variables|Z-Estado|GetCodaT))
    (Development|PrintString "V6 StageAttracting: hang oculto" :bPrintToScreen false))
  (if (and (Variables|Z-Estado|GetHangGone) (and (not (Variables|0-Contrato|GetStageDone)) (and (Variables|Z-Estado|GetSaid45) (and (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT)) (>= (Variables|Z-Estado|GetCodaT) (+ (Variables|Z-Estado|GetHangGoneAt) (Variables|C-Partitura|GetAttrCodaCola)))))))
    (Variables|0-Contrato|SetStageDone true)
    (Development|PrintString "V6 StageAttracting: coda corta: fin de la etapa" :bPrintToScreen false)))
