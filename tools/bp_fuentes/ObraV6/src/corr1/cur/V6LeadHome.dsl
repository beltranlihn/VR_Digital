(fn V6LeadHome ()
  (bind _outactors (Actor|GetAllActorsWithTag (Variables|A-Autor|GetLeadTag)))
  (if (> (Utilities|Array|Length _outactors) 0)
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _outactors) (Math|Vector|vector+vector (Variables|Z-Estado|GetLeadHome) (Math|Vector|MakeVector 0.0 0.0 (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Transformation|GetActorLocation (Game|GetPlayerPawn 0))) (Variables|A-Autor|GetEyeRef))))) false true)))
