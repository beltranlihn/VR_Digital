(fn V6SoulKeep ()
  ;; KEEP: Soul.KeepTo(camara): va al pecho y se disuelve con pulso haptico (Comp_Guarda). VERIFICAR la firma y el tipo del
  ;; parametro (aca: el PlayerCameraManager, que es un actor).
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|KeepTo :self (Variables|Z-Estado|GetSoul) :Camera (Game|GetPlayerCameraManager 0)))))
