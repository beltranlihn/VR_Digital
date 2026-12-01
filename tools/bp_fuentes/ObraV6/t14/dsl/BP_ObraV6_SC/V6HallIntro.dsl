(fn V6HallIntro ()
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (Class|BPHallDirectorSC|HallIntro (Variables|Z-Estado|GetHall))
      (Development|PrintString "V6: Hall - HallIntro" :bPrintToScreen false))
    (:"Is Not Valid"
      (Development|PrintString "V6: ATENCION - sin BP_HallDirector_SC: el Hall no arranca" :bPrintToScreen false))))
