;; (FOCO) El ojo: la camara (LfCam); con bDebugAuto, al frente. Calm = quietud de la cabeza x quietud de las manos, igual que
;; MdEye en Aguas quietas (con la prueba de quietud de bDebugAuto). Despues LfGaze: si la mirada cae en el cono de la ameba.
(fn LfEye (Dt)
  (Variables|Z-Estado|SetEyeL (Variables|4-Corriente|GetEyePos))
  (Variables|Z-Estado|SetEyeF (Math|Vector|MakeVector :X 1.0 :Y 0.0 :Z 0.0))
  (if (not (Variables|D-Prueba|GetDebugAuto))
    (CallFunction|LfCam))
  (bind ang (/ (* 57.3 (Math|Vector|Distance(Vector) (Variables|Z-Estado|GetEyeF) (Variables|Z-Estado|GetEyeFP))) (Math|Float|Max(Float) Dt 0.001)))
  (bind q (* (- 1.0 (CallFunction|LfSS :A (Variables|B-Calma|GetCalmLoDeg) :B (Variables|B-Calma|GetCalmHiDeg) :X ang)) (- 1.0 (CallFunction|LfSS :A (Variables|B-Calma|GetHandLo) :B (Variables|B-Calma|GetHandHi) :X (Variables|Z-Estado|GetHandV)))))
  (bind q2 (select (Variables|D-Prueba|GetDebugAuto) (select (< (Math|Float|Fraction (/ (Variables|Z-Estado|GetClock) 20.0)) 0.85) 1.0 0.0) q))
  (bind raw (select (>= (Variables|B-Calma|GetEEGIn) 0.0) (Math|Float|Lerp q2 (Variables|B-Calma|GetEEGIn) (Variables|B-Calma|GetEEGWeight)) q2))
  (Variables|Z-Estado|SetCalm (Math|Interpolation|FInterpTo :Current (Variables|Z-Estado|GetCalm) :Target raw :DeltaTime Dt :InterpSpeed (select (< raw (Variables|Z-Estado|GetCalm)) (* 4.0 (Variables|B-Calma|GetCalmSmooth)) (Variables|B-Calma|GetCalmSmooth))))
  (Variables|Z-Estado|SetEyeFP (Variables|Z-Estado|GetEyeF))
  (CallFunction|LfGaze))
