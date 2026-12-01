;; (T25b) como el minimo (StageIntro del dibujo; StageBegin cuando esta listo, SSuMech) + V6_55
(fn SSuBeginMech ()
  (Variables|Z-Estado|SetWaitTB true)
  (Variables|Z-Estado|SetBeginT (Variables|Z-Estado|GetT))
  (CallFunction|SSuSay :Clip (Variables|A-Autor|GetVo55))
  (Utilities|IsValid (Variables|Z-Estado|GetTB)
    (:"Is Valid"
      (Class|BPTBDirectorNC|StageIntro (Variables|Z-Estado|GetTB)))))
