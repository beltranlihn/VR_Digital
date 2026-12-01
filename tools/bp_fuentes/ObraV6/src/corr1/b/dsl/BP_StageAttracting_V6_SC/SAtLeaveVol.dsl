(fn SAtLeaveVol ()
  (bind v (* (Variables|A-Autor|GetSfxVol) (Math|Float|Clamp(Float) (- 1.0 (/ (Variables|Z-Estado|GetDisT) (Math|Float|Max(Float) (Variables|C-Partitura|GetAttrHangSeVa) 0.1))))))
  (Utilities|IsValid (Variables|Z-Estado|GetLeaveAC)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (Variables|Z-Estado|GetLeaveAC) :VolumeMultiplier v))))
