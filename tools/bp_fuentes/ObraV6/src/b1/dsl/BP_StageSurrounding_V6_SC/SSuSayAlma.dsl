(fn SSuSayAlma (Clip)
  (Utilities|IsValid (Variables|Z-Estado|GetAlma)
    (:"Is Valid"
      (Class|BPAlmaSC|SayClip :self (Variables|Z-Estado|GetAlma) :Clip Clip))
    (:"Is Not Valid"
      (Audio|PlaySound2D Clip))))
