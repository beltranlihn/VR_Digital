(fn V6SoulBusyCalc ()
  ;; bSoulBusy <- Soul.bBusy (VERIFICAR el getter: GetBusy). Sin alma: ocupado mientras PT < la suma de los tiempos de carga.
  (Variables|Z-Estado|SetSoulBusy (< (Variables|Z-Estado|GetPT) (+ (+ (+ (Variables|C-Partitura|GetCargaAviso) (Variables|C-Partitura|GetCargaVuelo)) (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetCargaDur) (Variables|Z-Estado|GetK))) (+ (+ (Variables|C-Partitura|GetCargaAsienta) (Variables|C-Partitura|GetCargaVuelta)) (Variables|C-Partitura|GetCargaNido)))))
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Variables|Z-Estado|SetSoulBusy (Class|BPSoulV6SC|GetBusy (Variables|Z-Estado|GetSoul))))))
