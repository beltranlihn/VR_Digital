(fn SAtPrep ()
  ;; el hang nace oculto y SIN TICK hasta las instrucciones (si tickea, monta los mandos y esconde las manos). PrimaryActorTick
  ;; no se escribe por MCP (gotcha 635): lo hace SAtHold cada cuadro mientras bHangHold. StartDelay ya esta en 99999 en la
  ;; instancia de V6_Attracting (T10).
  (Variables|Z-Estado|SetHangHold true)
  (Variables|Z-Estado|SetPrereq false))
