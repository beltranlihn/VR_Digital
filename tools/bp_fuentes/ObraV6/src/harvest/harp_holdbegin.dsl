(fn HoldBegin (I Right Z)
  (if (>= I 0)
    (Audio|Parameter|SetFloatParameter (Variables|Default|GetSynth) (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetCutN) I) (Variables|1-Sonido|GetPadCutBase))
    (if Right
      (Variables|Z-Estado|SetHoldZ0R Z)
      (Variables|Z-Estado|SetHoldSparkR (Variables|Z-Estado|GetLastSpark))
      (else
        (Variables|Z-Estado|SetHoldZ0L Z)
        (Variables|Z-Estado|SetHoldSparkL (Variables|Z-Estado|GetLastSpark))))))
