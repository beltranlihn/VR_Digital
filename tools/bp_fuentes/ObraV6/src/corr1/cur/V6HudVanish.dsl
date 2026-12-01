(fn V6HudVanish ()
  (Utilities|IsValid (Variables|Z-Estado|GetHud)
    (:"Is Valid"
      (bind _asbp_hudart_sc (Utilities|Casting|CastToBP_HUDArt_SC (Class|ChildActorComponent|GetChildActor (Class|BPICHudKitIC|GetArt (Variables|Z-Estado|GetHud)))))
      (Class|BPHUDArtSC|HUDVanish _asbp_hudart_sc))))
