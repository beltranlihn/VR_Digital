(fn V6BtnArm ()
  ;; el contador de gatillos del rig arranca donde esta: solo un gatillo NUEVO elige
  (Utilities|IsValid (Variables|Z-Estado|GetRig)
    (:"Is Valid"
      (Variables|Z-Estado|SetLastPressN (Class|BPSeqRigSC|GetResPressN (Variables|Z-Estado|GetRig))))))
