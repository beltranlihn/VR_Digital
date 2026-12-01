;; (CONTRATO) la practica: las amebitas empiezan a llegar con foco; el murmullo se crea una vez (en bucle, VERIFICAR que
;; SFX_V6_FocusStir este marcado como Looping)
(fn StageBegin ()
  (Variables|Z-Foco|SetBegun true)
  (Variables|Z-Estado|SetPhaseT 0.0)
  (Variables|Z-Foco|SetFocusSec 0.0)
  (Variables|Z-Foco|SetFocusTotal 0.0)
  (Utilities|IsValid (Variables|Z-Foco|GetStirComp)
    (:"Is Not Valid"
      (Variables|Z-Foco|SetStirComp (Audio|SpawnSound2D :Sound (Variables|F-Foco|GetStirSound) :VolumeMultiplier 0.001 :PitchMultiplier 1.0 :bAutoDestroy false)))))
