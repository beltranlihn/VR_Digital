(fn SAtRes ()
  ;; MELODY: las notas guardadas por el mundo (EvV voz, EvPh fase del bucle, EvVel fuerza), solo las EvCount validas
  (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (Utilities|Array|Clear (Variables|Y-Resultados|GetResNotesV))
      (Utilities|Array|Clear (Variables|Y-Resultados|GetResNotesPh))
      (Utilities|Array|Clear (Variables|Y-Resultados|GetResNotesVel))
      (for _i (range (Class|BPAttractWorldSC|GetEvCount (Variables|Z-Estado|GetAW)))
        (Utilities|Array|Add (Variables|Y-Resultados|GetResNotesV) (Utilities|Array|Get(acopy) (Class|BPAttractWorldSC|GetEvV (Variables|Z-Estado|GetAW)) _i))
        (Utilities|Array|Add (Variables|Y-Resultados|GetResNotesPh) (Utilities|Array|Get(acopy) (Class|BPAttractWorldSC|GetEvPh (Variables|Z-Estado|GetAW)) _i))
        (Utilities|Array|Add (Variables|Y-Resultados|GetResNotesVel) (Utilities|Array|Get(acopy) (Class|BPAttractWorldSC|GetEvVel (Variables|Z-Estado|GetAW)) _i))))))
