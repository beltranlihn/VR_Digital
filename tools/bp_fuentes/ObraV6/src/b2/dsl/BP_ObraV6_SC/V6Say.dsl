(fn V6Say (Clip)
  ;; (B2) ademas guarda VoStartT: las marcas de V6_63 (Res_Voz63_Cues) se cuentan desde el arranque de la voz.
  (Variables|Z-Estado|SetVoStartT (Variables|Z-Estado|GetT))
  (Variables|Z-Estado|SetVoEndT (Variables|Z-Estado|GetT))
  (Variables|Z-Estado|SetSaid true)
  (Utilities|IsValid Clip
    (:"Is Valid"
      (Variables|Z-Estado|SetVoEndT (+ (Variables|Z-Estado|GetT) (Class|SoundBase|GetDuration Clip)))
      (CallFunction|V6SayAlma :Clip Clip))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - voz vacia" :bPrintToScreen false))))
