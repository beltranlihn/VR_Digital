(fn SAtWorld ()
  ;; el mundo toca (o deja de tocar) su frase sola
  (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (Class|BPAttractWorldSC|SetDebugNotes :self (Variables|Z-Estado|GetAW) :bDebugNotes (Variables|Z-Estado|GetWorldPlays)))))
