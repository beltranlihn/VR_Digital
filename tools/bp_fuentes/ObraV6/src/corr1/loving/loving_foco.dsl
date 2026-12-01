;; CORRECCIONES-1 #8b · BP_LovingFocus_V6_SC · BORRADOR del analista (sin Unreal). Spec: docs/obra-v6/SPEC-CORRECCIONES-1.md §8.
;; Funcion NUEVA (write_graph_dsl en grafo vacio). LfMain no se toca.
;; Llamada: UNA cirugia en el EventGraph: en EventTick, despues del nodo (CallFunction|LfStep ...), un nodo nuevo
;;   (CallFunction|LfFocusFx) colgado de su salida de ejecucion (corre DESPUES de LfMain, en el mismo cuadro).
;; Por que: hoy la luz es L = carga + latido + recepcion + FocusLight x Focus (suma). Con la ameba cargada (carga 0,8) mirar o
;; no mirar cambia 0,8 -> 1,4: casi no se nota. Aca el foco MULTIPLICA: sin foco la luz baja a FocusFloor de lo que tenga, a
;; cualquier carga; con foco vuelve entera y suma FocusLight. Ademas la ameba crece FocusScale con el foco.
;; LfMain deja de escribir la luz poniendo LightTol 9999 en la instancia (su if nunca se cumple): un solo escritor de LfLook.
;; Variables nuevas: F-Foco (instance-editable) FocusFloor 0.15 · FocusScale 0.08 · FocusTol 0.01 ; Z-Foco LightF (float, CDO -1).
;; "e" es la misma curva de LfMain (smootherstep de Charge). El escalado se aplica sobre lo que LfMain acaba de escribir
;; (LfMain escribe la escala absoluta cada cuadro: no se acumula).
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
