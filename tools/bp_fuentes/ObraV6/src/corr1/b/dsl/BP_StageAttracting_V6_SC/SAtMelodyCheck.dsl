;; La melodia llego cuando cada nota guardada sono al menos una vez en la coda (AwHit escribe EvLast con el reloj del mundo, y
;; cada eco trae su cometa de vuelta RailBack s antes: cuando la ultima nota suena, su cometa ya llego). Sin notas: enseguida.
(fn SAtMelodyCheck ()
  (bind n (Class|BPAttractWorldSC|GetEvCount (Variables|Z-Estado|GetAW)))
  (bind ev (Class|BPAttractWorldSC|GetEvLast (Variables|Z-Estado|GetAW)))
  (Variables|Z-Estado|SetMelHits 0)
  (for e (range n)
    (if (>= (Utilities|Array|Get(acopy) ev e) (Variables|Z-Estado|GetClock0))
      (Variables|Z-Estado|SetMelHits (+ (Variables|Z-Estado|GetMelHits) 1))))
  (if (>= (Variables|Z-Estado|GetMelHits) n)
    (Variables|Z-Estado|SetMelodyIn true)
    (Variables|Z-Estado|SetMelodyAt (Variables|Z-Estado|GetCodaT))
    (Development|PrintString (Utilities|String|Append "V6 StageAttracting: llego la melodia (notas: " (Utilities|String|Append (Utilities|String|ToString(Integer) n) ")")) :bPrintToScreen false)))
