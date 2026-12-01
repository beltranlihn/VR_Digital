(fn AwSense ()
  (for i (range (Variables|2-Notas|GetVoices))
    (bind lp (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetLastPluck (Variables|8-Mundo|GetHarp)) i))
    (if (> lp (+ (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetSeen) i) 0.0001))
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetSeen) i lp)
      (CallFunction|AwNote :I i :Vel (Math|Float|Max(Float) (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetEnergy (Variables|8-Mundo|GetHarp)) i) 0.35))))
  (Utilities|IsValid (Variables|8-Mundo|GetVoice)
    (:"Is Valid"
      (Actor|Tick|SetActorTickEnabled :self (Variables|8-Mundo|GetVoice) :bEnabled false))))