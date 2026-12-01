
;;@ AwAirComp
;; Segunda ronda (11-17, D/E/F): un componente del entorno con el material AirMat (MI del modo); Part 0 suelo, 1 cielo.
(fn AwAirComp (M Part)
  (bind c (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
  (Transformation|SetMobility c "Movable")
  (Transformation|SetAbsolute c true true true)
  (Components|StaticMesh|SetStaticMesh c M)
  (Rendering|Material|SetMaterial c 0 (G AirMat))
  (Collision|SetCollisionEnabled c "NoCollision")
  (Rendering|SetCastShadow c false)
  (Rendering|Material|SetScalarParameterValueonMaterials c "Part" Part)
  (Utilities|Array|Add (G AirComps) c)
  (return c))

;;@ AwBootAir
;; D/E/F: el suelo (malla polar del valle de Breath, 640 m, bajo los ojos) y el cielo (esfera de AirSkyScale), los dos con AirMat;
;; el azimut de mundo de cada voz (VoiceAz, grados) una vez. En F (Mode 5) ademas el cuerpo: una esfera proxy con AstroMat.
(fn AwBootAir ()
  (bind g (CallFunction|AwAirComp :M (G AirGroundMesh) :Part 0.0))
  (Transformation|SetWorldLocation g (Math|Vector|MakeVector :X (.x (G EyePos)) :Y (.y (G EyePos)) :Z (- (.z (G EyePos)) 120.0)))
  (bind s (CallFunction|AwAirComp :M (G AirSkyMesh) :Part 1.0))
  (Transformation|SetWorldLocation s (G EyePos))
  (Transformation|SetWorldScale3D s (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (G AirSkyScale)))
  (for L (range (Utilities|Array|Length (G AirComps)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az0" (Math|Color|MakeColor (AR VoiceAz 0) (AR VoiceAz 1) (AR VoiceAz 2) (AR VoiceAz 3)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az1" (Math|Color|MakeColor (AR VoiceAz 4) (AR VoiceAz 5) (AR VoiceAz 6) (AR VoiceAz 7)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az2" (Math|Color|MakeColor (AR VoiceAz 8) 0.0 0.0 0.0)))
  (if (== (G Mode) 5)
    (bind a (AddComponent|Common|AddStaticMeshComponent :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0))))
    (Transformation|SetMobility a "Movable")
    (Transformation|SetAbsolute a true true true)
    (Components|StaticMesh|SetStaticMesh a (G AstroMesh))
    (Rendering|Material|SetMaterial a 0 (G AstroMat))
    (Collision|SetCollisionEnabled a "NoCollision")
    (Rendering|SetCastShadow a false)
    (Transformation|SetWorldLocation a (+ (G EyePos) (G AstroOff)))
    (Transformation|SetWorldScale3D a (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (/ (+ (+ (G AstroSpread) (+ (G AstroR0) (G AstroRGain))) (+ (G AstroRKick) (+ (G AstroDrift) 80.0))) 50.0)))
    (S AstroComp a)))

;;@ AwAge
;; Segundos desde la ultima vez que sono la voz I (toque o eco), tope 8 (el material los usa para el brillo que viaja).
(fn AwAge (I)
  (bind n (G Voices))
  (return (select (< I n) (Math|Float|Min(Float) (- (G Clock) (AR LastT (Math|Integer|Min(Integer) I (- n 1)))) 8.0) 8.0)))

;;@ AwAir
;; D/E/F por cuadro: Coda (0 -> 1 en el 70 % de EndHold) y, a suelo y cielo, la carga, el destello, la edad y la coda.
(fn AwAir ()
  (S Coda (select (>= (G Phase) 2) (CallFunction|AwSS :A 0.0 :B (* 0.7 (G EndHold)) :X (G PhaseT)) 0.0))
  (for L (range (Utilities|Array|Length (G AirComps)))
    (bind c (AR AirComps L))
    (CallFunction|AwPush :C c)
    (Rendering|Material|SetColorParameterValueonMaterials c "Fa0" (Math|Color|MakeColor (CallFunction|AwAge :I 0) (CallFunction|AwAge :I 1) (CallFunction|AwAge :I 2) (CallFunction|AwAge :I 3)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Fa1" (Math|Color|MakeColor (CallFunction|AwAge :I 4) (CallFunction|AwAge :I 5) (CallFunction|AwAge :I 6) (CallFunction|AwAge :I 7)))
    (Rendering|Material|SetColorParameterValueonMaterials c "Fa2" (Math|Color|MakeColor (CallFunction|AwAge :I 8) 8.0 8.0 8.0))
    (Rendering|Material|SetScalarParameterValueonMaterials c "Coda" (G Coda)))
  (if (== (G Mode) 5)
    (CallFunction|AwAstro)))

;;@ AwBall
;; F: la gota de la voz I (relativa al cuerpo, w = radio). Nace en un arco abierto (AstroSpread, por su azimut de mundo) y, con su
;; carga (o la coda), viaja a su lobulo del cuerpo (filotaxis, AstroLobe); crece con la carga y late con el destello; deriva.
(fn AwBall (I)
  (bind f (Math|Conversions|ToFloat(Integer) I))
  (bind k (Math|Float|Max(Float) (CallFunction|AwSS :A 0.0 :B 0.9 :X (AR Shown I)) (G Coda)))
  (bind sa (Math|Trig|Sin(Radians) (* 0.0087266 (AR VoiceAz I))))
  (bind ga (* 2.39996 f))
  (bind lr (* (G AstroLobe) (+ 0.25 (* 0.75 (Math|Float|Sqrt (/ (+ f 0.5) 9.0))))))
  (bind dr (* (G AstroDrift) (- 1.0 (* 0.7 k))))
  (bind x (+ (Math|Float|Lerp (* (* -0.35 (G AstroSpread)) (* sa sa)) (* (* 0.3 lr) (Math|Trig|Sin(Radians) (* 1.3 ga))) k) (* dr (Math|Trig|Sin(Radians) (+ (* 0.31 (G Clock)) f)))))
  (bind y (+ (Math|Float|Lerp (* (G AstroSpread) sa) (* lr (Math|Trig|Sin(Radians) ga)) k) (* dr (Math|Trig|Cos(Radians) (+ (* 0.23 (G Clock)) (* 1.7 f))))))
  (bind z (+ (Math|Float|Lerp (* (* 0.15 (G AstroSpread)) (Math|Trig|Sin(Radians) (+ (* 1.7 f) 0.5))) (* lr (Math|Trig|Cos(Radians) ga)) k) (* dr (Math|Trig|Sin(Radians) (+ (* 0.27 (G Clock)) (* 2.3 f))))))
  (return (Math|Color|MakeColor x y z (+ (+ (G AstroR0) (* (G AstroRGain) (AR Shown I))) (* (G AstroRKick) (AR Flash I))))))

;;@ AwAstro
;; F: las 9 gotas al material del cuerpo (C0..C8) y su destello y progreso (AwPush).
(fn AwAstro ()
  (bind a (G AstroComp))
  (Rendering|Material|SetColorParameterValueonMaterials a "C0" (CallFunction|AwBall :I 0))
  (Rendering|Material|SetColorParameterValueonMaterials a "C1" (CallFunction|AwBall :I 1))
  (Rendering|Material|SetColorParameterValueonMaterials a "C2" (CallFunction|AwBall :I 2))
  (Rendering|Material|SetColorParameterValueonMaterials a "C3" (CallFunction|AwBall :I 3))
  (Rendering|Material|SetColorParameterValueonMaterials a "C4" (CallFunction|AwBall :I 4))
  (Rendering|Material|SetColorParameterValueonMaterials a "C5" (CallFunction|AwBall :I 5))
  (Rendering|Material|SetColorParameterValueonMaterials a "C6" (CallFunction|AwBall :I 6))
  (Rendering|Material|SetColorParameterValueonMaterials a "C7" (CallFunction|AwBall :I 7))
  (Rendering|Material|SetColorParameterValueonMaterials a "C8" (CallFunction|AwBall :I 8))
  (CallFunction|AwPush :C a))
