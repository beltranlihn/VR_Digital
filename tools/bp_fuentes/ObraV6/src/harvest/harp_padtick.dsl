(fn PadTick (DT)
  (if (== (Variables|0-Arpa|GetInstrumentType) 1)
    (CallFunction|PadTickOn DT)))
