(fn V6BtnNo ()
  (bind _yaw (.yaw (Transformation|GetActorRotation (Game|GetPlayerPawn 0))))
  (Utilities|IsValid (Variables|Z-Estado|GetBtnNo)
    (:"Is Valid"
      (Transformation|SetActorLocationAndRotation (Variables|Z-Estado|GetBtnNo) (+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (+ (* (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0) (Variables|A-Autor|GetBtnDist)) (+ (* (Math|Vector|MakeVector (* -1.0 (Math|Trig|Sin(Degrees) _yaw)) (Math|Trig|Cos(Degrees) _yaw) 0.0) (* 1.0 (Variables|A-Autor|GetBtnSide))) (Math|Vector|MakeVector 0.0 0.0 (* -1.0 (Variables|A-Autor|GetBtnDown)))))) (Math|Rotator|MakeRotator 0.0 (Variables|A-Autor|GetBtnTilt) (+ _yaw 180.0)) false true)
      (Collision|SetActorEnableCollision (Variables|Z-Estado|GetBtnNo) true)
      (Class|BPShareButtonSC|Appear (Variables|Z-Estado|GetBtnNo))
      (Rendering|Material|SetMaterial (Class|BPShareButtonSC|GetPlate (Variables|Z-Estado|GetBtnNo)) 1 (Variables|A-Autor|GetKeepMI))
      (Development|PrintString "V6: aparecen SHARE y KEEP" :bPrintToScreen false))))
