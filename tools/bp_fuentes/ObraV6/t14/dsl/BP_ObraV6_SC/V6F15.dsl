(fn V6F15 ()
  ;; 15 Compartir (STUB de T27): sin botones todavia: el cortafuegos Res_Cortafuegos elige KEEP
  (if (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetResCortafuegos))
    (Development|PrintString "V6: STUB fase 15, cortafuegos -> KEEP" :bPrintToScreen false)
    (Variables|Z-Estado|SetFaseNext 16)
    (CallFunction|V6GoFase)))
