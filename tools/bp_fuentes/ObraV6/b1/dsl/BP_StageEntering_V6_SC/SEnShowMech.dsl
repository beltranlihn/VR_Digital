(fn SEnShowMech ()
  (bind _b (Actor|GetActorOfClass "/SC_Breath/Blueprints/BP_BreathBlob_SC.BP_BreathBlob_SC_C"))
  (bind _p (Actor|GetActorOfClass "/SC_Breath/Blueprints/BP_Pacer_SC.BP_Pacer_SC_C"))
  (Utilities|IsValid _b
    (:"Is Valid"
      (Rendering|SetActorHiddenInGame _b false)
      (Utilities|IsValid _p
          (:"Is Valid"
            (Rendering|SetActorHiddenInGame _p false))))))
