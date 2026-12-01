(fn V6AlmaTalkCalc ()
  ;; bAlmaTalk = el VOComp de Alma esta sonando (patron de los subtitulos: GetVOComp + IsPlaying)
  (Variables|Z-Estado|SetAlmaTalk false)
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (bind _vc (Class|BPAlmaSC|GetVOComp :self (Variables|Z-Estado|GetAlma)))
      (Utilities|IsValid _vc
        (:"Is Valid"
          (Variables|Z-Estado|SetAlmaTalk (Audio|Components|Audio|IsPlaying _vc)))))))
