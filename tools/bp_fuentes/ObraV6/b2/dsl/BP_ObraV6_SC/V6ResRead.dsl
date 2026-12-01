(fn V6ResRead ()
  ;; fase 7 (despues de StageOutro): copia los Res* del guion de la etapa K al director. Con el stub no hay datos (quedan
  ;; los de defecto: -1 / vacio = la ventana muestra "--").
  (if (not (Variables|B-Debug|GetUseStub))
    (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Z-Estado|GetK)
      (:0
        (CallFunction|V6Res0))
      (:1
        (CallFunction|V6Res1))
      (:2
        (CallFunction|V6Res2))
      (:3
        (CallFunction|V6Res3))
      (:4
        (CallFunction|V6Res4)))))
