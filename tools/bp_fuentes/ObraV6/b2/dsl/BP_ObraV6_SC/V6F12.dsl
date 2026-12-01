(fn V6F12 ()
  ;; 12 Regreso (F = 24,7 -> 33): HallReturn con LeadActor = V6LeadTP (el Hall lo lleva delante del usuario y lo deja frente
  ;; a StopCard); el alma pasa de "pegada a la camara" a Soul.Follow(V6LeadTP) (la interpolacion es del alma, VERIFICAR);
  ;; el velo abre (Trans_VeloAbre) y el polvo ralea. V6_62 la dice el director del Hall (su VO 34a, cambiada en la instancia
  ;; de V6_Hall en T20b). Sale con bReturnDone (cortafuegos Res_Tope).
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6HallReturn)
    (CallFunction|V6SoulFollow)
    (Variables|Z-Estado|SetDustTgt 0.0))
  (CallFunction|V6ResBuildTick)
  (CallFunction|V6HallFlags)
  (if (or (and (Variables|Z-Estado|GetFA) (Variables|Z-Estado|GetDone)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetResTope)))
    (Variables|Z-Estado|SetFaseNext 13)
    (CallFunction|V6GoFase)))
