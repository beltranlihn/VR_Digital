;; (CONTRATO) el pedido de cierre: si no habia empezado, empieza; las que faltan llegan solas (LfStill, fase 2). Siempre
;; termina en bStageDone.
(fn StageRequestEnd ()
  (Variables|Z-Foco|SetBegun true)
  (Variables|Z-Foco|SetEndAsk true))
