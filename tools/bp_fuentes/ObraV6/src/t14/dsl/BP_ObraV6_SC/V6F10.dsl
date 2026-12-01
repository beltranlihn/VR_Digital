(fn V6F10 ()
  ;; 10 Carga final (STUB de T26): Soul.FinalCharge; el velo va a negro en Final_NegroRampa (provisorio: T26 lo hace "solo
  ;; entorno"). Sale a Carga_Dur[4] + Final_Giro + Final_AnilloSuelta + Final_Pausa.
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (Variables|Z-Estado|SetPctIdx 6)
    (CallFunction|V6RenderPct)
    (CallFunction|V6FinalCharge)
    (Development|PrintString "V6: STUB fase 10 (carga final), T26 la completa" :bPrintToScreen false))
  (if (>= (Variables|Z-Estado|GetPT) (+ (+ (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetCargaDur) 4) (Variables|C-Partitura|GetFinalGiro)) (+ (Variables|C-Partitura|GetFinalAnilloSuelta) (Variables|C-Partitura|GetFinalPausa))))
    (Variables|Z-Estado|SetFaseNext 11)
    (CallFunction|V6GoFase)))
