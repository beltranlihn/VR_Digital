(fn MSNode (NS N Var)
  (bind _returnvalue (Audio|MetaSound|Builder|AddMetaSoundNodeByClassName (Variables|Z-Estado|GetBuilder) (Utilities|Struct|MakeMetaSoundClassName NS N Var) (select (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) N) "Biquad Filter") 2 1))
    (:Succeeded
      (return _returnvalue))
    (:Failed
      (CallFunction|Fail N)
      (return _returnvalue))))
