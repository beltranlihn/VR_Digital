;; La cama del Hall de entrada, como AmbPick de la Obra: 1 Intro mientras esta el titulo, 2 Start despues, 3 Hall desde que abre la
;; puerta Oeste (DoorW > 0,3; se queda en 3) y -1 (seguir con la que esta) cuando abre la Este (DoorE > 0,05).
(fn V6AmbHall ()
  (Variables|Z-Estado|SetAmbHallK (select (>= (Variables|Z-Estado|GetT) (Variables|C-Partitura|GetTituloFin)) 2 1))
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (if (or (> (Class|BPHallDirectorSC|GetDoorW (Variables|Z-Estado|GetHall)) 0.3) (== (Variables|Z-Estado|GetAmbNow) 3))
        (Variables|Z-Estado|SetAmbHallK 3))
      (if (> (Class|BPHallDirectorSC|GetDoorE (Variables|Z-Estado|GetHall)) 0.05)
        (Variables|Z-Estado|SetAmbHallK -1)))))
