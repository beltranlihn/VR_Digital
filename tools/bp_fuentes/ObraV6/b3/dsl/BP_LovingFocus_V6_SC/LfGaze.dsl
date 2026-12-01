;; (FOCO) bLooking: la direccion de la cabeza cae en el cono de la ameba central (GazeDeg para entrar, GazeOut para salir;
;; con bGrace, GraceDeg / GraceOut: la gracia de GUION §7.2 L5).
(fn LfGaze ()
  (Utilities|IsValid (Variables|C-Mundo|GetMain)
    (:"Is Valid"
      (bind d (Math|Vector|DotProduct (Math|Vector|Normalize (- (Transformation|GetActorLocation :self (Variables|C-Mundo|GetMain)) (Variables|Z-Estado|GetEyeL))) (Variables|Z-Estado|GetEyeF)))
      (bind deg (select (Variables|Z-Foco|GetGrace) (select (Variables|Z-Foco|GetLooking) (Variables|F-Foco|GetGraceOut) (Variables|F-Foco|GetGraceDeg)) (select (Variables|Z-Foco|GetLooking) (Variables|3-Mirada|GetGazeOut) (Variables|3-Mirada|GetGazeDeg))))
      (Variables|Z-Foco|SetLooking (>= d (Math|Trig|Cos(Degrees) deg))))))
