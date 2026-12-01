(fn AwAgeU (I)
  (bind n (Variables|2-Notas|GetVoices))
  (return (select (< I n) (Math|Float|Min(Float) (- (Variables|Z-Estado|GetClock) (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetLastU) (Math|Integer|Min(Integer) I (- n 1)))) 8.0) 8.0)))