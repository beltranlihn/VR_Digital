(fn MSSet (To InName Val)
  (bind _returnvalue (Audio|MetaSound|Builder|CreateMetaSoundFloatLiteral (EngineSubsystems|GetMetaSoundBuilderSubsystem) Val))
  (bind _returnvalue_1 (Audio|MetaSound|Builder|FindNodeInputByName (Variables|Z-Estado|GetBuilder) To InName)
    (:Succeeded
      (Audio|MetaSound|Builder|SetNodeInputDefault (Variables|Z-Estado|GetBuilder) _returnvalue_1 _returnvalue
        (:Failed
          (CallFunction|Fail InName))))
    (:Failed
      (CallFunction|Fail InName))))
