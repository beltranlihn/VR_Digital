(fn DetectAll (P0 P1 DT Right Has)
  (if (== (Variables|0-Arpa|GetInstrumentType) 1)
    (CallFunction|PadStep P0 P1 DT Right)
    (elif (== (Utilities|Array|Get(acopy) (Variables|1-Sonido|GetSndHold) (Variables|1-Sonido|GetSoundIndex)) 1)
      (CallFunction|HoldStep3 P0 P1 DT Right)
      (else
        (CallFunction|DetectStrum P0 P1 DT Right Has)))))
