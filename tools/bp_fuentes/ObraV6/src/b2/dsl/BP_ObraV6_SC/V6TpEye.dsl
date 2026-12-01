(fn V6TpEye ()
  ;; V6SoulRestTP y V6SketchTP (persistente, a la altura de ojos de StopCard) se corrigen UNA vez con la altura real de la cabeza
  (if (not (Variables|Z-Estado|GetTpEyed))
    (Variables|Z-Estado|SetTpEyed true)
    (bind _dz (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Transformation|GetActorLocation (Game|GetPlayerPawn 0))) (Variables|A-Autor|GetEyeRef))))
    (for _a (Actor|GetAllActorswithTag (Variables|A-Autor|GetSoulRestTag))
      (Transformation|SetActorLocation _a (+ (Transformation|GetActorLocation _a) (Math|Vector|MakeVector 0.0 0.0 _dz)) false true))
    (for _b (Actor|GetAllActorswithTag (Variables|A-Autor|GetSketchTag))
      (Transformation|SetActorLocation _b (+ (Transformation|GetActorLocation _b) (Math|Vector|MakeVector 0.0 0.0 _dz)) false true))))
