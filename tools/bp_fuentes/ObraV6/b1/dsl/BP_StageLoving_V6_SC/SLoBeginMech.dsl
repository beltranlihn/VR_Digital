(fn SLoBeginMech ()
  ;; suelta la retencion: la etapa arranca en el cuadro siguiente (Clock >= StartDelay)
  (Utilities|IsValid (Variables|Z-Estado|GetMD)
    (:"Is Valid"
      (if (== (Class|BPMindDirectorSC|GetPhase (Variables|Z-Estado|GetMD)) 0)
        (Class|BPMindDirectorSC|SetStartDelay :self (Variables|Z-Estado|GetMD) :StartDelay (Class|BPMindDirectorSC|GetClock (Variables|Z-Estado|GetMD)))))))
