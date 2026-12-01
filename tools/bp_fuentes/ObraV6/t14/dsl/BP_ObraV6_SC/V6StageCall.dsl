(fn V6StageCall ()
  ;; StageCall(Verbo) del plan: Verb 0 Prepare(bRight, bAuto) · 1 Intro · 2 Begin · 3 RequestEnd · 4 Outro. Quien llama pone
  ;; Verb antes. Con bUseStub va al guion de prueba; si no, un switch por K y el guion de esa etapa por clase.
  (Development|PrintString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "V6 STAGE verbo " (Utilities|String|ToString(Integer) (Variables|Z-Estado|GetVerb))) " K=") (Utilities|String|ToString(Integer) (Variables|Z-Estado|GetK))) :bPrintToScreen false)
  (if (Variables|B-Debug|GetUseStub)
    (CallFunction|V6StubCall)
    (else
      (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetK)
        (:0
          (CallFunction|V6Call0))
        (:1
          (CallFunction|V6Call1))
        (:2
          (CallFunction|V6Call2))
        (:3
          (CallFunction|V6Call3))
        (:4
          (CallFunction|V6Call4))))))
