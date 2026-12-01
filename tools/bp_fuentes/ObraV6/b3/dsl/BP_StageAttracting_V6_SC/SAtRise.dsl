(fn SAtRise (Dt)
  (if (Variables|Z-Estado|GetRising)
    (Variables|Z-Estado|SetHangK (Math|Float|Min(Float) (+ (Variables|Z-Estado|GetHangK) (/ Dt (Math|Float|Max(Float) (Variables|C-Partitura|GetAttrHangSube) 0.1))) 1.0))
    (if (>= (Variables|Z-Estado|GetHangK) 1.0)
      (Variables|Z-Estado|SetRising false))
    (Utilities|IsValid (Variables|Z-Estado|GetHang)
    (:"Is Valid"
      (bind z (- (Variables|Z-Estado|GetHangZ0) (* (Variables|A-Autor|GetHangDrop) (- 1.0 (Math|Float|FInterpEaseinOut 0.0 1.0 (Variables|Z-Estado|GetHangK) 2.0)))))
      (Transformation|SetActorLocation (Variables|Z-Estado|GetHang) (+ (Transformation|GetActorLocation (Variables|Z-Estado|GetHang)) (Math|Vector|MakeVector 0.0 0.0 (- z (.z (Transformation|GetActorLocation (Variables|Z-Estado|GetHang)))))) false true)))))
