(fn LinkTo (O J)
  (bind _lto (Variables|9-Sinte|GetLTo))
  (bind _output (Utilities|Array|Get(acopy) _lto J))
  (if (>= _output 0)
    (CallFunction|MSConnect O (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetHandles) _output) (Utilities|Array|Get(acopy) (Variables|9-Sinte|GetLIn) J))
    (elif (== _output -10)
      (Variables|Z-Estado|SetVoiceL O)
      (else
        (Variables|Z-Estado|SetVoiceR O)))))
