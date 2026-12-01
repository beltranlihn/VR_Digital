(fn AwCodaBegin ()
  (Variables|Z-Estado|SetSpinEnd (Math|Float|Max(Float) (Variables|Z-Estado|GetProgress) (Math|Float|Clamp(Float) (/ (Variables|Z-Estado|GetPhaseT) (Variables|1-Modo|GetStageTime)))))
  (if (Variables|C-Cierre|GetDismantle)
    (CallFunction|AwCodaHang)))