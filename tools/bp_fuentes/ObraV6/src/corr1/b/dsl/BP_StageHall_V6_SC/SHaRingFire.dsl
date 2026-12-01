(fn SHaRingFire ()
  (if (or (Variables|Z-Estado|GetRingNear) (>= (Class|BPHallDirectorSC|GetStep (Variables|Z-Estado|GetHD)) (Variables|A-Autor|GetRingForce)))
    (Variables|Z-Estado|SetRingDone true)
    (CallFunction|SHaRingGo)))
