(fn VoiceLink2 (J HP HV HC HR)
  (bind _lfrom (Variables|9-Sinte|GetLFrom))
  (bind _output (Utilities|Array|Get(acopy) _lfrom J))
  (if (>= _output 0)
    (bind _returnvalue (CallFunction|MSOut (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetHandles) _output) (Utilities|Array|Get(acopy) (Variables|9-Sinte|GetLOut) J)))
    (CallFunction|LinkTo _returnvalue J)
    (else
      (CallFunction|LinkTo (select (== _output -1) HP (select (== _output -2) HV (select (== _output -3) HC HR))) J))))
