(fn TickR (DT)
  (if (|GetbDebugStrum)
    (CallFunction|DebugHand DT)
    (else
      (Utilities|IsValid (Variables|Z-Estado|GetHandR)
        (:"Is Valid"
          (Class|BPFluidMediumSC|HandStep (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) (Math|Vector|vector+vector (Transformation|GetWorldLocation (Variables|Z-Estado|GetHandR)) (Math|Vector|vector*vector (Transformation|GetForwardVector (Variables|Z-Estado|GetHandR)) (Variables|3-Toque|GetTipFwd)))) true DT))))))
