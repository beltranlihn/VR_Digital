(fn V6EndShow ()
  ;; el texto final frente a la camara (como el titulo, a EndTextDist). VERIFICAR: MI_V6Text_Headset_SC (rectangulo
  ;; f_headset del atlas T_V6Texts, material de texto de T13 con bDisableDepthTest para quedar sobre el velo).
  (bind _yaw (.yaw (Camera|GetCameraRotation (Game|GetPlayerCameraManager 0))))
  (Transformation|SetWorldLocationAndRotation (Variables|Default|GetEndText) (+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (* (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0) (Variables|A-Autor|GetEndTextDist))) (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator 90.0 0.0 90.0) (Math|Rotator|MakeRotator 0.0 0.0 _yaw))))
