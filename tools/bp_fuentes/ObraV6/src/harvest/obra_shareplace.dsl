(fn SharePlace ()
  (bind _outactors (Actor|GetAllActorsOfClass "/Game/SoulCharger/Shared/Results/Blueprints/BP_ShareButton_SC.BP_ShareButton_SC_C"))
  (for _array_element _outactors
    (Transformation|SetActorLocation _array_element (Math|Vector|vector+vector (Transformation|GetActorLocation _array_element) (Math|Vector|MakeVector 0.0 0.0 (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Transformation|GetActorLocation (Game|GetPlayerPawn 0))) 120.0)))) false true)
    (Collision|SetActorEnableCollision _array_element true))
  (Development|PrintString "OBRA: SHARE - botones en su puesto" false))
