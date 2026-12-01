(fn V6F03 ()
  ;; 3 Velo pleno: descarga la celda anterior, espera que se vaya (su tag de prueba en 0, al menos 2 cuadros; plan B de R09),
  ;; carga la K, titulo (V6TitleTick). Al quedar visible: PawnTo + StagePrepare (V6CellReady). Sale con la celda visible y
  ;; PT >= Trans_VeloMinimo; tope Trans_VeloMinimo + Trans_CargaTope (abre igual y lo deja en el log).
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6CellUnload)
    (Variables|Z-Estado|SetCellWait 0)
    (Variables|Z-Estado|SetNextIdx (+ (Variables|Z-Estado|GetK) 1))
    (Rendering|Material|SetMaterial (Variables|Default|GetTitle) 0 (Utilities|Array|Get(acopy) (Variables|A-Autor|GetTitleMIs) (Variables|Z-Estado|GetK))))
  (Variables|Z-Estado|SetCellWait (+ (Variables|Z-Estado|GetCellWait) 1))
  (if (and (not (Variables|Z-Estado|GetFB)) (and (>= (Variables|Z-Estado|GetCellWait) 3) (or (== (Utilities|Array|Length (Actor|GetAllActorswithTag (Variables|Z-Estado|GetUnloadTag))) 0) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetTransCargaTope)))))
    (Variables|Z-Estado|SetFB true)
    (CallFunction|V6CellLoad))
  (if (and (Variables|Z-Estado|GetFB) (or (and (Variables|Z-Estado|GetCellVis) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetTransVeloMinimo))) (>= (Variables|Z-Estado|GetPT) (+ (Variables|C-Partitura|GetTransVeloMinimo) (Variables|C-Partitura|GetTransCargaTope)))))
    (if (not (Variables|Z-Estado|GetCellVis))
      (Development|PrintString "V6: ATENCION - la celda no quedo visible a tiempo: el velo abre igual" :bPrintToScreen false))
    (Variables|Z-Estado|SetFaseNext 4)
    (CallFunction|V6GoFase)))
