(fn DebugRecord ()
  (if (|GetbRecordWav)
    (bind _returnvalue (CallFunction|MSNode (Utilities|Name|MakeLiteralName "UE") (Utilities|Name|MakeLiteralName "WaveWriter") (Utilities|Name|MakeLiteralName "Audio")))
    (CallFunction|MSConnect (Variables|Z-Estado|GetSumL) _returnvalue (Utilities|Name|MakeLiteralName "In"))))
