(fn V6HudBirth ()
  (Utilities|IsValid (Variables|Z-Estado|GetHud)
    (:"Is Valid"
      (Class|BPHUDArtSC|HUDAppear (Utilities|Casting|CastToBP_HUDArt_SC (Class|ChildActorComponent|GetChildActor (Class|BPSoulHUD3DSC|GetArt (Variables|Z-Estado|GetHud)))))
      (Development|PrintString "V6: nace el HUD" :bPrintToScreen false))))
