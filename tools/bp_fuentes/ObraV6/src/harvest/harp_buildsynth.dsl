(fn BuildSynth ()
  (Variables|Z-Estado|SetBuildFails 0)
  (|SetbReady false)
  (bind (_audiooutnodeinputs _returnvalue) (Audio|MetaSound|Builder|CreateSourceBuilder (EngineSubsystems|GetMetaSoundBuilderSubsystem) "HarpSynth" "Stereo" false)
    (:Succeeded
      (Variables|Z-Estado|SetBuilder _returnvalue)
      (Variables|Z-Estado|SetAudioOuts _audiooutnodeinputs)
      (CallFunction|BuildBody))
    (:Failed
      (Development|PrintString "HARP: CreateSourceBuilder failed"))))
