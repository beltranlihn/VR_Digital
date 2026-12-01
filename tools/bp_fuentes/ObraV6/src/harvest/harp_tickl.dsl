(fn TickL (DT)
  (Utilities|IsValid (Variables|Z-Estado|GetHandL)
    (:"Is Valid"
      (Class|BPFluidMediumSC|HandStep (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) (Math|Vector|vector+vector (Transformation|GetWorldLocation (Variables|Z-Estado|GetHandL)) (Math|Vector|vector*vector (Transformation|GetForwardVector (Variables|Z-Estado|GetHandL)) (Variables|3-Toque|GetTipFwd)))) false DT))))
