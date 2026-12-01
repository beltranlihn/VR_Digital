(fn V6AlmaTick (Dt)
  (bind _alma (Variables|Z-Estado|GetAlma))
  (bind _returnvalue (Transformation|GetActorScale3D _alma))
  (bind _x (.x _returnvalue))
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (if (or (> (- _x (Variables|Z-Estado|GetAlmaScl)) 0.002) (< (- _x (Variables|Z-Estado|GetAlmaScl)) -0.002))
        (Transformation|SetActorScale3D (Variables|Z-Estado|GetAlma) (Math|Vector|MakeVector (+ _x (* (- (Variables|Z-Estado|GetAlmaScl) _x) (Math|Float|Min(Float) 1.0 (* Dt (Variables|A-Autor|GetAlmaSclRate))))) (+ _x (* (- (Variables|Z-Estado|GetAlmaScl) _x) (Math|Float|Min(Float) 1.0 (* Dt (Variables|A-Autor|GetAlmaSclRate))))) (+ _x (* (- (Variables|Z-Estado|GetAlmaScl) _x) (Math|Float|Min(Float) 1.0 (* Dt (Variables|A-Autor|GetAlmaSclRate)))))))))))
