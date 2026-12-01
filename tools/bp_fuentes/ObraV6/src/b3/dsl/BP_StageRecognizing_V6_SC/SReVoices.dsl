;; GUION §6 R5-R7: V6_22 con el primer pulso de la practica; V6_23 a Recog_Poema1A; V6_24 en la vuelta (OrbitAtBeat) y al menos
;; Recog_Poema2Min despues de V6_23
(fn SReVoices ()
  (Utilities|IsValid (Variables|Z-Estado|GetHM)
    (:"Is Valid"
      (bind bc (Class|BPHeartManagerSC|GetBeatCount (Variables|Z-Estado|GetHM)))
      (if (and (not (Variables|Z-Estado|GetSaid22)) (and (>= bc 1) (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT))))
        (Variables|Z-Estado|SetSaid22 true)
        (CallFunction|SReSay :Clip (Variables|A-Autor|GetVo22)))
      (if (and (not (Variables|Z-Estado|GetSaid23)) (and (>= (Variables|Z-Estado|GetT) (+ (Variables|Z-Estado|GetBeginT) (Variables|C-Partitura|GetRecogPoema1A))) (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT))))
        (Variables|Z-Estado|SetSaid23 true)
        (Variables|Z-Estado|SetSaid23At (Variables|Z-Estado|GetT))
        (CallFunction|SReSay :Clip (Variables|A-Autor|GetVo23)))
      (if (and (Variables|Z-Estado|GetSaid23) (and (not (Variables|Z-Estado|GetSaid24)) (and (>= bc (Class|BPHeartManagerSC|GetOrbitatBeat (Variables|Z-Estado|GetHM))) (and (>= (Variables|Z-Estado|GetT) (+ (Variables|Z-Estado|GetSaid23At) (Variables|C-Partitura|GetRecogPoema2Min))) (>= (Variables|Z-Estado|GetT) (Variables|Z-Estado|GetVoEndT))))))
        (Variables|Z-Estado|SetSaid24 true)
        (CallFunction|SReSay :Clip (Variables|A-Autor|GetVo24))))))
