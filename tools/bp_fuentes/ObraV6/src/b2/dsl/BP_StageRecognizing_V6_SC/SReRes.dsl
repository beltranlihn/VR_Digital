(fn SReRes ()
  ;; HEART: latidos sentidos = pulsos x BeatDiv (ResHeart de la demo)
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (Variables|Y-Resultados|SetResBeats (* (Class|BPHeartManagerSC|GetBeatCount (Variables|Z-Estado|GetHM)) (Class|BPHeartManagerSC|GetBeatDiv (Variables|Z-Estado|GetHM)))))))
