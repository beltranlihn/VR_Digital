(fn V7EnterExit ()
  (switch int (Variables|Default|GetStep)
    (:0)
    (:1
      (Transformation|SetWorldLocation :self (Variables|Default|GetStopReturn) :NewLocation (Transformation|GetActorLocation :self (Variables|Default|GetTpPortalFinalWalk)))
      (CallFunction|HallWalk :To (Variables|Default|GetStopReturn) :Dur (Class|BPPartituraV7SC|GetPortalCaminataDur (Variables|Default|GetPartituraV7)))
      (Variables|Default|SetStepDur (Class|BPPartituraV7SC|GetBlancoFin (Variables|Default|GetPartituraV7))))
    (:2
      (CallFunction|HallTeleport :To (Variables|Default|GetStopExit))
      (CallFunction|HallLight :Lit false)
      (CallFunction|V7PortalOcultar)
      (CallFunction|HallFogSet :Lit true)
      (CallFunction|HallTiles :Count 5 :V 0.0)
      (Variables|Default|SetStepDur (Class|BPPartituraV7SC|GetBlancoSostiene (Variables|Default|GetPartituraV7))))
    (:3
      (Variables|Default|SetStepDur (Class|BPPartituraV7SC|GetSalidaPBlancoANoche (Variables|Default|GetPartituraV7))))
    (:4
      (Variables|Default|SetExitDone true)
      (Variables|Default|SetMode 0)
      (Development|PrintString "HALL: HallExit terminado (bExitDone)" :bPrintToScreen false))))
