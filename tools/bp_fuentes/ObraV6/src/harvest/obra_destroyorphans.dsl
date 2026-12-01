(fn DestroyOrphans ()
  (bind _outactors (Actor|GetAllActorsOfClass "/Game/SoulCharger/Core/Alma/BP_AlmaAura_SC.BP_AlmaAura_SC_C"))
  (for _array_element _outactors
    (Utilities|IsValid (Actor|GetOwner _array_element)
      (:"Is Not Valid"
        (Actor|DestroyActor _array_element)))))
