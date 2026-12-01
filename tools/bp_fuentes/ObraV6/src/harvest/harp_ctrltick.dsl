(fn CtrlTick ()
  (Utilities|IsValid (Variables|Z-Estado|GetHandR)
    (:"Is Valid"
      (CallFunction|CtrlEnsure false)
      (CallFunction|CtrlEnsure true)
      (if (not (|GetbHandsHidden))
        (CallFunction|ConcealHands)))))
