(fn SHaMech ()
  ;; mano elegida (paso >= 13 del modo 1: el sensor ya se tomo, VERIFICAR el numero de paso) -> SHaHand; alma elegida
  ;; (ChosenSoul >= 0) -> SHaBorn; nace el HUD (bHudBorn) -> SHaGoHud. Cada uno una vez.
  (Utilities|IsValid (Variables|Z-Estado|GetHD)
    (:"Is Valid"
      (bind _m (Class|BPHallDirectorSC|GetMode (Variables|Z-Estado|GetHD)))
      (bind _st (Class|BPHallDirectorSC|GetStep (Variables|Z-Estado|GetHD)))
      (if (and (== _m 1) (and (>= _st 13) (not (Variables|Z-Estado|GetHandDone))))
        (Variables|Z-Estado|SetHandDone true)
        (CallFunction|SHaHand))
      (if (and (>= (Class|BPHallDirectorSC|GetChosenSoul (Variables|Z-Estado|GetHD)) 0) (not (Variables|Z-Estado|GetBornDone)))
        (Variables|Z-Estado|SetBornDone true)
        (CallFunction|SHaBorn))
      (if (and (Class|BPHallDirectorSC|GetHudBorn (Variables|Z-Estado|GetHD)) (not (Variables|Z-Estado|GetHudDone)))
        (Variables|Z-Estado|SetHudDone true)
        (CallFunction|SHaGoHud)))))
