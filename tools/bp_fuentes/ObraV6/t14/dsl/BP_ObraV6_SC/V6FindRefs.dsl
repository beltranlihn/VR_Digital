(fn V6FindRefs ()
  ;; lo que vive en el persistente L_SoulCharger_V6. El director de etapa de prueba (stub) se spawnea si bUseStub.
  (Variables|Z-Estado|SetAlma (Actor|GetActorOfClass "/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"))
  (Variables|Z-Estado|SetSoul (Actor|GetActorOfClass "/Game/SoulCharger/ObraV6/Blueprints/BP_SoulV6_SC.BP_SoulV6_SC_C"))
  (Variables|Z-Estado|SetHud (Actor|GetActorOfClass "/Game/SoulCharger/Shared/HUD/Blueprints/BP_SoulHUD3D_SC.BP_SoulHUD3D_SC_C"))
  (if (Variables|B-Debug|GetUseStub)
    (Variables|Z-Estado|SetStub (Game|SpawnActorfromClass "/Game/SoulCharger/ObraV6/Blueprints/BP_StageStub_V6_SC.BP_StageStub_V6_SC_C" (Math|Transform|MakeTransform :Location (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0)) "AlwaysSpawn"))
    (Development|PrintString "V6: guion de prueba BP_StageStub_V6_SC para todas las etapas" :bPrintToScreen false)))
