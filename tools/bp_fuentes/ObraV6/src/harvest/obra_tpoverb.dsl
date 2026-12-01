(fn TPOverB (K)
  (bind _outactors (Actor|GetAllActorsWithTag (Utilities|Array|Get(acopy) (Variables|Etapas|GetTpSide) K)))
  (bind _outactors_1 (Actor|GetAllActorsWithTag "ObraAlmaB"))
  (if (> (Utilities|Array|Length _outactors) 0)
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _outactors_1) (Math|Vector|vector+vector (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _outactors)) (Math|Vector|MakeVector 0.0 0.0 (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Utilities|Array|Get(acopy) (Variables|Etapas|GetStartLoc) K)) 120.0)))) false true)
    (Transformation|SetActorScale3D (Utilities|Array|Get(acopy) _outactors_1) (Transformation|GetActorScale3D (Utilities|Array|Get(acopy) _outactors)))
    (else
      (Transformation|SetActorScale3D (Utilities|Array|Get(acopy) _outactors_1) (Math|Vector|MakeVector 1.0 1.0 1.0)))))
