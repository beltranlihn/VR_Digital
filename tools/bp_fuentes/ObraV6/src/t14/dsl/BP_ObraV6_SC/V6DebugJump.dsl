(fn V6DebugJump ()
  ;; DebugStage 0-4: salta al velo pleno de esa etapa (fase 3, que carga su celda) · 5: la carga final (V6_Surrounding ya
  ;; cargada en el arranque) · 6: los resultados (V6_Hall ya cargado).
  (if (<= (Variables|B-Debug|GetDebugStage) 4)
    (Variables|Z-Estado|SetK (Variables|B-Debug|GetDebugStage))
    (Variables|Z-Estado|SetFaseNext 3)
    (CallFunction|V6GoFase)
    (elif (== (Variables|B-Debug|GetDebugStage) 5)
      (Variables|Z-Estado|SetK 4)
      (Variables|Z-Estado|SetFaseNext 10)
    (CallFunction|V6GoFase)
      (else
        (Variables|Z-Estado|SetK 4)
        (Variables|Z-Estado|SetFaseNext 13)
    (CallFunction|V6GoFase)))))
