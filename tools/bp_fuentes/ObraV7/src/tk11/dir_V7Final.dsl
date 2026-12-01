(fn V7Final ()
  (bind _ph (Variables|Interno|GetPhase))
  (if (not (== _ph 11))
    (Variables|Default|SetV7Salto false))
  (if (and (== _ph 11) (not (Variables|Default|GetV7Salto)))
    (Variables|Default|SetV7Salto true)
    (bind _h (Actor|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC_C"))
    (Utilities|IsValid _h
      (:"Is Valid"
        (Class|BPHallDirectorSC|HallTeleport :self _h :To (Class|BPHallDirectorSC|GetStopCard _h))
        (Development|PrintString "OBRA V7: final directo - bajo el negro el pawn ya esta frente a los resultados (StopCard)" :bPrintToScreen false)))))
