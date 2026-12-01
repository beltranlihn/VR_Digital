(fn SReBeginMech ()
  ;; StageIntro (la esfera brota: ScapeGo(1) + SensorTint) y StageBegin (TourWake: el latido arranca con la mano en el pecho)
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (Class|BPHeartManagerSC|StageIntro (Variables|Z-Estado|GetHM))
      (Class|BPHeartManagerSC|StageBegin (Variables|Z-Estado|GetHM)))))
