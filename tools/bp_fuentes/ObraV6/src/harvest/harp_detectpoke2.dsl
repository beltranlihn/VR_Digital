(fn DetectPoke2 (P0 P1 DT Right Has)
  (if (and (!= (Variables|0-Arpa|GetInstrumentType) 1) (!= (Utilities|Array|Get(acopy) (Variables|1-Sonido|GetSndHold) (Variables|1-Sonido|GetSoundIndex)) 1))
    (CallFunction|DetectPoke P0 P1 DT Right Has)))
