(fn V6ResHover ()
  ;; el laser sobre el panel, el alma o el dibujo -> Results.HoverAt (elige el elemento mas cercano al punto del laser) ->
  ;; HoverId; se cuentan los seis vistos (Seen) para salir antes de la exploracion.
  (Utilities|IsValid (Variables|Z-Estado|GetRig)
    (:"Is Valid"
      (Utilities|IsValid (Variables|Z-Estado|GetResults)
      (:"Is Valid"
        (Class|BPResultsV6SC|HoverAt :self (Variables|Z-Estado|GetResults) :Loc (Class|BPSeqRigSC|GetBeamHitLoc (Variables|Z-Estado|GetRig)) :bHit (and (Class|BPSeqRigSC|GetBeamHit (Variables|Z-Estado|GetRig)) (== (Class|BPSeqRigSC|GetBeamHitActor (Variables|Z-Estado|GetRig)) (Variables|Z-Estado|GetResults))))
        (bind _h (Class|BPResultsV6SC|GetHoverId (Variables|Z-Estado|GetResults)))
        (if (and (>= _h 0) (not (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetSeen) (Math|Integer|Max(Integer) _h 0))))
          (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetSeen) _h true)
          (Variables|Z-Estado|SetSeenN (+ (Variables|Z-Estado|GetSeenN) 1))
          (if (and (>= (Variables|Z-Estado|GetSeenN) 6) (< (Variables|Z-Estado|GetAllSeenAt) 0.0))
            (Variables|Z-Estado|SetAllSeenAt (Variables|Z-Estado|GetPT)))))))))
