(fn V6SoulKeep ()
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|KeepTo (Variables|Z-Estado|GetSoul) (Game|GetPlayerCameraManager 0)))))
