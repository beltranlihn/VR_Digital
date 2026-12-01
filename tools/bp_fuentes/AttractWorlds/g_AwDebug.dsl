(fn AwDebug ()
  (if (and (and (Variables|2-Notas|GetDebugNotes) (== (Variables|Z-Estado|GetPhase) 1)) (>= (Variables|Z-Estado|GetClock) (Variables|Z-Estado|GetNextDebug)))
    (Class|BPHarpSC|Pluck :self (Variables|8-Mundo|GetHarp) :I (Math|Random|RandomIntegerinRange :Min 0 :Max (- (Variables|2-Notas|GetVoices) 1)) :Speed (* (Variables|2-Notas|GetDebugSpeed) (Math|Random|RandomFloatinRange :Min 0.4 :Max 1.0)) :Right true)
    (Variables|Z-Estado|SetNextDebug (+ (Variables|Z-Estado|GetClock) (* (Variables|2-Notas|GetDebugEvery) (Math|Random|RandomFloatinRange :Min 0.5 :Max 1.5))))))