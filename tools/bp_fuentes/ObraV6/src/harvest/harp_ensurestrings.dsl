(fn EnsureStrings ()
  (if (!= (Utilities|Array|Length (Variables|Z-Estado|GetStrings)) (Variables|0-Arpa|GetNumStrings))
    (CallFunction|BuildStrings)))
