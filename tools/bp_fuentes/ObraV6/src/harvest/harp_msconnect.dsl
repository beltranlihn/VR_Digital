(fn MSConnect (OutH To InName)
  (bind _returnvalue (Audio|MetaSound|Builder|FindNodeInputByName (Variables|Z-Estado|GetBuilder) To InName)
    (:Succeeded
      (CallFunction|MSConnectH OutH _returnvalue))
    (:Failed
      (CallFunction|Fail InName))))
