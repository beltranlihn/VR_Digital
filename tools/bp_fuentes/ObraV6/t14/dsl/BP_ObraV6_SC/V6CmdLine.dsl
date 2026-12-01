(fn V6CmdLine ()
  ;; -V6Start=N (DebugStage) · -V6Speed=N · -V6Auto (los guiones simulan al usuario) · -V6Smoke (prueba de humo: implica
  ;; -V6Auto y al ver V6 END sale del juego). Copia de ObraCmdLine (Obra) con los nombres de la V6.
  (bind _cmd (Utilities|GetCommandLine))
  (bind (_sv _sf) (Utilities|ParseParamValue _cmd "V6Speed="))
  (bind (_dv _df) (Utilities|ParseParamValue _cmd "V6Start="))
  (if _sf
    (Variables|B-Debug|SetSpeed (Utilities|String|StringToFloat _sv)))
  (if _df
    (Variables|B-Debug|SetDebugStage (Utilities|String|StringToInteger _dv)))
  (if (Utilities|ParseParam _cmd "V6Auto")
    (Variables|B-Debug|SetAuto true))
  (if (Utilities|ParseParam _cmd "V6Smoke")
    (Variables|B-Debug|SetSmoke true)
    (Variables|B-Debug|SetAuto true))
  (Development|PrintString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "V6 CONFIG: Speed=" (Utilities|String|ToString(Float) (Variables|B-Debug|GetSpeed))) " DebugStage=") (Utilities|String|ToString(Integer) (Variables|B-Debug|GetDebugStage))) " Auto=") (Utilities|String|ToString(Boolean) (Variables|B-Debug|GetAuto))) " Stub=") (Utilities|String|ToString(Boolean) (Variables|B-Debug|GetUseStub))) :bPrintToScreen false)
  (if (or (!= (Variables|B-Debug|GetSpeed) 1.0) (or (>= (Variables|B-Debug|GetDebugStage) 0) (or (Variables|B-Debug|GetAuto) (Variables|B-Debug|GetUseStub))))
    (Development|PrintString "V6 CONFIG: ATENCION - hay perillas de prueba encendidas: esto NO es un build de publico" :bPrintToScreen false)))
