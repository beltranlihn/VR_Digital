(fn SHaBorn ()
  ;; el alma elegida -> Soul.Born(elegida). VERIFICAR: firma de BP_SoulV6_SC.Born (T12; plan §1.5 Born(Chosen)) y el getter
  ;; GetSouls del director del Hall (lo usa ApplySoulLook de la Obra, cosechado).
  (bind _ss (Class|BPHallDirectorSC|GetSouls (Variables|Z-Estado|GetHD)))
  (bind _i (Class|BPHallDirectorSC|GetChosenSoul (Variables|Z-Estado|GetHD)))
  (if (< _i (Utilities|Array|Length _ss))
    (Utilities|IsValid (Variables|Z-Estado|GetSoul)
      (:"Is Valid"
        (Class|BPSoulV6SC|Born :self (Variables|Z-Estado|GetSoul) :Chosen (Utilities|Array|Get(acopy) _ss _i))
        (Development|PrintString "V6 StageHall: nace el alma" :bPrintToScreen false))
      (:"Is Not Valid"
        (Development|PrintString "V6 StageHall: ATENCION - sin BP_SoulV6_SC: el alma no nace" :bPrintToScreen false)))))
