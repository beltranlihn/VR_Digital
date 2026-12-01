(fn SSuBeginMech ()
  ;; StageIntro del dibujo (la paleta y el pincel aparecen en las manos); StageBegin cuando el director del dibujo quedo listo
  ;; (SSuMech, por estado). En la demo se llamaba 1,5 s despues del StageIntro.
  (Variables|Z-Estado|SetWaitTB true)
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (Class|BPTBDirectorNC|StageIntro (Variables|Z-Estado|GetTB)))))
