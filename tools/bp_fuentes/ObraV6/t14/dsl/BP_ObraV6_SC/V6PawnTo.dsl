(fn V6PawnTo ()
  ;; reubica al usuario (sentado) en el TP con tag v6_start de la celda, bajo el velo, y recentra el visor.
  (bind _tps (Actor|GetAllActorswithTag (Variables|A-Autor|GetStartTag)))
  (if (> (Utilities|Array|Length _tps) 0)
    (Variables|Z-Estado|SetStartLoc (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _tps 0)))
    (Variables|Z-Estado|SetStartYaw (.yaw (Transformation|GetActorRotation (Utilities|Array|Get(acopy) _tps 0))))
    (Transformation|SetActorLocationAndRotation (Game|GetPlayerPawn 0) (Variables|Z-Estado|GetStartLoc) (Math|Rotator|MakeRotator 0.0 0.0 (Variables|Z-Estado|GetStartYaw)) false true)
    (CallFunction|V6Recenter)
    (Development|PrintString "V6: el usuario en v6_start" :bPrintToScreen false)
    (else
      (Development|PrintString "V6: ATENCION - la celda no tiene un TP con tag v6_start" :bPrintToScreen false))))
