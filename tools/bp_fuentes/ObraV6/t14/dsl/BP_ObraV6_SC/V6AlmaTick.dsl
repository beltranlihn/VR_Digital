(fn V6AlmaTick (Dt)
  ;; LA UNICA que escribe la escala de Alma (AlmaSclTick de la Obra): sigue a AlmaScl (la escala X del TP de destino) a
  ;; AlmaSclRate. El tinte por etapa (T30) se agrega aca.
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (bind _x (.x (Transformation|GetActorScale3D (Variables|Z-Estado|GetAlma))))
      (bind _n (+ _x (* (- (Variables|Z-Estado|GetAlmaScl) _x) (Math|Float|Min(Float) 1.0 (* Dt (Variables|A-Autor|GetAlmaSclRate))))))
      (if (or (> (- _x (Variables|Z-Estado|GetAlmaScl)) 0.002) (< (- _x (Variables|Z-Estado|GetAlmaScl)) -0.002))
        (Transformation|SetActorScale3D (Variables|Z-Estado|GetAlma) (Math|Vector|MakeVector _n _n _n))))))
