(fn AwFl (I)
  (bind n (Variables|2-Notas|GetVoices))
  (return (select (< I n) (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetFlash) (Math|Integer|Min(Integer) I (- n 1))) 0.0)))