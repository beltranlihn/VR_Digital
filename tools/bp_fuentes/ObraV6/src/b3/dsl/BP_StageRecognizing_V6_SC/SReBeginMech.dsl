;; (T22b) GUION §6 R4: se va el panel (el aro al mar) y el latido se pausa; StageIntro del manager (la esfera sube en su
;; EntryTime); RiseWait despues, StageBegin otra vez (vuelve el latido, BeatCount 0). Como HeartTick de la demo (fases 4-5).
(fn SReBeginMech ()
  (Variables|Z-Estado|SetRiseAt (Variables|Z-Estado|GetT))
  (Variables|Z-Estado|SetBeginT (Variables|Z-Estado|GetT))
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (Class|BPHeartManagerSC|StageIntro (Variables|Z-Estado|GetHM)))))
