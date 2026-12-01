(fn V6DustTick (Dt)
  ;; el polvo de viaje: pegado a la camara y orientado con su yaw; Amount sigue a DustTgt (0 / 1) en Final_Anticipo + algo:
  ;; sube con la partida (fase 11) y ralea al llegar al Hall (fase 12) en Trans_VeloAbre. Parametros de M_V6TravelDust_SC:
  ;; Amount, Fwd (direccion de viaje), Speed (cm/s).
  (Variables|Z-Estado|SetDustA (Math|Interpolation|FInterptoConstant (Variables|Z-Estado|GetDustA) (Variables|Z-Estado|GetDustTgt) Dt (/ 1.0 (Math|Float|Max(Float) (Variables|C-Partitura|GetTransVeloAbre) 0.05))))
  (bind _yaw (.yaw (Camera|GetCameraRotation (Game|GetPlayerCameraManager 0))))
  (bind _d (Variables|Default|GetDust))
  (Transformation|SetWorldLocation _d (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)))
  (Rendering|Material|SetScalarParameterValueonMaterials _d "Amount" (Variables|Z-Estado|GetDustA))
  (Rendering|Material|SetVectorParameterValueonMaterials _d "Fwd" (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0))
  (Rendering|Material|SetScalarParameterValueonMaterials _d "Speed" (Variables|A-Autor|GetDustSpeed))
  (Rendering|SetVisibility _d (> (Variables|Z-Estado|GetDustA) 0.001)))
