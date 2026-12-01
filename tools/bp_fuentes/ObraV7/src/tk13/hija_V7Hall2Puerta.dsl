(fn V7Hall2Puerta (A)
  (bind _h (Actor|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_Hall2_V7_SC.BP_Hall2_V7_SC_C"))
  (Utilities|IsValid _h
    (:"Is Valid"
      (Class|BPHall2V7SC|SetPuerta :self _h :A A))))
