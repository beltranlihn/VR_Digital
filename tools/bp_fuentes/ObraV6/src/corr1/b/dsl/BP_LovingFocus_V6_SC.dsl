;; CORRECCIONES-1 #8 · BP_LovingFocus_V6_SC · fuente final (agente B). Spec §8. Sale de corr1/loving/loving_foco.dsl + decision 8.4.
;; Dos funciones NUEVAS y dos cirugias (jobs/26b):
;;   EventGraph: CallFunction|LfFocusFx colgada de la salida de ejecucion de CallFunction|LfStep (corre DESPUES de LfMain).
;;   LfStep: CallFunction|LfDot -> CallFunction|LfDotC1 (el punto guia deja de ir pegado a la cabeza).
;; LfMain no se toca: deja de escribir la luz con LightTol 9999 en la instancia (un solo escritor de LfLook: LfFocusFx).
;; Variables nuevas: F-Foco FocusFloor 0.15 · FocusScale 0.08 · FocusTol 0.01 · DotNear 60 (instance-editable) ;
;;                   Z-Foco LightF (float, -1) · DotFix (Vector) · bDotSet (bool).

;;@ LfFocusFx
;; El foco MULTIPLICA la luz: L = base x lerp(FocusFloor, 1, Focus) + FocusLight x Focus. Sin foco la ameba baja a FocusFloor de lo
;; que tenga, a cualquier carga; con foco vuelve entera y suma FocusLight. Y crece FocusScale con el foco, sobre la escala que LfMain
;; acaba de escribir (LfMain escribe la escala absoluta cada cuadro: no se acumula). "e" es la misma curva de LfMain.
(fn LfFocusFx ()
  (bind c (G Main))
  (Utilities|IsValid c
    (:"Is Valid"
      (bind f (G Focus))
      (bind e0 (G Charge))
      (bind e (* (* (* e0 e0) e0) (+ (* e0 (- (* e0 6.0) 15.0)) 10.0)))
      (bind rs (CallFunction|LfSS :A 0.0 :B 1.0 :X (G Recv)))
      (bind base (+ (+ e (* (G PulseLight) (G PulseS))) (* (G RecvLight) rs)))
      (bind L (+ (* base (Math|Float|Lerp (G FocusFloor) 1.0 f)) (* (G FocusLight) f)))
      (Transformation|SetActorScale3D :self c :NewScale3D (* (Transformation|GetActorScale3D c) (+ 1.0 (* (G FocusScale) f))))
      (if (> (Math|Float|Absolute(Float) (- L (G LightF))) (G FocusTol))
        (S LightF L)
        (CallFunction|LfLook :L L)))))

;;@ LfDotC1
;; Decision 2026-11-21: el punto guia queda FIJO en el mundo, cerca de la ameba central (nada pegado a la cabeza salvo el HUD).
;; Se fija una vez, cuando empieza la etapa (bBegun): sobre la linea ojos -> ameba, DotNear cm delante del centro de la ameba
;; (hacia el usuario). Mirarlo es mirar la ameba. Aparece y se desvanece igual que LfDot (Focus 0,5 -> 0).
(fn LfDotC1 ()
  (bind c (G Main))
  (Utilities|IsValid c
    (:"Is Valid"
      (if (and (not (G DotSet)) (G Begun))
        (S DotSet true)
        (S DotFix (+ (Transformation|GetActorLocation c) (* (Math|Vector|Normalize (- (G EyeL) (Transformation|GetActorLocation c))) (G DotNear)))))
      (CallFunction|LfDotC1Show))))

;;@ LfDotC1Show
(fn LfDotC1Show ()
  (bind k (Math|Float|Clamp(Float) (- 1.0 (* 2.0 (G Focus)))))
  (Utilities|IsValid (G DotComp)
    (:"Is Valid"
      (Transformation|SetWorldLocation (G DotComp) (G DotFix))
      (Rendering|Material|SetScalarParameterValueonMaterials (G DotComp) "Fade" k)
      (Rendering|SetVisibility (G DotComp) (and (and (G DotSet) (and (G Begun) (== (G Phase) 1))) (> k 0.01)) false))))
