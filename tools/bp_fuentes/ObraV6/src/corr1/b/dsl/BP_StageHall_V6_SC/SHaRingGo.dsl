;; = SHaBorn de b1, llamando a BornObra en vez de Born.
(fn SHaRingGo ()
  (bind ss (Class|BPHallDirectorSC|GetSouls (Variables|Z-Estado|GetHD)))
  (bind i (Class|BPHallDirectorSC|GetChosenSoul (Variables|Z-Estado|GetHD)))
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|BornObra :self (Variables|Z-Estado|GetSoul) :Chosen (Utilities|Array|Get(acopy) ss i))
      (Development|PrintString "V6 StageHall: nace el alma con su anillo (tamano y lugar de la Obra)" :bPrintToScreen false))
    (:"Is Not Valid"
      (Development|PrintString "V6 StageHall: ATENCION - sin BP_SoulV6_SC: el alma no nace" :bPrintToScreen false))))
