(fn SAtFind ()
  (Variables|Z-Estado|SetAlma (Actor|GetActorOfClass "/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"))
  (Variables|Z-Estado|SetTool (Actor|GetActorOfClass "/Game/SoulCharger/Shared/UserTool/BP_UserTool_SC.BP_UserTool_SC_C"))
  (Variables|Z-Estado|SetAW (Actor|GetActorOfClass "/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC_C"))
  (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (Variables|Z-Estado|SetHang (Class|BPAttractWorldSC|GetHarp (Variables|Z-Estado|GetAW))))))
