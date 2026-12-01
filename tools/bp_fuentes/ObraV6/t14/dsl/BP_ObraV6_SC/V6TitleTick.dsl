(fn V6TitleTick ()
  ;; el titulo de la etapa sobre el velo pleno: frente a la camara (yaw de la camara, TitleDist), se revela en la fase 3 a
  ;; Trans_TituloRevelaA durante Trans_TituloDur y se va en los primeros Trans_TituloDur de la apertura (fase 4).
  ;; Orientacion y escala del plano: las de FPlaceTitle de la demo (MakeRotator 90 0 90 combinado con el yaw; 4 x 1 x 1).
  (bind _ph (Variables|Z-Estado|GetFase))
  (bind _pt (Variables|Z-Estado|GetPT))
  (bind _yaw (.yaw (Camera|GetCameraRotation (Game|GetPlayerCameraManager 0))))
  (Transformation|SetWorldLocationAndRotation (Variables|Default|GetTitle) (+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (* (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0) (Variables|A-Autor|GetTitleDist))) (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator 90.0 0.0 90.0) (Math|Rotator|MakeRotator 0.0 0.0 _yaw)))
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetTitle) "LT" (Variables|Z-Estado|GetT))
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetTitle) "Reveal" (select (== _ph 3) (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt (Variables|C-Partitura|GetTransTituloRevelaA) (+ (Variables|C-Partitura|GetTransTituloRevelaA) (Variables|C-Partitura|GetTransTituloDur)) 0.0 1.0) 2.0) 1.0))
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetTitle) "Out" (select (== _ph 4) (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _pt 0.0 (Variables|C-Partitura|GetTransTituloDur) 0.0 1.0) 2.0) 0.0))
  (Rendering|SetVisibility (Variables|Default|GetTitle) (or (== _ph 3) (and (== _ph 4) (< _pt (Variables|C-Partitura|GetTransTituloDur))))))
