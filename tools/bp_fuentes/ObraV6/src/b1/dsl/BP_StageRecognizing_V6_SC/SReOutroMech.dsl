(fn SReOutroMech ()
  ;; StageOutro del manager: TourSleep, la esfera se hunde y SensorRelease (UserTool.Release)
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (Class|BPHeartManagerSC|StageOutro (Variables|Z-Estado|GetHM)))))
