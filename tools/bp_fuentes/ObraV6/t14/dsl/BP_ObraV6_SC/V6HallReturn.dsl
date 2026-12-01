(fn V6HallReturn ()
  ;; regreso (stub de T26): LeadActor = el TP V6LeadTP y HallReturn. VERIFICAR: V6LeadTP tiene que llevar el TAG V6LeadTP.
  (bind _l (Actor|GetAllActorswithTag (Variables|A-Autor|GetLeadTag)))
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (if (> (Utilities|Array|Length _l) 0)
        (Class|BPHallDirectorSC|SetLeadActor :self (Variables|Z-Estado|GetHall) :LeadActor (Utilities|Array|Get(acopy) _l 0)))
      (Class|BPHallDirectorSC|HallReturn (Variables|Z-Estado|GetHall))
      (Development|PrintString "V6: Hall - HallReturn" :bPrintToScreen false))))
