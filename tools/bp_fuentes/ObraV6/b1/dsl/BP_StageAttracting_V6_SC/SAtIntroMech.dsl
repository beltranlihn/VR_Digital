(fn SAtIntroMech ()
  ;; el hang aparece y tickea (monta los dos mandos: MountQCtrl/CtrlTick de BP_Harp_SC). La subida desde -90 cm y las 3 notas
  ;; para bInstrReady son de T24b.
  (Variables|Z-Estado|SetHangHold false)
  (Utilities|IsValid (Variables|Z-Estado|GetHang)
    (:"Is Valid"
      (Rendering|SetActorHiddenInGame (Variables|Z-Estado|GetHang) false)
      (Actor|Tick|SetActorTickEnabled :self (Variables|Z-Estado|GetHang) :bEnabled true))))
