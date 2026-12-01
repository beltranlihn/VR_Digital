(fn SparkTipZ (Right)
  (bind _returnvalue 0.4)
  (bind _stringlen (Variables|0-Arpa|GetStringLen))
  (bind _returnvalue_1 (* _stringlen _returnvalue))
  (bind _qctrlr (Variables|Z-Estado|GetQCtrlR))
  (bind _qctrll (Variables|Z-Estado|GetQCtrlL))
  (bind _returnvalue_2 (select Right _qctrlr _qctrll))
  (if (|GetbDebugStrum)
    (return _returnvalue_1)
    (else
      (Utilities|IsValid _returnvalue_2
        (:"Is Valid"
          (return (.z (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform) (Math|Transform|TransformLocation (Transformation|GetActorTransform _returnvalue_2) (Math|Vector|MakeVector (select Right (.x (Variables|3-Toque|GetHeadLocal)) (- (.x (Variables|3-Toque|GetHeadLocal)))) (.y (Variables|3-Toque|GetHeadLocal)) (.z (Variables|3-Toque|GetHeadLocal))))))))
        (:"Is Not Valid"
          (return _returnvalue_1))))))
