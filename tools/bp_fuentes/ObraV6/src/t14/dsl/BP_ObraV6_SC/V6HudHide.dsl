(fn V6HudHide ()
  ;; el HUD del alma nace oculto (como StartObra de la Obra: HUDHideNow). Nace en el Hall (V6HudBirth, bHudBorn).
  ;; VERIFICAR: la Obra ademas hacia SetbBioFound false + SetBirthT 0 + PushBirth en BP_SoulHUD_SC; ver si la V6 lo necesita.
  (Utilities|IsValid (Variables|Z-Estado|GetHud)
    (:"Is Valid"
      (Class|BPHUDArtSC|HUDHideNow (Utilities|Casting|CastToBP_HUDArt_SC (Class|ChildActorComponent|GetChildActor (Class|BPSoulHUD3DSC|GetArt (Variables|Z-Estado|GetHud))))))))
