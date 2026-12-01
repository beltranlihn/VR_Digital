;; bRingNear = la elegida esta a <= RingNear cm del TP hall_soul_present (sin TP: false, y manda RingForce).
(fn SHaRingNear ()
  (bind ss (Class|BPHallDirectorSC|GetSouls (Variables|Z-Estado|GetHD)))
  (bind i (Class|BPHallDirectorSC|GetChosenSoul (Variables|Z-Estado|GetHD)))
  (bind tps (Actor|GetAllActorswithTag "hall_soul_present"))
  (Variables|Z-Estado|SetRingNear false)
  (if (> (Utilities|Array|Length tps) 0)
    (Variables|Z-Estado|SetRingNear (<= (Math|Vector|Distance(Vector) (Transformation|GetActorLocation (Utilities|Array|Get(acopy) ss i)) (Transformation|GetActorLocation (Utilities|Array|Get(acopy) tps 0))) (Variables|A-Autor|GetRingNearCm)))))
