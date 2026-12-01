;; (T21b) la esfera y el pacer aparecen; StageIntro + StageBegin de la etapa (exploracion, cuenta, pacer); V6_13
(fn SEnBeginMech ()
  (Variables|Z-Estado|SetBeginT (Variables|Z-Estado|GetT))
  (CallFunction|SEnShowMech)
  (CallFunction|SEnSay :Clip (Variables|A-Autor|GetVo13))
  (Utilities|IsValid (Variables|Z-Estado|GetBS)
    (:"Is Valid"
      (Class|BPBreathStageSC|StageIntro (Variables|Z-Estado|GetBS))
      (Class|BPBreathStageSC|StageBegin (Variables|Z-Estado|GetBS)))))
