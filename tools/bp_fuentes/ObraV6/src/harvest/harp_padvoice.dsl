(fn PadVoice (P)
  (if (Utilities|Array|IsValidIndex (Variables|4-Hang|GetPadNote) P)
    (return (Utilities|Array|Get(acopy) (Variables|4-Hang|GetPadNote) P))
    (else
      (return -1))))
