(fn V6F16 ()
  ;; 16 Salida (X6a / X6b): se van el panel, el laser y el dibujo; el Hall lleva V6LeadTP a la puerta Oeste (bExitDone en
  ;; false antes, B19).
  ;;  SHARE: Soul.Follow(V6LeadTP) + V6_67; Alma se despide.  KEEP: Soul.KeepTo(camara) + V6_68; Alma va a la puerta.
  ;; HallExit a Salida_HallA. Sale con bExitDone (cortafuegos Res_Tope).
  (if (not (Variables|Z-Estado|GetFA))
    (Variables|Z-Estado|SetFA true)
    (CallFunction|V6ResOut)
    (if (Variables|Z-Estado|GetShare)
      (CallFunction|V6SoulFollow)
      (CallFunction|V6Say :Clip (Variables|A-Autor|GetVoShare67))
      (CallFunction|V6AlmaOut)
      (else
        (CallFunction|V6SoulKeep)
        (CallFunction|V6Say :Clip (Variables|A-Autor|GetVoKeep68))
        (CallFunction|V6AlmaExit))))
  (if (and (not (Variables|Z-Estado|GetFB)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetSalidaHallA)))
    (Variables|Z-Estado|SetFB true)
    (CallFunction|V6HallExit))
  (CallFunction|V6HallFlags)
  (if (or (and (Variables|Z-Estado|GetFB) (Variables|Z-Estado|GetDone)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetResTope)))
    (Variables|Z-Estado|SetFaseNext 17)
    (CallFunction|V6GoFase)))
