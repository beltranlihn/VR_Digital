(fn V6HallExit ()
  ;; salida (stub de T27): bExitDone en false ANTES de HallExit (B19: si no, la fase sale en el primer cuadro)
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (Class|BPHallDirectorSC|SetExitDone :self (Variables|Z-Estado|GetHall) :bExitDone false)
      (Class|BPHallDirectorSC|HallExit (Variables|Z-Estado|GetHall))
      (Development|PrintString "V6: Hall - HallExit" :bPrintToScreen false))))
