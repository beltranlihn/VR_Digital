(fn SayPendingNow ()
  (Utilities|IsValid (Variables|Interno|GetPendingVO)
    (:"Is Valid"
      (CallFunction|ObraSay (Variables|Interno|GetPendingVO)))))
