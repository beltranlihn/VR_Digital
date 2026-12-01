(fn PadStep (P0 P1 DT Right)
  (if (== (Utilities|Array|Get(acopy) (Variables|1-Sonido|GetSndHold) (Variables|1-Sonido|GetSoundIndex)) 1)
    (CallFunction|PadHold P0 P1 DT Right)
    (else
      (for _index (range (Utilities|Array|Length (Variables|Z-Estado|GetPadC)))
        (CallFunction|PadHitOne _index P0 P1 DT Right)))))
