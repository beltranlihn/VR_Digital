(fn RVPlace ()
  (bind _yaw (.yaw (Transformation|GetActorRotation (Game|GetPlayerPawn 0))))
  (bind _fwd (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0))
  (Transformation|SetActorLocationAndRotation :NewLocation (+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (+ (* _fwd (Variables|Default|GetDist)) (Math|Vector|MakeVector 0.0 0.0 (* -1.0 (Variables|Default|GetDrop))))) :NewRotation (Math|Rotator|MakeRotator 0.0 0.0 (+ _yaw 180.0)) :bSweep false :bTeleport true))
