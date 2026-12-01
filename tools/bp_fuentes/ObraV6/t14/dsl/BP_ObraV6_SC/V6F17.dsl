(fn V6F17 ()
  ;; 17 Constelacion y creditos (STUB de T27): descarga V6_Surrounding; Creditos_Dur
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6UnloadKeep))
  (if (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetCreditosDur))
    (Variables|Z-Estado|SetFaseNext 18)
    (CallFunction|V6GoFase)))
