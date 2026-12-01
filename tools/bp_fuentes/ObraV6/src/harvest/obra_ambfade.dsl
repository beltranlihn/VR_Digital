(fn AmbFade ()
  (bind _ambcur (Variables|Interno|GetAmbCur))
  (Utilities|IsValid _ambcur
    (:"Is Valid"
      (Audio|Components|Audio|FadeOut _ambcur (Variables|Ambientes|GetAmbFadeOut)))))
