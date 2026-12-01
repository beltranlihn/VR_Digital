;; La corriente: la palabra de la amebita I, sobre ella (MoteWordUp cm encima de su borde), mirando a los ojos. Aparece solo
;; dentro del rango seleccionable (SelDist, ya aparecida, sin tomar) con el barrido en WordIn s; se borra al salir del rango;
;; al tomarla se disuelve en 0,6 s (y reaparece fija bajo la ameba: LfTake/LfCollect).
(fn LfMoteWord (I P Sz)
  (bind c (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMWComp) I))
  (bind tk (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMWTaken) I))
  (bind inr (and (and (== (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMState) I) 1) (< tk 0.0)) (and (>= (- (Variables|Z-Estado|GetClock) (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMBorn) I)) (Variables|2-Amebitas|GetAppearTime)) (< (Math|Vector|Distance(Vector) (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMPos) I) (Variables|Z-Estado|GetEyeL)) (Variables|E-Corriente|GetSelDist)))))
  (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetMWVis) I (Math|Float|Clamp(Float) (+ (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMWVis) I) (* (/ (Variables|Z-Estado|GetLastDt) (Math|Float|Max(Float) (Variables|A-Palabras|GetWordIn) 0.1)) (select inr 1.0 -1.5)))))
  (bind vis (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMWVis) I))
  (bind out (select (< tk 0.0) 0.0 (Math|Float|Clamp(Float) (/ (- (Variables|Z-Estado|GetClock) tk) 0.6))))
  (bind on (and (> vis 0.01) (< out 0.999)))
  (Rendering|SetVisibility c on false)
  (if on
    (bind wl (+ P (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (+ (* Sz 50.0) (Variables|E-Corriente|GetMoteWordUp)))))
    (Transformation|SetWorldLocationAndRotation c wl (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator :Roll 90.0 :Pitch 0.0 :Yaw 90.0) (Math|Rotator|MakeRotfromX (- wl (Variables|Z-Estado|GetEyeL)))))
    (Rendering|Material|SetScalarParameterValueonMaterials c "Reveal" vis)
    (Rendering|Material|SetScalarParameterValueonMaterials c "Out" out)
    (Rendering|Material|SetScalarParameterValueonMaterials c "LT" (- (Variables|Z-Estado|GetClock) (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetMBorn) I)))))
