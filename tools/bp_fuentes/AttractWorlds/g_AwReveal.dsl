(fn AwReveal (Dt)
  (for i (range (Variables|2-Notas|GetVoices))
    (bind tg (select (>= (Variables|Z-Estado|GetPhase) 2) 1.0 (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetShown) i)))
    (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetRv) i (+ (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetRv) i) (* (- tg (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetRv) i)) (Math|Float|Clamp(Float) (/ Dt (Variables|A-Trama|GetRevTau))))))))