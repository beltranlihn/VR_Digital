(fn PadIndex (P Held)
  (bind _returnvalue (CallFunction|PadNear Held P (Variables|4-Hang|GetPadKeep)))
  (if _returnvalue
    (return Held)
    (else
      (for _index (range (Utilities|Array|Length (Variables|Z-Estado|GetPadC)))
        (bind _returnvalue_1 (CallFunction|PadNear _index P 0.0))
        (if _returnvalue_1
          (return _index)))
      (return -1))))
