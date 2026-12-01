(fn V6HudVanish ()
  ;; FinalStart de la Obra: el HUD se va con el oscuro (el alma ya salio de el)
  (Utilities|IsValid (Variables|Z-Estado|GetHud)
    (:"Is Valid"
      (Class|BPHUDArtSC|HUDVanish (Utilities|Casting|CastToBP_HUDArt_SC (Class|ChildActorComponent|GetChildActor (Class|BPSoulHUD3DSC|GetArt (Variables|Z-Estado|GetHud))))))))
