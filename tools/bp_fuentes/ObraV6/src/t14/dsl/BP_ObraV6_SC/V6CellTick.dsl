(fn V6CellTick ()
  ;; "celda visible" = ya hay en el mundo un actor con su tag de prueba (CellProbe: hall_tiles / v6_start). Los actores de un
  ;; nivel en streaming solo existen para GetAllActorsWithTag cuando el nivel ya se agrego al mundo. Marca "V6 CELL <nombre>".
  (bind _n (Utilities|Array|Length (Actor|GetAllActorswithTag (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellProbe) (Variables|Z-Estado|GetCurIdx)))))
  (if (and (Variables|Z-Estado|GetLoaded) (and (not (Variables|Z-Estado|GetCellVis)) (> _n 0)))
    (Variables|Z-Estado|SetCellVis true)
    (Development|PrintString (Utilities|String|Append "V6 CELL " (Utilities|Array|Get(acopy) (Variables|A-Autor|GetCellName) (Variables|Z-Estado|GetCurIdx))) :bPrintToScreen false)
    (CallFunction|V6CellReady)))
