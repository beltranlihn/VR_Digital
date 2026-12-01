(fn V6BtnPick ()
  ;; FinPick de la demo para los dos botones: hover = el laser sobre el boton y el boton ya aparecido; un gatillo nuevo
  ;; (ResPressN cambio) sobre uno de los dos elige.
  (Utilities|IsValid (Variables|Z-Estado|GetRig)
    (:"Is Valid"
      (bind _hit (Class|BPSeqRigSC|GetBeamHitActor (Variables|Z-Estado|GetRig)))
      (bind _hy (and (== _hit (Variables|Z-Estado|GetBtnYes)) (>= (Class|BPCAppearLuzSC|GetAppearT (Class|BPShareButtonSC|GetAppearLuz (Variables|Z-Estado|GetBtnYes))) 0.999)))
      (bind _hn (and (== _hit (Variables|Z-Estado|GetBtnNo)) (>= (Class|BPCAppearLuzSC|GetAppearT (Class|BPShareButtonSC|GetAppearLuz (Variables|Z-Estado|GetBtnNo))) 0.999)))
      (bind _rp (Class|BPSeqRigSC|GetResPressN (Variables|Z-Estado|GetRig)))
      (Class|BPShareButtonSC|SetHover (Variables|Z-Estado|GetBtnYes) _hy)
      (Class|BPShareButtonSC|SetHover (Variables|Z-Estado|GetBtnNo) _hn)
      (if (!= _rp (Variables|Z-Estado|GetLastPressN))
        (Variables|Z-Estado|SetLastPressN _rp)
        (if (and (not (Variables|Z-Estado|GetPicked)) (or _hy _hn))
          (Variables|Z-Estado|SetShare _hy)
          (Variables|Z-Estado|SetPicked true))))))
