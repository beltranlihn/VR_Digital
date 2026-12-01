(fn CtrlEnsure (Left)
  (Utilities|IsValid (select Left (Variables|Z-Estado|GetQCtrlL) (Variables|Z-Estado|GetQCtrlR))
    (:"Is Not Valid"
      (Class|BPSeqRigSC|MountQCtrl Left))))
