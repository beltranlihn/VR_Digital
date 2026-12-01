(fn V7Hall2Ola (T0)
  (bind _h (Actor|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_Hall2_V7_SC.BP_Hall2_V7_SC_C"))
  (Utilities|IsValid _h
    (:"Is Valid"
      (Class|BPHall2V7SC|Ola :self _h :T0 T0))))
