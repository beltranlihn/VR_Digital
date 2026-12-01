;; (FOCO) el murmullo grave: volumen = StirVol x (1 - Focus) durante la practica.
;; VERIFICAR NODO: Class|AudioComponent|SetVolumeMultiplier (no aparece en las fuentes que compilaron; alternativa:
;; AdjustVolume o FadeIn/FadeOut por cirugia con declaring_class AudioComponent, como StageHushOne de BP_BreathStage_SC).
(fn LfSound ()
  (Utilities|IsValid (Variables|Z-Foco|GetStirComp)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (Variables|Z-Foco|GetStirComp) :VolumeMultiplier (Math|Float|Max(Float) (* (Variables|F-Foco|GetStirVol) (* (- 1.0 (Variables|Z-Foco|GetFocus)) (select (and (Variables|Z-Foco|GetBegun) (== (Variables|Z-Estado|GetPhase) 1)) 1.0 0.0))) 0.001)))))
