(fn V6F12 ()
  ;; 12 Regreso (STUB de T26): HallReturn con LeadActor = V6LeadTP. Sale con bReturnDone (cortafuegos Res_Tope).
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6HallReturn))
  (CallFunction|V6HallFlags)
  (if (or (and (Variables|Z-Estado|GetFA) (Variables|Z-Estado|GetDone)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetResTope)))
    (Variables|Z-Estado|SetFaseNext 13)
    (CallFunction|V6GoFase)))
