(fn V6F18 ()
  ;; 18 Fin (X9): texto solo "You can take off your headset now." (EndText, sobre el velo) y V6_71; el velo funde a negro en
  ;; Fundido_Dur (V6VeilTick). A Fin_Espera: marca "V6 END" (la lee smoke_obra_v6.py) y reinicia (OpenLevel) o, con -V6Smoke,
  ;; sale del juego.
  (if (not (Variables|Z-Estado|GetFB))
    (Variables|Z-Estado|SetFB true)
    (Rendering|SetVisibility (Variables|Default|GetEndText) true)
    (CallFunction|V6Say :Clip (Variables|A-Autor|GetVoEnd71)))
  (CallFunction|V6EndShow)
  (if (and (not (Variables|Z-Estado|GetFA)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetFinEspera)))
    (Variables|Z-Estado|SetFA true)
    (Development|PrintString "V6 END" :bPrintToScreen false)
    (if (Variables|B-Debug|GetSmoke)
      (Game|QuitGame)
      (else
        (Game|OpenLevel(byName) (Variables|A-Autor|GetLevelName))))))
