(fn V6BtnChosen ()
  ;; el elegido se aprieta (Press) y vibra la mano (SeqRig.Pulse); el otro se funde
  (bind _c (select (Variables|Z-Estado|GetShare) (Variables|Z-Estado|GetBtnYes) (Variables|Z-Estado|GetBtnNo)))
  (bind _o (select (Variables|Z-Estado|GetShare) (Variables|Z-Estado|GetBtnNo) (Variables|Z-Estado|GetBtnYes)))
  (Development|PrintString (Utilities|String|Append "V6: compartir = " (Utilities|String|ToString(Boolean) (Variables|Z-Estado|GetShare))) :bPrintToScreen false)
  (Utilities|IsValid _c
    (:"Is Valid"
      (Class|BPShareButtonSC|Press _c)
      (Utilities|IsValid _o
          (:"Is Valid"
            (Class|BPShareButtonSC|Vanish _o)
            (Utilities|IsValid (Variables|Z-Estado|GetRig)
                (:"Is Valid"
                  (Class|BPSeqRigSC|Pulse :self (Variables|Z-Estado|GetRig) :bRight (Class|BPSeqRigSC|GetRightHanded (Variables|Z-Estado|GetRig))))))))))
