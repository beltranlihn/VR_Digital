(fn V6AlmaRes ()
  ;; Alma en resultados: AlmaResDeg (-45 = izquierda) desde el frente del usuario, a AlmaResDist, a la altura de los ojos,
  ;; escala AlmaResScl (V6AlmaTick la lleva). Usa el TP ObraAlmaA del persistente.
  (bind _yaw (+ (.yaw (Transformation|GetActorRotation (Game|GetPlayerPawn 0))) (Variables|A-Autor|GetAlmaResDeg)))
  (bind _ta (Actor|GetAllActorswithTag (Variables|A-Autor|GetAlmaTagA)))
  (if (> (Utilities|Array|Length _ta) 0)
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _ta 0) (+ (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)) (* (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) _yaw) (Math|Trig|Sin(Degrees) _yaw) 0.0) (Variables|A-Autor|GetAlmaResDist))) false true)
    (Variables|Z-Estado|SetAlmaScl (Variables|A-Autor|GetAlmaResScl))
    (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (Class|BPAlmaSC|AppearAt (Variables|Z-Estado|GetAlma) :PointTag (Variables|A-Autor|GetAlmaTagA))))))
