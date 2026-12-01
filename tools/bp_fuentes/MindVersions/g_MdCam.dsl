(fn MdCam ()
  (bind cm (Game|GetPlayerCameraManager 0))
  (Utilities|IsValid cm
    (:"Is Valid"
      (Variables|Z-Estado|SetEyeL (Camera|GetCameraLocation cm))
      (Variables|Z-Estado|SetEyeF (Math|Vector|GetForwardVector (Camera|GetCameraRotation cm))))))