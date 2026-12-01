(fn V6HallFlags ()
  ;; bDone <- bReturnDone (fase 12) o bExitDone (fase 16) del director del Hall. Sin Hall: true (no trabar).
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (Variables|Z-Estado|SetDone (select (== (Variables|Z-Estado|GetFase) 12) (Class|BPHallDirectorSC|GetReturnDone (Variables|Z-Estado|GetHall)) (Class|BPHallDirectorSC|GetExitDone (Variables|Z-Estado|GetHall)))))
    (:"Is Not Valid"
      (Variables|Z-Estado|SetDone true))))
