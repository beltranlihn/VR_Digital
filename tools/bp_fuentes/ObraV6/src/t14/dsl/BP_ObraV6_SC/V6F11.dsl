(fn V6F11 ()
  ;; 11 Viaje (STUB de T26): Soul.Depart; carga V6_Hall SIN descargar V6_Surrounding (conviven hasta los creditos: KeepLS).
  ;; Sale con el Hall visible y PT >= Final_Viaje (si el Hall tarda, el viaje se alarga; tope + Trans_CargaTope).
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6Depart)
    (Variables|Z-Estado|SetKeepLS (Variables|Z-Estado|GetCurLS))
    (Variables|Z-Estado|SetNextIdx 0)
    (CallFunction|V6CellLoad))
  (if (or (and (Variables|Z-Estado|GetCellVis) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetFinalViaje))) (>= (Variables|Z-Estado|GetPT) (+ (Variables|C-Partitura|GetFinalViaje) (Variables|C-Partitura|GetTransCargaTope))))
    (Variables|Z-Estado|SetFaseNext 12)
    (CallFunction|V6GoFase)))
