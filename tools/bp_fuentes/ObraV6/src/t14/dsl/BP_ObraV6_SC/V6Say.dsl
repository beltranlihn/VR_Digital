(fn V6Say (Clip)
  ;; las voces del director (bienvenida, cierre, invitacion). VoEndT = T + duracion del clip (la voz es lo unico que marca su
  ;; duracion). Sin clip: no espera nada y avisa.
  (Variables|Z-Estado|SetVoEndT (Variables|Z-Estado|GetT))
  (Variables|Z-Estado|SetSaid true)
  (Utilities|IsValid Clip
    (:"Is Valid"
      (Variables|Z-Estado|SetVoEndT (+ (Variables|Z-Estado|GetT) (Class|SoundBase|GetDuration Clip)))
      (CallFunction|V6SayAlma :Clip Clip))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - voz vacia" :bPrintToScreen false))))
