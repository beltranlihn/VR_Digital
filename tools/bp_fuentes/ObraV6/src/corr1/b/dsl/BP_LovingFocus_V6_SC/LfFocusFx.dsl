;; El foco MULTIPLICA la luz: L = base x lerp(FocusFloor, 1, Focus) + FocusLight x Focus. Sin foco la ameba baja a FocusFloor de lo
;; que tenga, a cualquier carga; con foco vuelve entera y suma FocusLight. Y crece FocusScale con el foco, sobre la escala que LfMain
;; acaba de escribir (LfMain escribe la escala absoluta cada cuadro: no se acumula). "e" es la misma curva de LfMain.
(fn LfFocusFx ()
  (bind c (Variables|C-Mundo|GetMain))
  (Utilities|IsValid c
    (:"Is Valid"
      (bind f (Variables|Z-Foco|GetFocus))
      (bind e0 (Variables|Z-Estado|GetCharge))
      (bind e (* (* (* e0 e0) e0) (+ (* e0 (- (* e0 6.0) 15.0)) 10.0)))
      (bind rs (CallFunction|LfSS :A 0.0 :B 1.0 :X (Variables|Z-Estado|GetRecv)))
      (bind base (+ (+ e (* (Variables|7-Carga|GetPulseLight) (Variables|Z-Estado|GetPulseS))) (* (Variables|E-Corriente|GetRecvLight) rs)))
      (bind L (+ (* base (Math|Float|Lerp (Variables|F-Foco|GetFocusFloor) 1.0 f)) (* (Variables|F-Foco|GetFocusLight) f)))
      (Transformation|SetActorScale3D :self c :NewScale3D (* (Transformation|GetActorScale3D c) (+ 1.0 (* (Variables|F-Foco|GetFocusScale) f))))
      (if (> (Math|Float|Absolute(Float) (- L (Variables|Z-Foco|GetLightF))) (Variables|F-Foco|GetFocusTol))
        (Variables|Z-Foco|SetLightF L)
        (CallFunction|LfLook :L L)))))
