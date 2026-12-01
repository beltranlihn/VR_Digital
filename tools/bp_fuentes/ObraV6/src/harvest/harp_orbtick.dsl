(fn OrbTick (DT)
  (for _index (range (Utilities|Array|Length (Variables|Z-Estado|GetOrbComps)))
    (CallFunction|OrbOne _index DT)))
