(fn V6F14 ()
  ;; 14 Explorar (STUB de T27): Res_Explorar
  (if (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetResExplorar))
    (Variables|Z-Estado|SetFaseNext 15)
    (CallFunction|V6GoFase)))
