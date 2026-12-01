(fn AlmaAside ()
  (bind _returnvalue (Actor|GetActorOfClass "/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"))
  (Class|BPAlmaSC|MoveTo _returnvalue "ObraAlmaB")
  (CallFunction|AlmaSclAside))
