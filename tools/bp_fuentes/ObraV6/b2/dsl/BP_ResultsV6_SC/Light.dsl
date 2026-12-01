(fn Light (K)
  ;; PLAN T27 Light(k): se enciende la ventana K (0 breath, 1 heartbeat, 2 focus, 3 melody) con su tic de cristal
  (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetLitTgt) K 1.0)
  (Audio|PlaySoundatLocation (Variables|C-Apuntar|GetLightSound) (Transformation|GetActorLocation)))
