;; El ojo real: la camara del jugador, si hay. (Va en su propia funcion: en el DSL una rama que termina en IsValid no vuelve
;; al flujo, y lo que sigue en la funcion que la llama no correria.)
(fn LfCam ()
  (bind cm (Game|GetPlayerCameraManager 0))
  (Utilities|IsValid cm
    (:"Is Valid"
      (Variables|Z-Estado|SetEyeL (Camera|GetCameraLocation cm))
      (Variables|Z-Estado|SetEyeF (Math|Vector|GetForwardVector (Camera|GetCameraRotation cm))))))
