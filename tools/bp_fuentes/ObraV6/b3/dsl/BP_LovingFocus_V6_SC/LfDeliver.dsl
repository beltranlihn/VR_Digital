;; La amebita I entrega energia a ritmo Rate (1/s): baja MEnergy y lanza un paquete cada vez que cruza un 1/Packets. Vacia y
;; con todos sus paquetes lanzados: LfDone. Lo entregado a medias ya llego (no hay que terminarla).
(fn LfDeliver (I Dt Rate)
  (bind np (Math|Integer|Max(Integer) (Variables|3-Mirada|GetPackets) 1))
  (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetMEnergy) I (Math|Float|Max(Float) (- (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMEnergy) I) (* Dt Rate)) 0.0))
  (bind k (Math|Float|Round (- (* (- 1.0 (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMEnergy) I)) (Math|Conversions|ToFloat(Integer) np)) 0.499)))
  (if (< (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMLaunched) I) k)
    (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetMLaunched) I (+ (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMLaunched) I) 1))
    (CallFunction|LfLaunch :I I)
    (if (and (== (Variables|1-Modo|GetMode) 0) (< (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMWTaken) I) 0.0))
      (CallFunction|LfTake :I I)))
  (if (and (<= (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMEnergy) I) 0.0) (>= (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMLaunched) I) np))
    (CallFunction|LfDone :I I)))
