(fn V6F18 ()
  ;; 18 Fin: el velo funde a negro en Fundido_Dur (V6VeilTick); a Fin_Espera marca "V6 END" y reinicia (OpenLevel) o, en la
  ;; prueba de humo (-V6Smoke), sale del juego. T27 agrega el texto final y V6_71.
  (if (and (not (Variables|Z-Estado|GetFA)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetFinEspera)))
    (Variables|Z-Estado|SetFA true)
    (Development|PrintString "V6 END" :bPrintToScreen false)
    (if (Variables|B-Debug|GetSmoke)
      (Game|QuitGame)
      (else
        (Game|OpenLevel(byName) (Variables|A-Autor|GetLevelName))))))
