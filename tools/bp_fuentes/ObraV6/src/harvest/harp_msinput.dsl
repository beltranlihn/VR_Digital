(fn MSInput (Nm Trig Def)
  (bind _returnvalue (Audio|MetaSound|Builder|CreateMetaSoundFloatLiteral (EngineSubsystems|GetMetaSoundBuilderSubsystem) Def))
  (bind _returnvalue_1 (Audio|MetaSound|Builder|AddGraphInputNode (Variables|Z-Estado|GetBuilder) Nm (select Trig (Utilities|Name|MakeLiteralName "Trigger") (Utilities|Name|MakeLiteralName "Float")) (select Trig (Utilities|Struct|MakeMetaSoundLiteral) _returnvalue))
    (:Succeeded
      (return _returnvalue_1))
    (:Failed
      (CallFunction|Fail Nm)
      (return _returnvalue_1))))
