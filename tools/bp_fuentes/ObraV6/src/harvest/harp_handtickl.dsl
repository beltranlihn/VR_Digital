(fn HandTickL (DT)
  (Utilities|IsValid (Variables|Z-Estado|GetQCtrlL)
    (:"Is Valid"
      (Class|BPFluidMediumSC|HandStep (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) (Math|Transform|TransformLocation (Transformation|GetActorTransform (Variables|Z-Estado|GetQCtrlL)) (Math|Vector|MakeVector (- (.x (Variables|3-Toque|GetHeadLocal))) (.y (Variables|3-Toque|GetHeadLocal)) (.z (Variables|3-Toque|GetHeadLocal))))) false DT))
    (:"Is Not Valid"
      (CallFunction|TickL DT))))
