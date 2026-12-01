;; cuenta las notas del USUARIO (LastPluck del hang que cambio; patron de AwSense). Una nota propia apaga la frase sola del mundo.
(fn SAtNotes ()
  (Utilities|IsValid (Variables|Z-Estado|GetHang)
    (:"Is Valid"
      (bind lps (Class|BPHarpSC|GetLastPluck (Variables|Z-Estado|GetHang)))
      (for i (range (Math|Integer|Min(Integer) (Utilities|Array|Length lps) (Utilities|Array|Length (Variables|Z-Estado|GetSeenP))))
        (if (> (Utilities|Array|Get(acopy) lps i) (+ (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetSeenP) i) 0.0001))
          (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetSeenP) i (Utilities|Array|Get(acopy) lps i))
          (Variables|Z-Estado|SetNotesN (+ (Variables|Z-Estado|GetNotesN) 1))
          (Variables|Z-Estado|SetLastNoteT (Variables|Z-Estado|GetT))
          (if (and (Variables|Z-Estado|GetWorldPlays) (not (Variables|0-Contrato|GetAutoSim)))
            (Variables|Z-Estado|SetWorldPlays false)
            (CallFunction|SAtWorld)))))))
