(fn V7PortalArmar (TP)
  (bind _p (Actor|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_PortalV7_SC.BP_PortalV7_SC_C"))
  (Utilities|IsValid _p
    (:"Is Valid"
      (Utilities|IsValid TP
        (:"Is Valid"
          (Transformation|SetActorLocationAndRotation :self _p :NewLocation (Transformation|GetActorLocation :self TP) :NewRotation (Transformation|GetActorRotation :self TP) :bSweep false :bTeleport true)
          (Class|BPPortalV7SC|Armar :self _p))))))
