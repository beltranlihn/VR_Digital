(fn MSOut (Node OutName)
  (bind _returnvalue (Audio|MetaSound|Builder|FindNodeOutputByName (Variables|Z-Estado|GetBuilder) Node OutName)
    (:Succeeded
      (return _returnvalue))
    (:Failed
      (CallFunction|Fail OutName)
      (return _returnvalue))))
