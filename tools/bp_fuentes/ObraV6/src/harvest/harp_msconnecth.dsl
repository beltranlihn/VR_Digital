(fn MSConnectH (OutH InH)
  (Audio|MetaSound|Builder|ConnectNodes (Variables|Z-Estado|GetBuilder) OutH InH
    (:Failed
      (CallFunction|Fail (Utilities|Name|MakeLiteralName "connect")))))
