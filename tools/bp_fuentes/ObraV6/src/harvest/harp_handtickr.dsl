(fn HandTickR (DT)
  (if (|GetbDebugStrum)
    (CallFunction|TickR DT)
    (else
      (Utilities|IsValid (Variables|Z-Estado|GetQCtrlR)
        (:"Is Valid"
          (Class|BPFluidMediumSC|HandStep (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) (Math|Transform|TransformLocation (Transformation|GetActorTransform (Variables|Z-Estado|GetQCtrlR)) (Variables|3-Toque|GetHeadLocal))) true DT))
        (:"Is Not Valid"
          (CallFunction|TickR DT))))))
