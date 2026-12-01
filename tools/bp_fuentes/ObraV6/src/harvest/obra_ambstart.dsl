(fn AmbStart ()
  (bind _ambcur (Variables|Interno|GetAmbCur))
  (Utilities|IsValid _ambcur
    (:"Is Valid"
      (Audio|Components|Audio|FadeIn _ambcur (Variables|Ambientes|GetAmbFadeIn)))))
