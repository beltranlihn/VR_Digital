(fn V6FlowHall ()
  ;; FlowHall del plan: titulo del inicio, nacimiento del HUD (bHudBorn), la mano y el alma elegidas, y bHallDone.
  ;; El alma del usuario (Born, GoHud, Blink) la maneja el guion del Hall, no el director.
  (CallFunction|V6IntroTitle)
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (if (and (Class|BPHallDirectorSC|GetHudBorn (Variables|Z-Estado|GetHall)) (not (Variables|Z-Estado|GetHudDone)))
        (Variables|Z-Estado|SetHudDone true)
        (CallFunction|V6HudBirth))
      (Variables|Z-Estado|SetRight (Class|BPHallDirectorSC|GetRightHanded (Variables|Z-Estado|GetHall)))
      (Variables|Z-Estado|SetChosen (Class|BPHallDirectorSC|GetChosenSoul (Variables|Z-Estado|GetHall)))
      (Variables|Z-Estado|SetDone (and (Variables|Z-Estado|GetFA) (Class|BPHallDirectorSC|GetHallDone (Variables|Z-Estado|GetHall)))))))
