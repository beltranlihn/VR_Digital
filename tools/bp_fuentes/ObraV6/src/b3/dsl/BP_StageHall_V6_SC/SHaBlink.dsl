;; GUION §4 H10: en cada baldosa (pasos BlinkFrom..BlinkAll del director del Hall) parpadea su cavidad; en el ultimo, todas (5)
(fn SHaBlink ()
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Class|BPSoulV6SC|Blink :self (Variables|Z-Estado|GetSoul) :Cav (select (>= (Variables|Z-Estado|GetBlinkK) (Variables|A-Autor|GetBlinkAll)) 5 (- (Variables|Z-Estado|GetBlinkK) (Variables|A-Autor|GetBlinkFrom)))))))
