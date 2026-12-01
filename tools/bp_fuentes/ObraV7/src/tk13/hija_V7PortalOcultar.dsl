(fn V7PortalOcultar ()
  (bind _p (Actor|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_PortalV7_SC.BP_PortalV7_SC_C"))
  (Utilities|IsValid _p
    (:"Is Valid"
      (Class|BPPortalV7SC|Ocultar :self _p))))
