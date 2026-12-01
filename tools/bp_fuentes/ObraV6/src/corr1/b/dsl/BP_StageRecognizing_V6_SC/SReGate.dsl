;; Al cambiar de fase del guion (Ph) se deshace lo forzado: la practica vuelve a pedir la mano real.
(fn SReGate ()
  (CallFunction|SReGatePh)
  (CallFunction|SReGateStep :Dt (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05)))
