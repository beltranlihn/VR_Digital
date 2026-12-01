(fn V6BtnYes ()
  (bind _yaw (.yaw (Transformation|GetActorRotation (Game|GetPlayerPawn 0))))
  (Utilities|IsValid (Variables|Z-Estado|GetBtnYes)
    (:"Is Valid"
      (Transformation|SetActorLocationAndRotation (Variables|Z-Estado|GetBtnYes) (+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (+ (* (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0) (Variables|A-Autor|GetBtnDist)) (+ (* (Math|Vector|MakeVector (* -1.0 (Math|Trig|Sin(Degrees) _yaw)) (Math|Trig|Cos(Degrees) _yaw) 0.0) (* -1.0 (Variables|A-Autor|GetBtnSide))) (Math|Vector|MakeVector 0.0 0.0 (* -1.0 (Variables|A-Autor|GetBtnDown)))))) (Math|Rotator|MakeRotator 0.0 (Variables|A-Autor|GetBtnTilt) (+ _yaw 180.0)) false true)
      (Collision|SetActorEnableCollision (Variables|Z-Estado|GetBtnYes) true)
      (Class|BPShareButtonSC|Appear (Variables|Z-Estado|GetBtnYes)))))
