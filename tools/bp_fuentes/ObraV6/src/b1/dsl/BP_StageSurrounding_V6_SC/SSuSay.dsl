(fn SSuSay (Clip)
  ;; voz de instruccion o intermedia, por Alma (SayClip). VoEndT = T + duracion del clip.
  (Variables|Z-Estado|SetVoEndT (Variables|Z-Estado|GetT))
  (Variables|Z-Estado|SetSaid true)
  (Utilities|IsValid Clip
    (:"Is Valid"
      (Variables|Z-Estado|SetVoEndT (+ (Variables|Z-Estado|GetT) (Class|SoundBase|GetDuration Clip)))
      (CallFunction|SSuSayAlma :Clip Clip))
    (:"Is Not Valid"
      (Development|PrintString "V6 StageSurrounding: ATENCION - voz vacia" :bPrintToScreen false))))
