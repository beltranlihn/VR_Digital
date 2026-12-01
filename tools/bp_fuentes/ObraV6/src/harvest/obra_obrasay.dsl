(fn ObraSay (Clip)
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"))
  (Class|BPAlmaSC|SayClip _returnvalue Clip)
  (Variables|Interno|SetVODur (Components|GeometryCache|GetDuration Clip)))
