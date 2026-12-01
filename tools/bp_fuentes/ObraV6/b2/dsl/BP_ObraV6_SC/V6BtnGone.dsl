(fn V6BtnGone ()
  (bind _c (select (Variables|Z-Estado|GetShare) (Variables|Z-Estado|GetBtnYes) (Variables|Z-Estado|GetBtnNo)))
  (Utilities|IsValid _c
    (:"Is Valid"
      (Class|BPShareButtonSC|Vanish _c))))
